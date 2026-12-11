# CSFP-02 final offline approval checkpoint

**Reference: released to the restricted custodian/scorer only. Experimental execution: HOLD.**
The owner accepted the locked 500 memberships on 2026-12-11 at
18:33:34.611416 UTC. That acceptance is not final transport approval or run
authorization. No authenticated API metadata check or A/B inference was performed.

- The exact planning/model configuration, paired order, 200 prompts, frozen
  scoring and diagnostic method are bound in `final-approval-bundle.json`.
- `analysis-lock.json` freezes the endpoint, code, paired interval, plan and
  diagnostic algorithm and seed. **No actual diagnostic IDs** are selected until
  terminal outcomes are scored and that file is locked.
- The controlled reference manifest, allocation crosswalk, validator material
  and sealed records stay private. Only aggregate counts/digests, infrastructure,
  and neutral transport instructions are recorded here. The separate Debian
  ZIP includes no scoring data and no authorization or credentials.
- Primary analysis, model snapshot and tool-free, stateless configuration have
  not been changed. Two separately conducted, declared key-blind OpenAI-assisted
  validation passes do not constitute human accounting certification, independent
  errors, external validity, or empirical validation of PADC/DEA.

From the repo root, verify without credentials:

```bash
python3 -B research/releases/csfp-02/verify_final.py --debian /path/to/CSFP-02-Debian-Transport.zip
```

This regenerates and checks the 200-job packet and pair assignments without
requests. The Debian ZIP itself supports `python3 -B run_csfp02.py --offline-check`.
For a reproducible Debian build, point `build_transport.py --repo` at a clean
checkout of the pinned preparation source (not this later release commit); pass
`--runner` the sibling `run_csfp02.py`. Do not change the prepared files to obtain
authorization.

To proceed later, the owner must explicitly approve the exact final commit and
bundle SHA-256 **and** authorize experimental execution. A genuine separate
approval record, exact approved identifiers and a sanitized release receipt
are transport inputs after that decision. No GO record ships here. Exact model
metadata and project Responses write permission/funding remain to be checked
after authorization. Use no other snapshot or settings; no retries or replaced cases.

Scoring is for the restricted environment only. Verify its reference hash with
`verify_final.py --reference` and the plan hash against `analysis-lock.json` before
scoring. Run the existing `research.csfp02.analysis score` command with the
released private manifest, terminal replies and frozen `analysis-plan.json`.
Only then attest closure and run `lock-sample --confirm-outcomes-closed`.
Never attach the reference manifest to transport or diagnostic input.
