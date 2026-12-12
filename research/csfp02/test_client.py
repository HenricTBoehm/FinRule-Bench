import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from research.csfp02 import client as c


def jobs():
    out = []
    for i in range(100):
        for arm in ('AB' if i < 50 else 'BA'):
            index = len(out) + 1
            prompt = f'exact prompt {index}'
            out.append(dict(case_id=f'C{i}', arm=arm, sequence=index, prompt=prompt,
                            prompt_sha256=c.digest(prompt.encode())))
    return out


class TransportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root / 'out'
        self.calls = []
        self.special = {}
        self.jobs = jobs()
        self.commit = '1' * 40

    def fake(self, method, path, headers, body=None):
        self.calls.append((method, path, body))
        index = len(self.calls)-1
        if index in self.special:
            value = self.special[index]
            if isinstance(value, Exception):
                raise value
            return value
        if method == 'GET':
            return 200, {}, c.encode({'id': c.MODEL}), None
        self.assertTrue(list(self.out.glob(f'{index:03}-*.started.json')))
        self.assertEqual(json.loads(body), dict(c.BASE, input=self.jobs[index-1]['prompt']))
        obj = {'model':c.MODEL, 'status':'completed', 'id':f'r-{index}', 'output':[
            {'type':'message', 'content':[{'type':'output_text','text':'FINAL: NONE'}]}],
            'usage':{'input_tokens':2, 'output_tokens':3, 'input_tokens_details':{'cached_tokens':0}}}
        return 200, {'x-request-id': f't-{index}'}, c.encode(obj), None

    def execute(self):
        with contextlib.redirect_stdout(io.StringIO()):
            return c.execute(self.jobs, {}, self.out, {}, self.fake)

    def test_exact_200_requests_and_no_replay(self):
        self.assertEqual(self.execute(), 0)
        self.assertEqual([x[:2] for x in self.calls], [('GET','/v1/models/'+c.MODEL)] + [('POST','/v1/responses')]*200)
        r = json.loads((self.out/'replies.json').read_text())
        self.assertEqual(len(r), 200)
        self.assertEqual(r[0]['usage']['cached_tokens'], 0)
        self.assertEqual(r[0]['reply'], 'FINAL: NONE')
        with self.assertRaisesRegex(ValueError, 'replay'):
            self.execute()
        self.assertEqual(len(self.calls), 201)

    def test_failed_metadata_has_zero_inference(self):
        self.special[0] = (403, {}, b'{}', None)
        with self.assertRaisesRegex(ValueError, '0 inference'):
            self.execute()
        self.assertEqual(len(self.calls), 1)
        self.assertFalse(self.out.exists())

    def test_timeout_not_retried_and_http_400_stops(self):
        self.special[1] = TimeoutError()
        self.special[3] = (400, {}, b'{"error":{"code":"unsupported_value"}}', None)
        self.assertEqual(self.execute(), 2)
        self.assertEqual(len(self.calls), 4)
        r = json.loads((self.out/'replies.json').read_text())
        self.assertIsNone(r[0]['reply'])
        self.assertEqual(r[0]['request_status'], 'TimeoutError')
        events = [json.loads(k) for k in (self.out/'attempts.jsonl').read_text().splitlines()]
        self.assertEqual(sum(r['event']=='NOT_SENT' for r in events), 197)

    def test_wrong_response_model_stops(self):
        self.special[1] = (200, {}, b'{"model":"another-model","status":"completed"}', None)
        self.assertEqual(self.execute(), 2)
        self.assertEqual(len(self.calls), 2)

    def test_incomplete_response_preserved_and_status_separate(self):
        raw = c.encode({'model': c.MODEL, 'status': 'incomplete', 'incomplete_details': {'reason':'max_output_tokens'},
                        'output': [{'type':'message','content':[{'type':'output_text','text':'partial'}]}]})
        self.special[1] = (200, {}, raw, None)
        self.special[2] = (400, {}, b'{}', None)
        self.execute()
        self.assertEqual((self.out/'001-C0-A.response.raw').read_bytes(), raw)
        self.assertEqual(json.loads((self.out/'replies.json').read_text())[0]['request_status'],'incomplete')

    def test_bound_release_and_fail_closed(self):
        paths = {k:self.root/k for k in ('jobs','approval','bundle','receipt')}
        paths['jobs'].write_bytes(c.encode({'jobs':self.jobs}))
        paths['bundle'].write_bytes(c.encode({'transport_only':'digests'}))
        receipt = dict(c.RELEASE, study_id=c.STUDY, approved_commit=self.commit)
        paths['receipt'].write_bytes(c.encode(receipt))
        h = lambda k: c.digest(paths[k].read_bytes())
        approval = dict(study_id=c.STUDY, approved_commit=self.commit, execution_authorized=True,
                        scientific_owner_accepted=True, jobs_sha256=h('jobs'), approval_bundle_sha256=h('bundle'),
                        independent_reference_release=dict(c.RELEASE, release_sha256=h('receipt')))
        paths['approval'].write_bytes(c.encode(approval))
        def check():
            return c.gate(*(paths[k] for k in ('jobs','approval','bundle','receipt')),self.commit)
        self.assertEqual(len(check()[0]), 200)
        receipt['validator_assessments'] = 999
        paths['receipt'].write_bytes(c.encode(receipt))
        approval['independent_reference_release']['release_sha256'] = h('receipt')
        paths['approval'].write_bytes(c.encode(approval))
        with self.assertRaisesRegex(ValueError,'receipt mismatch'):
            check()
        approval['execution_authorized'] = False
        paths['approval'].write_bytes(c.encode(approval))
        with self.assertRaisesRegex(ValueError,'authorization required'):
            check()

    def test_plan_rejects_reference_metadata_and_drift(self):
        self.jobs[0]['reference_codes'] = ['BS01']
        with self.assertRaisesRegex(ValueError,'extra metadata'):
            c.validate_jobs({'jobs':self.jobs})
        del self.jobs[0]['reference_codes']
        self.jobs[0]['prompt'] += 'changed'
        with self.assertRaisesRegex(ValueError,'SHA-256 mismatch'):
            c.validate_jobs({'jobs':self.jobs})

    def test_gate_precedes_network_on_cli(self):
        argv = ['--jobs','j','--approval','a','--bundle','b','--release-receipt','r',
                '--expect-commit',self.commit,'--execute']
        with (patch.object(c,'gate',side_effect=ValueError('HOLD')), patch.object(c,'execute') as live,
              contextlib.redirect_stderr(io.StringIO())):
            self.assertEqual(c.main(argv),2)
            live.assert_not_called()
