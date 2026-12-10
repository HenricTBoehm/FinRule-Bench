import unittest
from research.output_contract import parse
from research.scorer import score, summarize
from research.run_pilot import prepare, evaluate

class ContractTests(unittest.TestCase):
    def test_reasoning_not_scored(self):
        self.assertEqual(parse("BS01: OK\nBS02: VIOLATED\nFINAL: BS02").codes, {"BS02"})
        self.assertTrue(score("BS01: OK\nFINAL: NONE", [])["exact"])
    def test_invalid(self):
        for reply in ["BS01: OK", "FINAL: BS06", "FINAL: BS01 BS01",
                      "FINAL: NONE BS01", "FINAL: NONE\nFINAL: BS01",
                      "FINAL: NONE\nextra", "", None]:
            with self.subTest(reply=reply):
                self.assertEqual(parse(reply).status,"INVALID_OUTPUT")
    def test_abstain(self):
        r=score("FINAL: ABSTAIN",[])
        self.assertFalse(r["exact"])
        self.assertIsNone(r["fn"])
        self.assertEqual(r["status"],"ABSTAIN")
    def test_metrics(self):
        r=summarize([score("FINAL: NONE",[]),score("FINAL: ABSTAIN",[]),
                     score("FINAL: BS01",["BS02"]),score(None,[])])
        self.assertEqual(r["coverage"],0.5)
        self.assertEqual(r["overall_exact"],0.25)
        self.assertEqual(r["answered_exact"],0.5)
    def test_hold(self):
        with self.assertRaisesRegex(ValueError,"HOLD"):
            prepare()
    def test_missing_pair(self):
        jobs=[{"company":"x","arm":a} for a in ("A","B")]
        r=evaluate([{"company":"x","arm":"A","reply":"FINAL: NONE"}],jobs,[{"company":"x","expected":[]}])
        self.assertTrue(r["B"]["rows"][0]["missing"])
        self.assertEqual(r["B"]["metrics"]["overall_exact"],0)

if __name__ == "__main__":
    unittest.main()
