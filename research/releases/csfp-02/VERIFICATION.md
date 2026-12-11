# 2026-12-11 offline verification

- 58 existing regression tests passed: Run 01 (23), CSFP-01 (6), CSFP-02 (29).
- Additional end-to-end offline scoring check passed using the frozen reference
  and plan with synthetic responses only: all 200 planned response slots, the
  100-pair primary denominator, exact/abstention/invalid/missing states, tamper
  refusal, and 40 *mock* diagnostic IDs after mock closure (deleted).
- Materialized Debian bundle passed its offline CLI check, unauthorized live
  mode refusal, sanitized-receipt gate with in-memory mock approval, a full
  200-attempt simulated transport, and replay/tamper rejection. No network
  call or actual diagnostic selection.
- 500/500 memberships and 100/100 complete code sets rechecked against the
  accepted preopening lock. Release restricted to custodian/scorer.
