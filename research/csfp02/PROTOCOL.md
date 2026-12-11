# CSFP-02 protocol specification

**Status: preparation checkpoint; execution HOLD.**  
**Date:** 2026-12-11

CSFP-02 is a standalone controlled synthetic study. It does not extend the
CSFP-01 analysis dataset: the five CSFP-01 cases are historical context only
and will not be counted among the 100 new cases.

## Objective and estimand

The study estimates the within-case difference in exact reference-code-set
match between:

- **A:** the conventional assessment prompt; and
- **B:** the structured TABLE EVIDENCE / INFERENCE / RULE ASSESSMENT prompt.

The primary estimand is `P(B exact) - P(A exact)` over the prespecified
CSFP-02 synthetic case-generation frame. This is not a population estimate for
financial statements, and it is not evidence of general comparative
effectiveness or PADC/DEA efficacy.

CSFP-02 is an **extended exploratory comparative study**, not a confirmatory
study powered to establish a ten-percentage-point effect. Results for the
constructed case set will be reported descriptively; any model-dependent
statistical inference will be explicitly limited to the prespecified synthetic
case-generation frame. A non-significant result will not be interpreted as
equivalence.

## Design

- 100 new synthetic balance sheets, each assessed independently by both arms.
- 200 planned model requests, one per case and arm.
- Five frozen RSF-01-r3 rule memberships per case: 500 total memberships.
- Primary endpoint: exact equality of the predicted and reference violation
  code sets, including the correct empty set.
- Paired order: balanced, reproducibly randomized AB/BA assignment with exactly
  50 AB and 50 BA pairs. A recorded seed and permutation will be part of the
  final approval bundle.
- Fresh stateless contexts; no tools, references, repository links, previous
  replies, or shared model state.

## Proposed allocation

| Stratum | Cases |
|---|---:|
| Clean standard | 10 |
| Clean structurally complex | 10 |
| Isolated BS01 violation | 10 |
| Isolated BS02 violation | 10 |
| Isolated BS03 violation | 10 |
| Isolated BS04 violation | 10 |
| Isolated BS05 violation | 10 |
| Exactly two combined violations | 20 |
| Three or more violations | 10 |
| **Total** | **100** |

The allocation is descriptive and prespecified; the primary analysis pools all
100 pairs. Stratum-specific results are secondary and exploratory.

## Configuration and gates

The final bundle will reuse the approved CSFP-01 request parameters and the
Nano snapshot `gpt-5.4-nano-2026-03-17`: temperature 0, reasoning effort none,
1,536 maximum output tokens, no tools, 60-second timeout, zero retries,
`store=false`, and the existing A/B prompts and scorer. The final configuration
and generated stimuli require separate scientific-owner acceptance. Until then
there must be no inference requests.

FinRule-Bench empirical screening remains suspended. RSF-01-r3 remains frozen.

## Diagnostic assessment boundary

Diagnostic assessment receives the rendered stimulus, frozen rule
specification, raw response, and frozen parser output for one case/arm.
Assessors do not receive the paired-arm response, aggregate results, or the
arm's comparative outcome. Complete arm blinding cannot be guaranteed because
response structure may reveal the prompt condition; this limitation is
recorded rather than treated as absent blinding.

Diagnostic labels are multi-label and may include
`UNKNOWN_OR_INDETERMINATE`. They describe supported observable mechanisms only
and must not claim access to hidden model reasoning.
