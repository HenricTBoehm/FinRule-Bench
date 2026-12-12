# CSFP-02 targeted statistical implementation clarifications

This implementation does not change exact code-set match, the planned 100-pair
denominator, the direction B minus A, the two-sided exact McNemar test, the
prompt contrast, or the exploratory scope. No experimental outputs were used.

## Published paired confidence interval

The equation in the accepted statistical-plan snapshot uses two discordant-cell
proportions and lacks a paired correlation term. It is not Newcombe’s published
paired interval. Under the owner's targeted implementation instruction we use
[Newcombe (1998), §5 Method 10 and Table III](https://www.site.uottawa.ca/~nat/Courses/csi5388/Newcombe.1998.pdf)
([DOI](https://doi.org/10.1002/(SICI)1097-0258(19981130)17:22%3C2635::AID-SIM954%3E3.0.CO;2-C)).
Let e = both exact, b = A only, c = B only, and h = neither. Use Wilson
limits on the marginal exact-match counts e+c and e+b, not just c and b.
The Pearson phi denominator is sqrt((e+c)(e+b)(b+h)(c+h)); its numerator
is e*h-b*c, reduced by n/2 but not below zero when positive, and unchanged
when nonpositive. If the denominator is zero set phi = 0. For the lower
width use x = p_B - L_B and y = U_A - p_A; for the upper width use
x = U_B - p_B and y = p_A - L_A. In either direction the width is
sqrt(x² + y² - 2*phi*x*y). Wilson limits themselves are not continuity
corrected. Clip final limits to [-1,1] only. Tests reproduce six Table III
examples (including zero discordance, zero margins and a balanced degeneracy)
to all four printed decimal places. Exact McNemar and the accepted
prospective IID multinomial power table are checked separately.

The complete-pair sensitivity restricts to two valid non-abstaining code sets
without transport/incomplete outcomes. The intention-to-protocol analysis
keeps all 100 planned pairs: absent replies score false. If available, raw
text from an incomplete response remains scoreable under the unchanged
parser, while the independent transport mark stays visible and the case is
excluded from the complete-pair sensitivity. Family and matched-control
summaries are descriptive, with no standalone significance tests.

## Frozen diagnostic resampling, no IDs selected yet

Freeze algorithm sha256-ranked-hamilton-stratified-SRSWOR-v1 and seed
CSFP-02-diagnostic-20261211-8081acbb before execution. The sampling unit is the
planned response ID `case_id/arm`, not the pair. After execution has closed,
build all 200 response-level observable outcomes, including missing/not sent.
Partition by case stratum × observable outcome category. Allocate 40 base
assessments (20% overall): seek proportional allocation, initially floor each
cell's size/5, then distribute remaining places by descending fractional
part. Break quota ties with SHA-256 rank from the frozen seed. Rank within a
cell by independently domain-separated SHA-256 on the seed, cell and response
ID; take the first quota many without replacement. Share none of the sampling
strata or relative outcomes with assessors. Seeding and functions are frozen
now; actual selected IDs **cannot** exist before terminal outcomes exist. A
custodian must attest closure and record the immutable score file and lock
hash before first diagnostic assessment. Retain the IDs and audit record.

After the first assessment closes, union the locked base IDs with every
response marked UNKNOWN_OR_INDETERMINATE or disputed by assessor one.
Retain base and supplemental IDs separately, deduplicate, then give assessor
two only an opaque ID and the permitted packet, without the inclusion reason
or assessor-one labels. For agreement, report raw agreement and Cohen's kappa
per label, separately for the base sample and for the enriched total when
reported; the enriched set is not a representative sample. Undefined kappa
(identical constant marginals) is null. Keep individual assessments and any
adjudication separately. No diagnostic label changes primary scoring.

## Offline commands and interchange

Run from the repository root. No command in the analysis module calls a model.

- Score: python -m research.csfp02.analysis score MANIFEST REPLIES JOB_PLAN ANALYSIS.json
- After terminal outcomes only: python -m research.csfp02.analysis lock-sample ANALYSIS.json BASE_LOCK.json --confirm-outcomes-closed
- Add assessor-one unknown/disputed IDs: python -m research.csfp02.analysis add-second ANALYSIS.json BASE_LOCK.json FIRST.json SECOND_SELECTION.json
- Agreement: python -m research.csfp02.analysis agreement SECOND_SELECTION.json FIRST.json SECOND.json AGREEMENT.json

Manifest: a RELEASED object with 1,000 independent validator assessments, 500 released memberships, zero unresolved disagreements, and 100 case rows with case_id, stratum,
structural_family, matched_control_group and reference_codes.
Job plan: the array (or object with jobs) of 200 planned rows with case_id,
arm, sequence and prompt_sha256. Replies: array with immutable job bindings
and reply (verbatim or null), request_status, failure_retry_events and usage
when present. Record raw provider responses and attempted/not-sent status in
the transport ledger as well. If the client omits failed rows entirely,
analysis cannot infer attempt status from a missing reply; report the
separate ledger. FIRST and SECOND are arrays of diagnostic assessment
records. Before agreement on the base sample only, build a selection with
all_second_assessment_ids equal to base_ids, and filter SECOND to that set.
Output paths must not exist; keep custodian-side. Diagnostic templates make
unknown or unavailable text explicit; don't infer mechanism from score alone.
