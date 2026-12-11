"""CSFP-02 gated model transport; the packaged state is HOLD."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys

import transport_core as core

ROOT = Path(__file__).resolve().parent
STUDY = "CSFP-02"
MODEL = "gpt-5.4-nano-2026-03-17"
FILES = {"run_csfp02.py", "transport_core.py", "jobs.json", "execution_config.json", "README.md"}
RECEIPT_FIELDS = {"study_id", "status", "validator_assessments", "reference_memberships",
                  "unresolved_disagreements", "reference_manifest_sha256", "acceptance_at_utc",
                  "accepted_membership_lock_sha256", "key_comparison_archive_sha256"}
CONFIG = {"study_id":"CSFP-02", "status":"HOLD", "endpoint":"https://api.openai.com/v1/responses",
          "model":MODEL, "temperature":0, "reasoning":{"effort":"none"}, "max_output_tokens":1536,
          "tools":[], "store":False, "timeout_seconds":60, "retries":0,
          "planned_pairs":100, "planned_requests":200}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def hex64(value):
    return isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value) is not None


def values(raw):
    # Reject duplicate keys that different JSON implementations could read differently.
    def checked(pairs):
        result = dict(pairs)
        require(len(result) == len(pairs), "Duplicate JSON object key")
        return result
    obj = json.loads(raw, object_pairs_hook=checked)
    require(isinstance(obj, dict), "Expected JSON object")
    return obj


def offline(root=ROOT):
    raw = (root/"transport-manifest.json").read_bytes()
    m = values(raw)
    require(m["study_id"] == STUDY and m["status"] == "HOLD" and m["format"] == "CSFP-02-transport-v1" and
            set(m["files_sha256"]) == FILES, "Unexpected transport manifest")
    files = {f:(root/f).read_bytes() for f in FILES}
    require({k:sha(v) for k,v in files.items()} == m["files_sha256"], "STOP: frozen transport file hash mismatch")
    require(values(files["execution_config.json"]) == CONFIG and
            core.BASE == {k:CONFIG[k] for k in ("model","temperature","reasoning","max_output_tokens","store","tools")}
            and core.TIMEOUT == CONFIG["timeout_seconds"] and core.N == 200 and core.MODEL == MODEL,
            "STOP: frozen model or transport configuration mismatch")
    jobs = core.validate_jobs(values(files["jobs.json"]))
    return jobs, sha(raw), sha(files["jobs.json"])


def final_gate(approval_raw, receipt_raw, manifest_sha, jobs_sha, commit, approval_sha, bundle_sha):
    require(isinstance(commit,str) and re.fullmatch(r"[a-f0-9]{40}",commit) and
            hex64(approval_sha) and hex64(bundle_sha), "HOLD: exact externally accepted commit and digests required")
    require(sha(approval_raw) == approval_sha, "HOLD: final owner approval SHA-256 mismatch")
    a = values(approval_raw)
    require(a.get("study_id")==STUDY and a.get("approved_commit")==commit and
            a.get("scientific_owner_accepted") is True and a.get("execution_authorized") is True,
            "HOLD: separate scientific-owner acceptance and explicit execution authorization required")
    require(a.get("approval_bundle_sha256")==bundle_sha and a.get("transport_manifest_sha256")==manifest_sha and
            a.get("jobs_sha256")==jobs_sha, "HOLD: owner approval does not bind the final bundle and this transport")
    require(a.get("reference_release_receipt_sha256")==sha(receipt_raw), "HOLD: release receipt SHA-256 mismatch")
    r = values(receipt_raw)
    require(set(r)==RECEIPT_FIELDS and r["study_id"]==STUDY and
            all(type(r[k]) is type(v) and r[k]==v for k,v in core.RELEASE.items()),
            "HOLD: exact sanitized independent-release receipt and required counts missing")
    require(all(hex64(r[k]) for k in ("reference_manifest_sha256","accepted_membership_lock_sha256",
                                     "key_comparison_archive_sha256"))
            and isinstance(r["acceptance_at_utc"],str) and bool(r["acceptance_at_utc"]),
            "HOLD: incomplete reference-release metadata")
    return {"study_id":STUDY,"approved_commit":commit,"owner_approval_sha256":approval_sha,
            "reference_release_receipt_sha256":sha(receipt_raw),"approval_bundle_sha256":bundle_sha,
            "transport_manifest_sha256":manifest_sha,"jobs_sha256":jobs_sha}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--offline-check",action="store_true",help="Verify ZIP files and prompts. Never uses the network.")
    mode.add_argument("--preflight",action="store_true",help="After explicit authorization: GET model metadata only.")
    mode.add_argument("--execute",action="store_true",help="After explicit authorization: run once; no retries.")
    p.add_argument("--approval",type=Path)
    p.add_argument("--release-receipt",type=Path)
    p.add_argument("--expect-commit")
    p.add_argument("--expect-approval-sha256")
    p.add_argument("--expect-final-bundle-sha256")
    p.add_argument("--out",type=Path,default=Path.home()/".local/state/csfp02")
    args=p.parse_args(argv)
    os.umask(0o077)
    try:
        jobs, manifest_sha, jobs_sha=offline()
        if args.offline_check:
            print(f"PASS: 200 exact prompts, 100 pairs (50 AB/50 BA). Transport manifest SHA-256: {manifest_sha}. Execution HOLD.")
            return 0
        require(args.approval is not None and args.release_receipt is not None,
                "HOLD: no final owner authorization or independent release receipt")
        binding=final_gate(args.approval.read_bytes(),args.release_receipt.read_bytes(),manifest_sha,jobs_sha,
                           args.expect_commit,args.expect_approval_sha256,args.expect_final_bundle_sha256)
        auth=core.headers(os.environ)
        if args.preflight:
            core.preflight(core.request_once,auth)
            print("PASS: exact snapshot metadata; 0 inference requests. Verify project Responses write access separately.")
            return 0
        args.out.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        return core.execute(jobs,binding,args.out,auth)
    except (ValueError,TypeError,KeyError,OSError) as exc:
        print(f"STOP: {exc}",file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
