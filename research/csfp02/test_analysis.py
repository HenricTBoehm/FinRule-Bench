from unittest import TestCase
from math import isclose

from research.csfp02 import analysis as a


class AnalysisTests(TestCase):
    def test_paper_table_iii(self):
        # Published Table III, pp. 2641–2642 (not statsmodels or independent cases).
        examples = [
            (36, 2, 12, 0, (0.0569, 0.3404)),
            (20, 2, 12, 16, (0.0562, 0.3292)),
            (0, 1, 29, 0, (0.6666, 0.9882)),
            (53, 0, 0, 1, (-0.0729, 0.0729)),
            (27, 0, 0, 27, (-0.0351, 0.0351)),
            (54, 0, 0, 0, (-0.0664, 0.0664)),
        ]
        for e, b, c, h, expected in examples:
            self.assertEqual(tuple(round(x,4) for x in a.paired_newcombe10(e,b,c,h)), expected)
            self.assertEqual(tuple(round(x,4) for x in a.paired_newcombe10(e,c,b,h)), tuple(-x for x in expected[::-1]))

    def test_paired_interval_uses_concordance_and_boundaries(self):
        self.assertNotEqual(a.paired_newcombe10(55,10,20,15),a.paired_newcombe10(70,10,20,0))
        self.assertEqual(a.paired_newcombe10(0,0,100,0)[1],1)
        self.assertEqual(a.paired_newcombe10(0,100,0,0)[0],-1)
        lo,hi=a.paired_newcombe10(50,0,0,50)
        self.assertLess(lo,0);self.assertGreater(hi,0)

    def test_exact_mcnemar(self):
        self.assertEqual(a.exact_mcnemar(0,0),1)
        self.assertEqual(a.exact_mcnemar(0,6),0.03125)
        self.assertEqual(a.exact_mcnemar(2,2),1)

    def test_accepted_prospective_power(self):
        expected=[[.544,.933,1.000],[.299,.616,.878],[.214,.446,.704],[.169,.346,.569]]
        out=[[round(a.prospective_power(100,d,q),3) for d in (.10,.15,.20)] for q in (.20,.40,.60,.80)]
        self.assertEqual(out,expected)

    def fixture(self):
        cases=[dict(case_id=f"C{i:03}",stratum="S" if i<32 else "T",
                    structural_family="L" if i<32 else "R",matched_control_group=f"M{i//4}",
                    reference_codes=[] if i<50 else ["BS01"]) for i in range(100)]
        jobs=[];records=[]
        for i,case in enumerate(cases):
            for arm in "AB":
                job=dict(case_id=case["case_id"],arm=arm,sequence=len(jobs)+1,prompt_sha256=f"{len(jobs)+1:064x}")
                jobs.append(job)
                if i==0 and arm=="A": continue
                reply=("FINAL: NONE" if i<50 else "FINAL: BS01") if arm=="A" or i<95 else "FINAL: ABSTAIN"
                if i==1 and arm=="A": reply="broken"
                records.append({**job,"reply":reply,"request_status":"completed","usage":{"input_tokens":10}})
        return cases,records,jobs

    def test_primary_all_planned_and_sensitivity(self):
        cases,records,jobs=self.fixture()
        result=a.analyze(cases,records,jobs)
        self.assertEqual(result["primary"]["n_pairs"],100)
        self.assertEqual(result["primary"]["A_only"],5)
        self.assertEqual(result["primary"]["B_only"],2)
        self.assertEqual(result["complete_pair_sensitivity"]["n_pairs"],93)
        self.assertEqual(result["by_arm"]["A"]["missing_response_rate"],.01)
        self.assertEqual(result["by_arm"]["A"]["invalid_output_rate"],.01)
        self.assertEqual(result["by_arm"]["B"]["abstention_rate"],.05)
        exp=(2/32-5/68)/2
        self.assertTrue(isclose(result["family_sensitivity"]["family_equal_weight_B_minus_A"],exp))
        self.assertNotIn("exact_mcnemar_p", result["family_sensitivity"]["families"]["L"])

    def test_binding_and_duplicate(self):
        cases,records,jobs=self.fixture()
        with self.assertRaisesRegex(ValueError,"duplicate response"):
            a.analyze(cases,records+[records[0]],jobs)
        records[0]["sequence"]=199
        with self.assertRaisesRegex(ValueError,"binding mismatch"):
            a.analyze(cases,records,jobs)

    def test_diagnostic_sample_stable_and_dedup(self):
        cases,records,jobs=self.fixture()
        obs=a.analyze(cases,records,jobs)["observations"]
        lock=a.sample_second_assessment(obs)
        self.assertEqual(len(lock["base_ids"]),40)
        self.assertEqual(lock,a.sample_second_assessment(list(reversed(obs))))
        self.assertEqual(sum(r["allocation"] for r in lock["cell_allocations"]),40)
        outside=next(r["response_id"] for r in obs if r["response_id"] not in lock["base_ids"])
        inside=lock["base_ids"][0]
        first=[{"response_id":row["response_id"],"labels":["UNKNOWN_OR_INDETERMINATE"] if row["response_id"]==outside else [],
                "disputed":row["response_id"] in (inside,outside)} for row in obs]
        review=a.diagnostic_additions(obs,lock,first)
        self.assertEqual(review["added_ids"],[outside])
        self.assertEqual(len(review["all_second_assessment_ids"]),41)
        wrong={**lock,"frame_sha256":"0"}
        with self.assertRaisesRegex(ValueError,"base lock"):
            a.diagnostic_additions(obs,wrong,first)

    def test_diagnostic_agreement(self):
        label="RULE_APPLICATION_FAILURE"
        p=[{"response_id":str(i),"labels":[label] if i in (0,1) else []} for i in range(4)]
        q=[{"response_id":str(i),"labels":[label] if i in (0,2) else []} for i in range(4)]
        result=a.agreement([str(i) for i in range(4)],p,q)
        self.assertEqual(result[label]["raw_agreement"],0.5)
        self.assertEqual(result[label]["cohen_kappa"],0)
        self.assertIsNone(result["INFERENCE_FAILURE"]["cohen_kappa"])
