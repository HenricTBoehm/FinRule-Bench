# CSFP-01 exploratory failure mechanisms

These observations describe individual outputs only. They are not causal
claims and do not support general model comparisons.

- **A / SYN-03:** `INVALID_OUTPUT`. The response used `FINAL: VIOLATED BS01`,
  which does not match the frozen final-line contract. The scorer therefore
  did not infer a code from the preceding explanation.
- **A / SYN-04:** `ANSWERED` with `NONE`, while the frozen reference expected
  `BS02`. This was scored as an exact-match failure.
- **A / SYN-05:** `ABSTAIN`. The response described three apparent violations
  but ended with the permitted abstention marker; the scorer preserved this
  as abstention rather than inferring codes.
- **B / SYN-04:** `ANSWERED` with `NONE` against expected `BS02`; this was the
  one non-exact answered B-arm case.

All transport calls completed successfully. These are output/scoring
observations, not diagnoses of model internals.
