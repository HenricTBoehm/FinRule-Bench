# Blind reference audit — candidate v0.1.2

1. Obtain independent accounting/domain review of RSF-01-r3, including the counterexample suite, coverage criteria and glossary; record scientific-owner acceptance of an immutable rule version before screening.
2. Screen tables without upstream keys or injection details. No reserved slots.
   Reassess the three prior candidates using the same frozen criteria as new
   cases. Seek two clean cases and three distinct nonempty violation sets.
3. A custodian prepares packets containing opaque case ID, exact table,
   frozen rules and the blank assessment template. Keep company headings
   out if feasible without changing substantive evidence; retain the ID map
   separately. Do not give reviewers links to this public repository, keys,
   injection details, earlier audits, quarantine rationales, or each other's
   judgments. Instruct reviewers not to search external sources. Record any
   prior exposure or accidental disclosure. Public-data/model-training
   contamination cannot be ruled out. Separate contexts alone do not prove
   independent error mechanisms.
4. Two reviewers independently assess each case-rule pair. Each returns a
   completed record with applicability, finding, table evidence, calculation,
   reasoning and uncertainty, explicit C1–C5 evidence and scope, and any competing identity. Record reviewer identity/type, configuration,
   rule and table hashes, date and prior exposure. Lock both records before
   any key disclosure, using immutable copies and recorded SHA-256 digests.
5. Validate both completed records using validate_reference.py, then lock
   them with SHA-256 digests and timestamps in append-only, access-controlled
   storage. A qualified adjudicator who has not accessed the upstream key
   reconciles the assessments using only the frozen rules and permitted table
   evidence. Verify calculations, scope/identity evidence and source bindings;
   agreement alone is insufficient. Lock the adjudicated primary reference
   (all five memberships, rationale, reviewer record hashes, rule/table hashes,
   adjudicator identity, exposure declaration, timestamp and digest) or the
   unresolved disposition BEFORE disclosing the upstream key. Preserve the
   original records and lock receipts. A hash detects changes but does not
   by itself enforce immutability or prove chronology; retain access and
   disclosure logs. No adjudicator with known prior key exposure for that
   case may claim key-blind adjudication.
6. Only after the primary reference lock may the custodian disclose the
   upstream key for diagnostic comparison. Log disclosure time, key version,
   discrepancy and eligibility decision separately. The key must not repair,
   upgrade or relabel the primary reference. Exclude unresolved or contaminated
   cases under the frozen criteria. Replace a case if a material conflict
   cannot be explained without changing the locked primary reference.
   New evidence or rubric errors require a separately versioned sensitivity
   analysis or prospective protocol revision and reassessment; preserve the
   original reference. No case-specific exceptions or silent relabeling.
7. Freeze five distinct cases with all 25 case-rule pairs resolved, two
   independent records per pair (50 assessments), and two clean controls
   plus three distinct nonempty reference code sets. Additional screening
   and excluded cases may require more assessments.
8. Before screening, freeze traversal order and eligibility/exclusion policy. Log each considered table, scope, decision and exclusion reason, preserve counts and patterns before/after exclusions, and retain rejected records. If two clean and three distinct nonempty patterns cannot be obtained under frozen semantics, report INFEASIBLE; no retrospective relaxation. Screening and adjudication records remain custodian-side.

Current status: NOT STARTED; rules RSF-01-r3 CANDIDATE, zero released cases.
The previous assistant has seen keys and cannot serve as a blind reviewer
for those cases. Do not distribute this protocol's custodian-side records
to the blind reviewers; distribute only the review packet and blank template.
