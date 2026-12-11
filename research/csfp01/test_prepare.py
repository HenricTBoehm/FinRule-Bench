import unittest
from research.csfp01 import prepare
from research import run01


class SyntheticPilotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config, cls.cases, cls.jobs, cls.details = prepare.load()

    def test_exact_case_patterns(self):
        self.assertEqual([x["reference_codes"] for x in self.cases],
                         [[], [], ["BS01"], ["BS02"], ["BS03","BS04","BS05"]])
        self.assertEqual(sum(len(x["memberships"]) for x in self.details), 25)

    def test_same_material_and_order(self):
        self.assertEqual([x["arm"] for x in self.jobs], list("ABBAABBAAB"))
        for a,b in zip(self.jobs[::2],self.jobs[1::2]):
            shared=lambda j: (j["prompt"].split("\n\nTASK VARIANT:",1)[0],
                              j["prompt"].split("\n\nSHARED FINAL CONTRACT:",1)[1])
            self.assertEqual(shared(a),shared(b))
            self.assertNotEqual(a["prompt_sha256"],b["prompt_sha256"])
            for job in (a,b):
                self.assertEqual(set(job),{"run_id","sequence","case_id","arm","table_sha256",
                                           "rule_blob","model","prompt_sha256","prompt"})
                self.assertNotIn(job["case_id"],job["prompt"])

    def test_disputed_label_without_identity_fails(self):
        text = self.cases[4]["table"].replace("unrestricted demand deposits","marketable securities")
        with self.assertRaisesRegex(ValueError,"A01 economic identity"):
            prepare.assess(text)
        text = self.cases[4]["table"].replace("cumulative undistributed net profits","profit-like reserve")
        with self.assertRaisesRegex(ValueError,"E02 economic identity"):
            prepare.assess(text)

    def test_absence_without_disclosure_fails(self):
        text = self.cases[0]["table"].replace("anywhere in the consolidated statement","in Equity")
        with self.assertRaisesRegex(ValueError,"No explicit full statement"):
            prepare.assess(text)

    def test_structural_label_repairs_only_bs02(self):
        text=self.cases[3]["table"].replace("| L03 | Liabilities |  |","| L03 | Liabilities | Non-current liabilities |")
        self.assertEqual(prepare.assess(text)[0]["BS02"],"PASS")

    def test_paired_dry_run_and_gate(self):
        self.assertEqual(prepare.dry_run(self.jobs,self.cases)["planned_calls"],10)
        self.assertEqual(self.config["status"],"HOLD")
        with self.assertRaisesRegex(ValueError,"HOLD"):
            run01.prepare_real(prepare.ROOT/"research/run01_config.json",
                               prepare.ROOT/"research/run01_reference_release.json")
