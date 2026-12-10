import copy
import unittest
from research.validate_reference import validate

def fixture():
    return {
        "schema_version": "0.1.2", "case_id": "SYN-01",
        "reviewer_id": "synthetic-reviewer", "reviewer_type": "fixture",
        "configuration": "synthetic", "prior_exposure": "none declared",
        "rule_version": "RSF-01-r3", "rule_sha256": "a"*64,
        "table_sha256": "b"*64, "completed_at": "2026-12-10T12:00:00Z",
        "assessments": [
            {"rule": f"BS0{i}", "applicability": "APPLICABLE",
             "finding": "PASS", "reasoning": "synthetic reason",
             "uncertainty": "none", "table_evidence": ["synthetic row"],
             "coverage_evidence": {f"C{j}": {"status": "SUPPORTED",
                                            "reason": "synthetic evidence"}
                                   for j in range(1, 6)},
             "calculation": "100=60+40", "selected_aggregates": "same scope"}
            for i in range(1, 6)
        ]
    }

class ReferenceValidationTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate(fixture()), [])

    def test_legal_pairs(self):
        for a, f in [("APPLICABLE", "VIOLATED"),
                     ("APPLICABLE", "UNDETERMINED"),
                     ("NOT_APPLICABLE", "NOT_ASSESSED"),
                     ("UNDETERMINED", "UNDETERMINED")]:
            rec = fixture()
            rec["assessments"][1].update(applicability=a, finding=f)
            self.assertEqual(validate(rec), [])

    def test_illegal_pair(self):
        rec = fixture()
        rec["assessments"][0].update(applicability="NOT_APPLICABLE", finding="VIOLATED")
        self.assertTrue(validate(rec))

    def test_duplicate_and_missing(self):
        rec = fixture()
        rec["assessments"][1]["rule"] = "BS01"
        self.assertTrue(validate(rec))
        rec["assessments"].pop()
        self.assertTrue(validate(rec))

    def test_missing_evidence(self):
        rec = fixture()
        rec["assessments"][2]["table_evidence"] = []
        self.assertTrue(validate(rec))

    def test_bad_hash_and_timestamp(self):
        rec = fixture()
        rec["table_sha256"] = "not-a-hash"
        rec["completed_at"] = "2026-12-10T12:00:00"
        self.assertGreaterEqual(len(validate(rec)), 2)

    def test_coverage_and_arithmetic(self):
        rec = fixture()
        rec["assessments"][0]["calculation"] = ""
        rec["assessments"][0]["coverage_evidence"]["C1"] = None
        self.assertGreaterEqual(len(validate(rec)), 2)

if __name__ == "__main__":
    unittest.main()
