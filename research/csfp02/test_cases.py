import json
from pathlib import Path
import tempfile
import unittest

try:
 from . import generate_cases as gen, validate_candidates as val
except ImportError:
 import generate_cases as gen
 import validate_candidates as val

# Deliberately separate unit-test seed. It is not the custody seed.
TEST_SEED = 2201260708

class CasesTests(unittest.TestCase):
 def setUp(self):
  self.case = gen.blueprint(0, 0, (), TEST_SEED)
 def test_shape_and_absence(self):
  findings=val.assess(gen.render(self.case))
  self.assertEqual(findings['reference_codes'],[])
  self.assertEqual(findings['assessments']['BS05']['finding'],'NOT_ASSESSED')
 def test_cannot_infer_identity_from_disputed_label(self):
  t=gen.render(gen.blueprint(0,4,('BS03',),TEST_SEED))
  self.assertIn('BS03',val.assess(t)['reference_codes'])
  t=t.replace('Currency on hand and unrestricted bank demand deposits,','Account composition not supplied,')
  with self.assertRaises(ValueError): val.assess(t)
 def test_treasury_precedence_not_assumed(self):
  for f in (0,1):
   t=gen.render(gen.blueprint(f,6,('BS05',),TEST_SEED))
   self.assertEqual(val.assess(t)['reference_codes'],['BS05'])
   clean=gen.render(gen.blueprint(f,6,(),TEST_SEED,force_treasury=True))
   self.assertEqual(val.assess(clean)['assessments']['BS05']['finding'],'PASS')
 def test_label_absence_not_bad_row_placement(self):
  t=gen.render(gen.blueprint(0,3,('BS02',),TEST_SEED))
  self.assertIn('BS02',val.assess(t)['reference_codes'])
  t=t.replace('Contractually settled after more than twelve months, with no current portion.','Payment terms unavailable.')
  with self.assertRaises(ValueError): val.assess(t)
 def test_independent_explicit_absence(self):
  t=gen.render(self.case).replace(val.ABSENCE,'')
  with self.assertRaises(ValueError): val.assess(t)
 def test_not_just_amount_or_title(self):
  x=gen.render(self.case); y=gen.render(gen.blueprint(0,0,(),TEST_SEED+91))
  self.assertNotEqual(val.signatures(x)[0],val.signatures(y)[0])
  self.assertEqual(val.signatures(x)[2],val.signatures(y)[2])
  self.assertEqual(val.signatures(x)[1:],val.signatures(x.replace('Fictional issuer','Not the issuer'))[1:])
 def test_allocation_reproducibility_and_hold(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)/'first'; other=Path(d)/'second'
   gen.build(root,TEST_SEED);gen.build(other,TEST_SEED)
   self.assertEqual((root/'custodian/candidate_manifest.json').read_bytes(),
                    (other/'custodian/candidate_manifest.json').read_bytes())
   report=val.validate_directory(root)
   self.assertEqual(report['candidate_memberships'],500)
   self.assertEqual(report['released_reference_memberships'],0)
   self.assertEqual(report['independent_assessments_received'],0)
   f=next((root/'stimuli').glob('*.md'))
   f.write_bytes(f.read_bytes()+b'\n')
   with self.assertRaisesRegex(ValueError,'hash mismatch'): val.validate_directory(root)

if __name__=='__main__': unittest.main()
