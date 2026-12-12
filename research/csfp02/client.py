"""CSFP-02 Debian transport. No SDK, scorer or access to reference files."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import signal
import sys
import time

STUDY = 'CSFP-02'
MODEL = 'gpt-5.4-nano-2026-03-17'
N = 200
TIMEOUT = 60
BASE = {'model': MODEL, 'temperature': 0, 'reasoning': {'effort': 'none'},
        'max_output_tokens': 1536, 'store': False, 'tools': []}
RELEASE = {'status': 'RELEASED', 'validator_assessments': 1000,
           'reference_memberships': 500, 'unresolved_disagreements': 0}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path):
    raw = Path(path).read_bytes()
    return json.loads(raw), digest(raw)


def validate_jobs(doc):
    require(isinstance(doc, dict) and set(doc) == {'jobs'}, 'Unexpected transport packet keys')
    jobs = doc['jobs']
    require(isinstance(jobs, list) and len(jobs) == N, 'Expected exactly 200 transport jobs')
    for i, j in enumerate(jobs, 1):
        require(isinstance(j, dict) and set(j) == {'case_id', 'arm', 'sequence', 'prompt', 'prompt_sha256'},
                'Transport job has missing or extra metadata')
        require(type(j['sequence']) is int and j['sequence'] == i and j['arm'] in ('A', 'B'), 'Sequence or arm mismatch')
        require(isinstance(j['case_id'], str) and re.fullmatch(r'[A-Za-z0-9_-]{1,64}', j['case_id']), 'Invalid case ID')
        require(isinstance(j['prompt'], str) and j['prompt'] and digest(j['prompt'].encode('utf-8')) == j['prompt_sha256'],
                'Prompt SHA-256 mismatch')
    pairs = list(zip(jobs[::2], jobs[1::2]))
    require(all(a['case_id'] == b['case_id'] for a, b in pairs) and len({a['case_id'] for a, _ in pairs}) == 100,
            'Expected 100 distinct adjacent case pairs')
    require(Counter(a['arm'] + b['arm'] for a, b in pairs) == {'AB': 50, 'BA': 50}, 'Unbalanced AB/BA')
    return jobs


def gate(jobs_path, approval_path, bundle_path, receipt_path, commit):
    require(re.fullmatch(r'[0-9a-f]{40}', commit), 'Pass the exact authorized commit SHA')
    approval, approval_hash = load(approval_path)
    require(approval.get('study_id') == STUDY and approval.get('approved_commit') == commit and
            approval.get('execution_authorized') is True and approval.get('scientific_owner_accepted') is True,
            'HOLD: explicit owner acceptance and execution authorization required')
    packet, jobs_hash = load(jobs_path)
    bundle_raw = Path(bundle_path).read_bytes()
    receipt, receipt_hash = load(receipt_path)
    require(approval.get('jobs_sha256') == jobs_hash and approval.get('approval_bundle_sha256') == digest(bundle_raw),
            'Transport packet or approval bundle SHA-256 mismatch')
    release = approval.get('independent_reference_release', {})
    require(all(release.get(k) == v for k, v in RELEASE.items()) and release.get('release_sha256') == receipt_hash,
            'HOLD: complete independent reference release required')
    require(receipt.get('study_id') == STUDY and receipt.get('approved_commit') == commit and
            all(receipt.get(k) == v for k, v in RELEASE.items()), 'HOLD: independent release receipt mismatch')
    return validate_jobs(packet), {'study_id': STUDY, 'approved_commit': commit, 'jobs_sha256': jobs_hash,
                                  'approval_sha256': approval_hash, 'approval_bundle_sha256': digest(bundle_raw),
                                  'independent_release_receipt_sha256': receipt_hash}


def headers(environ):
    key = environ.get('OPENAI_API_KEY', '')
    require(isinstance(key, str) and re.fullmatch(r'[!-~]+', key),
            'Configure OPENAI_API_KEY locally; no request sent')
    out = {'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'}
    for var, name in [('OPENAI_PROJECT_ID', 'OpenAI-Project'), ('OPENAI_ORG_ID', 'OpenAI-Organization')]:
        if environ.get(var):
            require(re.fullmatch(r'[A-Za-z0-9_-]+', environ[var]), f'Invalid {var}; no request sent')
            out[name] = environ[var]
    return out


def request_once(method, path, request_headers, body=None):
    """One direct request with no redirect or retry and a total Linux deadline."""
    def expired(signum, frame):
        raise TimeoutError('request deadline')
    conn = http.client.HTTPSConnection('api.openai.com', timeout=TIMEOUT)
    status, kept, chunks, problem = None, {}, [], None
    old = signal.signal(signal.SIGALRM, expired)
    signal.setitimer(signal.ITIMER_REAL, TIMEOUT)
    try:
        conn.request(method, path, body=body, headers=request_headers)
        response = conn.getresponse()
        status = response.status
        kept = {k.lower(): v for k, v in response.getheaders()
                if k.lower() in {'x-request-id', 'date', 'content-type', 'openai-processing-ms'}}
        remaining = response.length
        while chunk := response.read1(65536):
            chunks.append(chunk)
        if remaining is not None and sum(map(len, chunks)) != remaining:
            problem = 'IncompleteRead'
    except (OSError, http.client.HTTPException) as exc:
        if isinstance(exc, http.client.IncompleteRead):
            chunks.append(exc.partial)
        problem = type(exc).__name__
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)
        conn.close()
    return status, kept, b''.join(chunks), problem


def object_or_empty(raw):
    try:
        val = json.loads(raw)
        return val if isinstance(val, dict) else {}
    except (ValueError, UnicodeError):
        return {}


def preflight(call, request_headers):
    status, _, raw, problem = call('GET', '/v1/models/' + MODEL, request_headers)
    require(status == 200 and not problem and object_or_empty(raw).get('id') == MODEL,
            f'Exact model metadata unavailable (HTTP {status}, {problem or "no transport error"}); 0 inference requests')


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False) + '\n').encode('utf-8')


def now():
    return datetime.now(timezone.utc).isoformat()


def save(path, raw):
    with path.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def append(path, obj):
    with path.open('ab') as f:
        f.write(encode(obj))
        f.flush()
        os.fsync(f.fileno())


def as_dict(x):
    return x if isinstance(x, dict) else {}


def as_list(x):
    return x if isinstance(x, list) else []


def response_record(job, status, response_headers, raw, problem, elapsed):
    doc = object_or_empty(raw)
    actual = doc.get('model')
    texts = [item['text'] for msg in as_list(doc.get('output')) if isinstance(msg, dict) and msg.get('type') == 'message'
             for item in as_list(msg.get('content')) if isinstance(item, dict) and item.get('type') == 'output_text'
             and isinstance(item.get('text'), str)]
    usage = as_dict(doc.get('usage'))
    fields = {'input_tokens': usage.get('input_tokens'), 'output_tokens': usage.get('output_tokens'),
              'reasoning_tokens': as_dict(usage.get('output_tokens_details')).get('reasoning_tokens'),
              'cached_tokens': as_dict(usage.get('input_tokens_details')).get('cached_tokens'), 'latency_ms': elapsed}
    for key in list(fields):
        value = fields[key]
        if type(value) is not int or value < 0:
            fields[key] = None
            fields[key + '_missing_reason'] = 'Provider value absent or invalid'
    good_http = status is not None and 200 <= status < 300
    mismatch = good_http and not problem and actual != MODEL
    error_code = as_dict(doc.get('error')).get('code')
    stop = mismatch or status in {400, 401, 403, 404, 405, 422} or error_code == 'insufficient_quota'
    provider_status = doc.get('status')
    phase = 'MODEL_MISMATCH' if mismatch else (problem or provider_status or f'HTTP_{status}')
    # Preserve text verbatim for the frozen line parser, including text from a
    # provider-marked incomplete reply. Report provider status separately.
    reply = '\n'.join(texts) if good_http and not problem and not mismatch and texts else None
    record = {k: job[k] for k in ('case_id', 'arm', 'sequence', 'prompt_sha256')}
    record.update(reply=reply, request_status=phase, usage=fields,
                  failure_retry_events=[] if good_http and not problem and not mismatch and provider_status == 'completed'
                  else [{'http_status': status, 'transport_error': problem, 'retried': False}])
    detail = dict(record, actual_model=actual, provider_status=provider_status, response_id=doc.get('id'),
                  request_id=response_headers.get('x-request-id'), http_status=status, transport_error=problem,
                  response_headers=response_headers, incomplete_details=doc.get('incomplete_details'),
                  provider_error=doc.get('error'))
    return record, detail, stop


def execute(jobs, context, out, request_headers, call=request_once):
    require(not out.exists(), 'Refusing to replay: output directory already exists')
    preflight(call, request_headers)
    out.mkdir(mode=0o700, exist_ok=False)
    save(out / 'run.json', encode(dict(context, snapshot=MODEL, planned=N, local_started_at=now())))
    log = out / 'attempts.jsonl'
    save(log, b'')
    records, stopped = [], False
    try:
        for job in jobs:
            sequence, case, arm = (job[k] for k in ('sequence', 'case_id', 'arm'))
            stem = f'{sequence:03}-{case}-{arm}'
            payload = encode(dict(BASE, input=job['prompt']))
            save(out / (stem + '.request.json'), payload)
            marker = dict(event='ATTEMPT_START', sequence=sequence, case_id=case, arm=arm,
                          prompt_sha256=job['prompt_sha256'], at=now())
            save(out / (stem + '.started.json'), encode(marker))
            append(log, marker)
            start = time.monotonic_ns()
            try:
                status, kept, raw, problem = call('POST', '/v1/responses', request_headers, payload)
            except (OSError, http.client.HTTPException) as exc:
                status, kept, raw, problem = None, {}, b'', type(exc).__name__
            elapsed = (time.monotonic_ns() - start) // 1_000_000
            save(out / (stem + '.response.raw'), raw)
            record, detail, stop = response_record(job, status, kept, raw, problem, elapsed)
            save(out / (stem + '.metadata.json'), encode(detail))
            records.append(record)
            append(log, dict(detail, event='ATTEMPT_END', at=now()))
            print(f'{sequence}/{N} {case} {arm}: {record["request_status"]}', flush=True)
            if stop:
                stopped = True
                break
    except KeyboardInterrupt:
        append(log, {'event': 'INTERRUPTED', 'at': now(), 'warning': 'Preserve directory; never replay'})
        return 130
    if stopped:
        for job in jobs[len(records):]:
            append(log, {k: job[k] for k in ('case_id', 'arm', 'sequence')} |
                   {'event': 'NOT_SENT', 'reason': 'TECHNICAL_STOP'})
    save(out / 'replies.json', encode(records))
    save(out / 'summary.json', encode({'attempted': len(records), 'not_sent': N-len(records),
                                        'technical_stop': stopped, 'finished_at': now()}))
    return 2 if stopped else 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    for option in ('jobs', 'approval', 'bundle', 'release-receipt'):
        p.add_argument('--' + option, type=Path, required=True)
    p.add_argument('--expect-commit', required=True)
    p.add_argument('--out', type=Path, default=Path.home()/'.local/state/csfp02')
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--offline-check', action='store_true')
    mode.add_argument('--preflight', action='store_true')
    mode.add_argument('--execute', action='store_true')
    args = p.parse_args(argv)
    os.umask(0o077)
    try:
        jobs, binding = gate(args.jobs, args.approval, args.bundle, args.release_receipt, args.expect_commit)
        if args.offline_check:
            print('PASS: authorization, independent release receipt, hashes, 200 prompts and balanced pair order')
            return 0
        request_headers = headers(os.environ)
        if args.preflight:
            preflight(request_once, request_headers)
            print('PASS: exact snapshot metadata; 0 inference requests. Verify project Responses write access separately.')
            return 0
        args.out.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        return execute(jobs, binding, args.out, request_headers)
    except (ValueError, AttributeError, KeyError, TypeError, OSError, http.client.HTTPException) as exc:
        print(f'STOP: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
