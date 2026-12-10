# Adapted FinRule-Bench pilot (v0.1.2 preparation)

GO for rule-semantics review; HOLD for selection and model execution.
Technical checkpoint: [589cdb5](https://github.com/HenricTBoehm/FinRule-Bench/commit/589cdb5f9674976be907459bab78b003d35a20dc).
The user reported 7/7 regression tests passing under Python 3.12.16 and
3/3 source hashes matching at that commit. Not a new test execution.

- RULE_SEMANTICS_v0.1.2.md: RSF-01-r3 candidate definitions; not frozen.
- reviews/RSF01_r2_Independent_Review.md: archived Michelle document review (text retrieved from uploaded file; byte identity not established).
- RSF01_r3_FINDINGS_DISPOSITION.md: all 12 findings tracked; proposed resolutions are not verified closures.
- RSF01_COUNTEREXAMPLE_SUITE.md: 35 traceable synthetic scenarios, not executed tests.
- BLIND_REFERENCE_AUDIT_v0.1.2.md: reviewer/custodian procedure.
- reference_assessment_template.json: blank record, one per reviewer/case.
- PILOT_PROTOCOL.md: five paired cases, 10 calls, two clean controls and three
  distinct violation sets; paired exact-match reporting.
- pilot_manifest.json: HOLD, no released or selected cases.
- preflight_audit.json and quarantine.json: historical findings preserved.

Targeted r3 recheck corrections: key-blind reference lock, realized resource
measurement, and independent reference-record validator. See
REFERENCE_VALIDATION.md and RSF01_r3_FINAL_REVIEW_CHECKLIST.md.
Original benchmark and tested v0.1.1 runner/parser/scorer remain unchanged.
New validation tests require execution; historical 7/7 is not a new result.
Run technical regression tests from repository root with:

    python -m unittest discover -s research/tests -v

    python -m research.run_pilot

The second command must block with HOLD. The old runner is not yet aligned
with frozen clarified rules or revised prompts; paired summary still needs
implementation. Do not switch to GO merely by changing status flags.
No experiment has run; no framework-level normative change.
