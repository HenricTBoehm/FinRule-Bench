"""Synthetic full-path test; never changes the real release files."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from research import run_pilot as runner

class GoPathTests(unittest.TestCase):
    def test_prepare_and_evaluate_ten_simulated_replies(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            here = root / "research"
            here.mkdir()
            md = "data/multi_rule_violation/BS/BS-MIXED-100.md"
            truth = "data/multi_rule_violation/BS/BS-MIXED-100-truth.json"
            rules = "task/hard/BS/FinGPT/hard_zero_shot_BS_fingpt.py"
            expected = [[], ["BS01"], ["BS03"], ["BS04"], ["BS05"]]
            cases = [{"company": f"Synthetic {i}", "expected": codes}
                     for i, codes in enumerate(expected)]
            payloads = {
                md: "\n".join(f"## {c['company']}\n| Item | Value |\n| Total assets | {i+1} |\n" for i,c in enumerate(cases)),
                truth: json.dumps({"ground_truth": {c["company"]: {"errors": c["expected"]} for c in cases}}),
                rules: "\n".join(f"BS0{i}: Synthetic rule {i}" for i in range(1,6)),
            }
            for path, content in payloads.items():
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding="utf-8")
            manifest = {"status":"GO","source_blobs":{p:runner.git_blob(root/p) for p in payloads},
                        "cases":cases,"arms":["A","B"],"required_cases":5}
            audit = {"status":"GO","cases":{c["company"]:{"status":"GO","key":c["expected"]} for c in cases}}
            def write(name,obj):
                (here/name).write_text(json.dumps(obj),encoding="utf-8")
            write("pilot_manifest.json",manifest)
            write("preflight_audit.json",audit)
            write("quarantine.json",{"cases":{}})
            with patch.object(runner,"ROOT",root), patch.object(runner,"HERE",here):
                jobs, released = runner.prepare()
                self.assertEqual(len(jobs),10)
                self.assertEqual(released,cases)
                self.assertEqual([j["arm"] for j in jobs],["A","B","B","A","A","B","B","A","A","B"])
                self.assertEqual(len({(j["company"],j["arm"]) for j in jobs}),10)
                for i,c in enumerate(cases):
                    pair = [j for j in jobs if j["company"] == c["company"]]
                    self.assertEqual(pair[0]["prompt"].split("\n---\n")[1],pair[1]["prompt"].split("\n---\n")[1])
                    self.assertTrue(all("FINAL: ABSTAIN" in j["prompt"] for j in pair))
                    self.assertTrue(all("expected" not in j and "key" not in j for j in pair))
                replies = []
                for job in jobs:
                    i = int(job["company"].split()[-1])
                    value = " ".join(expected[i]) or "NONE"
                    if job["arm"] == "B":
                        value = ["NONE","ABSTAIN","BS06","BS02","BS05"][i]
                    replies.append({"company":job["company"],"arm":job["arm"],
                                    "reply":"BS01: OK\nFINAL: "+value})
                result = runner.evaluate(replies,jobs,released)
                self.assertEqual(result["A"]["metrics"]["overall_exact"],1)
                b = result["B"]["metrics"]
                self.assertEqual((b["planned"],b["answered"],b["abstain"],b["invalid"]),(5,3,1,1))
                self.assertAlmostEqual(b["overall_exact"],2/5)
                self.assertAlmostEqual(b["answered_exact"],2/3)
                self.assertAlmostEqual(b["answered_micro_f1"],0.5)
                self.assertFalse(any(row["missing"] for arm in result.values() for row in arm["rows"]))
                with self.assertRaisesRegex(ValueError,"duplicate"):
                    runner.evaluate(replies+[replies[0]],jobs,released)
                write("quarantine.json",{"cases":{"Synthetic 0":"test exclusion"}})
                with self.assertRaisesRegex(ValueError,"Quarantined"):
                    runner.prepare()
                write("quarantine.json",{"cases":{}})
                (root/md).write_text("changed",encoding="utf-8")
                with self.assertRaisesRegex(ValueError,"Source drift"):
                    runner.prepare()

if __name__ == "__main__":
    unittest.main()
