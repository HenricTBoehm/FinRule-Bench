from collections import Counter
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from research.csfp02 import prepare as p, client, reference_intake, diagnostic_packet, analysis


class PreparationTests(unittest.TestCase):
    def test_exact_prompt_bindings_and_balanced_order(self):
        jobs, bundle=p.verify()
        plan=client.validate_jobs(jobs)
        self.assertEqual(len(plan),200)
        for a,b in zip(plan[::2],plan[1::2]):
            shared=lambda j:(j["prompt"].split("\n\nTASK VARIANT:",1)[0],
                              j["prompt"].split("\n\nSHARED FINAL CONTRACT:",1)[1])
            self.assertEqual(shared(a),shared(b))
            self.assertNotEqual(a["prompt_sha256"],b["prompt_sha256"])
        c=p.read(p.HERE/"execution_config.json")
        self.assertEqual(client.BASE,{k:c[k] for k in client.BASE})
        self.assertEqual(c["timeout_seconds"],client.TIMEOUT)

    def test_review_packet_contains_no_reference_data(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"review.zip"
            reference_intake.packet(out)
            with ZipFile(out) as z:
                self.assertEqual(len(z.namelist()),103)
                self.assertIsNone(z.testzip())
                for path in z.namelist():
                    self.assertNotIn("custodian/",path)
                for k,v in {x["case_id"]:x["table_sha256"] for x in p.read(p.HERE/"execution_order.json")["pairs"]}.items():
                    self.assertEqual(p.sha(z.read(f"statements/{k}.md")),v)

    def test_no_live_authorization_in_prep(self):
        with tempfile.TemporaryDirectory() as d:
            head=p.SOURCE
            jobs,_=p.verify()
            f=Path(d)/"jobs.json";p.write(f,jobs)
            with self.assertRaisesRegex(ValueError,"HOLD"):
                client.gate(f,p.HERE/"templates/execution_approval.NON_AUTHORIZING.json",
                            p.HERE/"approval_bundle.json",
                            p.HERE/"templates/independent_release.NON_AUTHORIZING.json",head)

    def test_diagnostics_contain_no_paired_or_outcome_information(self):
        jobs,_=p.verify()
        candidates={j["case_id"]:{"case_id":j["case_id"],"stratum":"fake",
                    "structural_family":"fake","matched_control_group":"fake","reference_codes":[]}
                    for j in jobs["jobs"]}
        rows=[{k:j[k] for k in ("case_id","arm","sequence","prompt_sha256")} |
              {"reply":"FINAL: NONE","request_status":"completed"} for j in jobs["jobs"]]
        doc=analysis.analyze({"cases":list(candidates.values())},rows,jobs)
        with tempfile.TemporaryDirectory() as d:
            d=Path(d)
            p.write(d/"result.json",doc);p.write(d/"replies.json",rows)
            lock=analysis.sample_second_assessment(doc["observations"])
            self.assertEqual(len(lock["base_ids"]),40)
            lock["analysis_file_sha256"]=p.sha((d/"result.json").read_bytes())
            p.write(d/"lock.json",lock)
            diagnostic_packet.make(d/"result.json",d/"replies.json",d/"lock.json",
                                   d/"packet.zip",d/"mapping.json")
            with ZipFile(d/"packet.zip") as z:
                items=[x for x in z.namelist() if x.startswith("responses/")]
                self.assertEqual(len(items),200)
                for x in items:
                    one=json.loads(z.read(x))
                    self.assertEqual(set(one),{"response_id","statement","raw_reply","parser_output"})
                    self.assertEqual(set(one["parser_output"]),{"status","predicted_codes"})
                    self.assertNotIn("/",one["response_id"])

    def test_reference_intake_checks_both_locked_returns(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            table_hashes={x["case_id"]:x["table_sha256"] for x in p.read(p.HERE/"execution_order.json")["pairs"]}
            rulesha=p.sha(p.RULE.read_bytes())
            for i in (1,2):
                directory=root/str(i);directory.mkdir()
                hashes={}
                for cid,h in table_hashes.items():
                    assess=[]
                    for code in sorted(reference_intake.CODES):
                        assess.append({"rule":code,"applicability":"APPLICABLE","finding":"PASS",
                            "reasoning":"MOCK ONLY","uncertainty":"None in mock",
                            "table_evidence":["Mock line"],
                            "coverage_evidence":{f"C{k}":{"status":"SUPPORTED","reason":"Mock"} for k in range(1,6)},
                            "calculation":"1=1","selected_aggregates":"Mock"})
                    if i==2 and cid==next(iter(table_hashes)):
                        assess[0]["finding"]="UNDETERMINED"
                    data={"schema_version":"0.1.2","case_id":cid,"reviewer_id":f"MOCK{i}","reviewer_type":"fixture",
                          "configuration":"simulated","prior_exposure":"none in simulation","rule_version":"RSF-01-r3",
                          "rule_sha256":rulesha,"table_sha256":h,"completed_at":"2026-12-11T00:00:00Z",
                          "assessments":assess}
                    f=directory/(cid+".json");p.write(f,data);hashes[cid]=p.sha(f.read_bytes())
                receipt={"pass":f"PASS_{i}","reviewer_id":f"MOCK{i}","generator_involved":False,
                    "other_pass_access":False,"prior_disallowed_access":False,"source_materials_only":True,
                    "locked_at":"2026-12-11T01:00:00Z","assessment_sha256":hashes}
                p.write(directory/"reviewer_receipt.json",receipt)
            out=root/"comparison.json"
            reference_intake.compare(root/"1",root/"2",out)
            result=p.read(out)
            self.assertTrue(result["status"].startswith("HOLD"))
            self.assertEqual(result["structurally_checked_memberships"],1000)
            self.assertEqual(len(result["disagreements"]),1)
            self.assertEqual(len(result["underdetermined"]),1)
            first=next((root/"1").glob("S-*.json"))
            first.write_bytes(first.read_bytes()+b" ")
            with self.assertRaisesRegex(ValueError,"hash discrepancy"):
                reference_intake.compare(root/"1",root/"2",root/"other.json")

    def test_real_plan_mock_transport_existing_scorer(self):
        import contextlib
        import io
        jobs,_=p.verify()
        plan=client.validate_jobs(jobs)
        calls=[]
        def mock(method,path,headers,body=None):
            calls.append((method,path))
            if method=="GET":
                return 200,{},p.encoded({"id":client.MODEL}),None
            sent=json.loads(body)
            self.assertEqual(sent,dict(client.BASE,input=plan[len(calls)-2]["prompt"]))
            fake={"model":client.MODEL,"status":"completed","output":[
                {"type":"message","content":[{"type":"output_text","text":"FINAL: NONE"}]}]}
            return 200,{"x-request-id":"mock"},p.encoded(fake),None
        references=[{"case_id":x["case_id"],"stratum":"MOCK","structural_family":"MOCK",
                     "matched_control_group":"MOCK","reference_codes":[]} for x in plan[::2]]
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"mock"
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(client.execute(plan,{"mock":True},out,{},mock),0)
            self.assertEqual(calls,[("GET","/v1/models/"+client.MODEL)]+[("POST","/v1/responses")]*200)
            result=analysis.analyze({"cases":references},p.read(out/"replies.json"),jobs)
            self.assertEqual(result["primary"]["both_exact"],100)
