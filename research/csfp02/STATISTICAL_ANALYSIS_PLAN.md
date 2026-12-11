# CSFP-02 statistical analysis plan

## Primary endpoint and hypothesis

For each case and arm, score the predicted violation code set against the
frozen five-code reference. Exact code-set match, including exact `NONE`, is
the primary binary endpoint.

Let `p_A` and `p_B` be exact-match probabilities over the 100 prespecified
paired cases. The primary contrast is `delta = p_B - p_A`.

The primary null is `delta = 0`; the alternative is `delta != 0`. The paired
test is a two-sided exact McNemar test at alpha 0.05, conditioning on the
number of discordant pairs. The analysis reports the exact p-value, the
discordant counts (`B-only`, `A-only`), the paired difference, and a 95%
confidence interval for the paired difference using a prespecified exact
discordant-pair interval method. No stratum or arm result supersedes this
endpoint.

## Minimum relevant effect and sensitivity

The preparation target is a 10 percentage-point absolute paired advantage
(`delta >= 0.10`); 15 percentage points is the principal sensitivity value.
Power depends strongly on the discordance rate `q` and is therefore reported
for `q` in {0.20, 0.40, 0.60, 0.80}. The table uses exact enumeration of the
100-pair multinomial model with `p(B-only)=(q+delta)/2`,
`p(A-only)=(q-delta)/2`, and a two-sided exact conditional McNemar rejection
rule at 0.05.

| Discordance q | delta=.10 | delta=.15 | delta=.20 |
|---:|---:|---:|---:|
| .20 | .544 | .933 | 1.000 |
| .40 | .299 | .616 | .878 |
| .60 | .214 | .446 | .704 |
| .80 | .169 | .346 | .569 |

Thus 100 pairs do not guarantee 80% power for a 10-point effect; the
discordance assumption must be accepted with the protocol. This sensitivity
analysis is prospective and will not be replaced by an observed-effect
calculation.

## Secondary endpoints

Report, by arm and stratum:

- coverage, exact match, answered-exact match, and micro-F1;
- abstention, invalid-output, and missing-response rates;
- code-level false positives and false negatives;
- paired outcomes: both, B-only, A-only, neither;
- input/output/reasoning/cached tokens and latency; and
- transport status, incomplete responses, and non-retried failures.

Secondary intervals are descriptive and multiplicity-adjusted claims are not
planned. No causal or general comparative-effectiveness interpretation is
made.

## Missingness and diagnostics

The primary intention-to-protocol denominator is all 100 planned pairs.
Missing, invalid, or abstaining responses are not exact matches. Report a
complete-pair sensitivity analysis separately; do not silently replace,
retry, or impute responses.

CSFP-01 diagnostic categories are operationalized prospectively as:

1. transport/configuration failure;
2. invalid final-line contract;
3. explicit abstention;
4. exact code-set mismatch, separated into false-positive and false-negative
   codes; and
5. pair discordance.

A blinded diagnostic assessor labels mechanism categories from the raw reply
and case-independent parser output without seeing the other arm's reply or
the aggregate result. A second assessor independently labels a prespecified
sample or all disputed cases; disagreements are adjudicated and retained.
Mechanism labels remain exploratory and cannot alter primary scoring.

## Analysis lock

The final case manifest, references, prompt hashes, randomization seed/order,
and analysis code are frozen before execution. Any deviation is logged with
its time and effect on estimands. CSFP-01 is historical and excluded from all
CSFP-02 denominators.
