# CSFP-02 · preparation checkpoint

**Execution HOLD. Scientific-owner final bundle acceptance HOLD.** Preparation was
authorized at `c3ce92711f32cf1baec7e7ff43a0b28b2b45b12e`. No experiment ran.
This extended exploratory synthetic study is separate from CSFP-01 and from
the suspended FinRule-Bench empirical screening. No general efficacy claim.

- `stimuli/`: all 100 model-facing tables, with opaque names and no reference labels
  or generator metadata in the model-facing files.
- `generate_cases.py`, `validate_candidates.py`: reproducible construction,
  rendering and deterministic *candidate* checks. They do not replace independent
  validation. The seed, blueprints, references, structural metadata and rejection
  audit are distributed only in the separate private custodian package. The public
  integrity manifest binds the private files by hash; do not provide the source
  repository, generator or custodian package to validators or to any model.
- `reference_intake.py`, `templates/`: packet for isolated reference review,
  two sealed reviewer returns, structural checks and comparison, plus separate
  records for adjudication. **No references released: 0/1,000 independent
  assessments and 0/500 released memberships.** Disagreements are not measurable
  before returns from two qualified, separate reviewers. No adjudication is claimed.
- `execution_order.json`: fixed case permutation and balance (50 AB, 50 BA).
  `approval_bundle.json` binds source, draft prompts, order, and private material.
  Its HOLD status is intentional; the authorization templates are not approvals.
- `client.py`: standalone compatible transport and durable per-attempt log. It
  checks explicit commit/bundle/packet authorization and an independent-release
  receipt before even a metadata GET. It does not import the scorer or read
  references. Do not copy any custodian reference file into its transport environment.
- `analysis.py`, `diagnostic_packet.py`: frozen exact-match parser/scorer,
  expanded reporting and paired Newcombe Method 10 interval. See the [statistical
  plan](STATISTICAL_ANALYSIS_PLAN.md). No diagnostic selection IDs exist until
  outcomes are closed.

## Offline verification and reviewer handoff

From the repository root with Python 3.10+:

```bash
python -B -m research.csfp02.prepare --custodian /path/to/private/custodian-files
python -B -m research.csfp02.prepare --draft-jobs /tmp/csfp02-draft-jobs.json
python -B -m research.csfp02.reference_intake packet /tmp/csfp02-blind-review.zip
python -B -m unittest discover -s research/tests -v
python -B -m unittest discover -s research/csfp02 -p 'test_*.py' -v
```

Give the two qualified reviewers separate copies of the blind package and
distinct, access-controlled return locations. Neither may see the generator,
manifests, reports, other's pass or case metadata. Retain the raw returned
records and independently store signed/attributed receipt attestations and file
hashes before comparing. Record conflicts and exclusions; use a designated
adjudicator and preserve the original passes. Structural validation does not
enforce isolation or certify reviewer evidence. No automatic promotion exists.

```bash
python -B -m research.csfp02.reference_intake compare /private/pass1 /private/pass2 /private/compare.json
```

After genuinely independent release, recompute the final approval bundle with
the actual reference, locks and adjudication artefacts (no invented statuses).
Freeze that exact commit, bundle and model settings for explicit owner approval.
Only then may the custodian deliver to transport the model-only jobs JSON and
metadata-only copies of approval, bundle and independent release receipt. Verify
the approved commit and all hashes in a clean checkout before export. With the
API key only in the local environment, run:

```bash
python -B client.py --jobs /transport/jobs.json --approval /transport/approval.json \
  --bundle /transport/approval_bundle.json --release-receipt /transport/release.json \
  --expect-commit APPROVED_FULL_SHA --preflight
```

Require Responses write access for the exact snapshot and all settings. Only
after successful preflight and explicit approval replace `--preflight` with
`--execute`. Never rerun or replace a missing request. Retain the output folder,
including raw provider payloads, attempt ledger, resource usage and replies.
The scorer is offline and requires independently released reference metadata:

```bash
python -B -m research.csfp02.analysis score /private/released.json replies.json /transport/jobs.json analysis.json
python -B -m research.csfp02.analysis lock-sample analysis.json diagnostic-lock.json --confirm-outcomes-closed
```

Generate the blind diagnostic packets only after the outcome lock. Keep arm and
outcome category, the internal-to-opaque map and sampling reason private.
Before scoring agreement or adding second assessments, the custodian converts
returned opaque response IDs back to internal IDs using the locked map.
