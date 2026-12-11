"""All scenarios use fabricated tables and simulated replies, never original cases."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from research import run01
from research.normalize_reference import normalize


class Run01Tests(unittest.TestCase):
    def test_synthetic_ten_calls_and_paired(self):
        v = run01.synthetic_dry_run()
        plan = v["plan"]
        r = v["evaluation"]
        self.assertEqual(len(plan), 10)
        self.assertEqual([x["arm"] for x in plan], list("ABBAABBAAB"))
        self.assertEqual(r["paired"], {"both_correct": 2, "only_A_correct": 3,
                                        "only_B_correct": 0, "neither_correct": 0})
        self.assertEqual(r["by_arm"]["A"]["overall_exact"], 1.0)
        self.assertAlmostEqual(r["by_arm"]["B"]["overall_exact"], .4)
        self.assertEqual(r["by_arm"]["B"]["abstain"], 1)
        self.assertEqual(r["by_arm"]["B"]["invalid_output"], 1)
        self.assertEqual(r["by_arm"]["A"]["input_tokens_observed"], 5)

    def test_shared_contract_inputs_and_settings(self):
        config = {"run_id": "X", "order": list(run01.ORDER), "model": {"model_id": "sim"}}
        cases = [{"case_id": f"S{i}", "table": f"table {i}"} for i in range(5)]
        jobs = run01.build_jobs(config, cases, "frozen rules")
        for i in range(5):
            a, b = jobs[2*i:2*i+2]
            self.assertEqual(a["table_sha256"], b["table_sha256"])
            self.assertEqual(a["model"], b["model"])
            self.assertEqual(a["prompt"].split("FROZEN RSF-01-r3 RULES (the same in both arms):\n")[1].split("\n\nTASK VARIANT:")[0], "frozen rules")
            self.assertEqual(a["prompt"].split("SHARED FINAL CONTRACT:\n")[1].split("\n\nTABLE:")[0], b["prompt"].split("SHARED FINAL CONTRACT:\n")[1].split("\n\nTABLE:")[0])

    def test_missing_and_invalid_distinct(self):
        p = run01.synthetic_dry_run()["plan"]
        cases = [{"case_id": f"SYN{i+1}", "reference_codes": []} for i in range(5)]
        records = [{"case_id": x["case_id"], "arm": x["arm"], "sequence": x["sequence"], "prompt_sha256": x["prompt_sha256"], "reply": "invalid"} for x in p[1:]]
        result = run01.evaluate(records, p, cases)
        self.assertEqual(result["by_arm"]["A"]["missing_response"], 1)
        self.assertEqual(result["by_arm"]["B"]["invalid_output"], 5)

    def test_dry_gate_and_blob(self):
        config = {"status": "HOLD", "rule_blob": run01.FROZEN_RULE_BLOB, "order": list(run01.ORDER)}
        manifest = {"status": "HOLD"}
        with self.assertRaisesRegex(ValueError, "HOLD"):
            run01.assert_released(config, {"status": "HOLD"}, manifest, b"anything")
        config.update(status="GO", model={"provider": "x", "model_id": "m", "version": "v",
                                          "max_output_tokens": 200, "sampling": "temp=0"})
        manifest.update(status="GO", rule_semantics={"status": "FROZEN", "approved_commit": "abc"})
        with self.assertRaisesRegex(ValueError, "Source drift"):
            run01.assert_released(config, {"status": "GO"}, manifest, b"anything")

    def test_reference_scoped_hash_and_patterns(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = []
            for i, codes in enumerate([[], [], ["BS01"], ["BS02"], ["BS03"]]):
                path = root / f"table{i}.txt"
                path.write_text(f"table {i}", encoding="utf-8")
                data.append({"case_id": f"SYN-{i}", "table_path": path.name,
                             "table_sha256": run01.digest(path.read_bytes()),
                             "reference_lock_sha256": "a"*64, "reference_codes": codes})
            cases = run01.read_released_cases({"cases": data}, root)
            self.assertEqual(len(cases), 5)
            data[0]["table_sha256"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "Source drift"):
                run01.read_released_cases({"cases": data}, root)

    def test_duplicate_replies_rejected(self):
        x = run01.synthetic_dry_run()
        plan = x["plan"]
        cases = [{"case_id": f"SYN{i+1}", "reference_codes": []} for i in range(5)]
        r = {"case_id": "SYN1", "arm": "A", "sequence": 1, "prompt_sha256": plan[0]["prompt_sha256"], "reply": "FINAL: NONE"}
        with self.assertRaisesRegex(ValueError, "duplicate"):
            run01.evaluate([r, r], plan, cases)

    def test_normalization_preserves_exposure_and_raw(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            record = {"schema_version":"0.1.2", "case_id":"SYN", "reviewer_id":"R", "reviewer_type":"synthetic",
                      "configuration":"offline", "prior_exposure":"previous FinRule discussion", "rule_version":"RSF-01-r3",
                      "rule_sha256":"a"*64, "table_sha256":"b"*64, "completed_at":"2026-12-10T12:00:00Z",
                      "assessments": []}
            for i in range(1,6):
                record["assessments"].append({"rule":f"BS0{i}","applicability":"APPLICABLE","finding":"PASS",
                     "reasoning":"synthetic", "uncertainty":"none", "table_evidence":["synthetic line"],
                     "coverage_evidence":{f"C{j}":{"status":"SUPPORTED","reason":"synthetic"} for j in range(1,6)},
                     "calculation":"A=L+E", "selected_aggregates":"synthetic scope"})
            src, dst = root/"raw.json", root/"normalized.json"
            src.write_text(json.dumps(record,ensure_ascii=False),encoding="utf-8")
            raw = src.read_bytes()
            result = normalize(src, dst)
            self.assertTrue(result["raw_preserved"])
            self.assertEqual(raw,src.read_bytes())
            self.assertEqual(json.loads(dst.read_text()), record)
            self.assertEqual(json.loads(dst.read_text())["prior_exposure"], "previous FinRule discussion")
            with self.assertRaisesRegex(ValueError,"overwrite"):
                normalize(src,dst)

    def test_sequence_and_prompt_binding(self):
        x = run01.synthetic_dry_run()
        plan = x["plan"]
        cases = [{"case_id": f"SYN{i+1}", "reference_codes": []} for i in range(5)]
        bad = {"case_id": "SYN1", "arm": "A", "sequence": 2,
               "prompt_sha256": plan[0]["prompt_sha256"], "reply": "FINAL: NONE"}
        with self.assertRaisesRegex(ValueError, "sequence or prompt"):
            run01.evaluate([bad], plan, cases)

    def test_token_null_reason(self):
        u=run01.usage({"usage":{"input_tokens":123,"latency_ms":None,
                                  "latency_ms_missing_reason":"provider outage"}})
        self.assertEqual(u["latency_ms_missing_reason"],"provider outage")
        self.assertIsNone(u["latency_ms"])
        with self.assertRaisesRegex(ValueError,"Invalid realized"):
            run01.usage({"usage":{"output_tokens":-3}})

if __name__ == "__main__":
    unittest.main()
