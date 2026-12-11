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
Newcombe paired-proportion confidence interval defined below. No stratum or
arm result supersedes this endpoint.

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

The multinomial power model assumes independent and identically distributed
paired outcomes. That is an approximation to this stratified synthetic design,
not a claim that generated cases are IID. Observed structural-family and
stratum composition will be reported alongside power interpretation.

## Paired-difference confidence interval implementation

Let `c` be B-only pairs, `b` A-only pairs, and `n=100`. Set `p1=c/n`,
`p2=b/n`, and `delta_hat=p1-p2`. Compute separate 95% Wilson score intervals
`[L1,U1]` and `[L2,U2]` for the two discordant proportions using
`z=1.959963984540054`. Report the Newcombe hybrid interval:

```
lower = delta_hat - sqrt((p1-L1)^2 + (U2-p2)^2)
upper = delta_hat + sqrt((U1-p1)^2 + (p2-L2)^2)
```

The planned pure-standard-library implementation will use integer `b`, `c`,
and `n`, no continuity correction, and clip only final endpoints to `[-1,1]`.
Its offline tests must include zero-discordance cases before full preparation
is accepted. This interval is descriptive alongside the exact McNemar p-value;
neither result supports an equivalence claim.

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

Observable outcome categories retain the existing definitions. Separately,
diagnostic mechanisms are multi-label and operationalized as follows:

1. **Evidence Grounding Failure:** a material table/schedule fact is asserted,
   omitted, or misread contrary to the rendered stimulus.
2. **Inference Failure:** correctly identified evidence is miscomputed,
   miscombined, or used for an unsupported conclusion before rule application.
3. **Rule Application Failure:** the wrong frozen rule, glossary, or test is
   applied to otherwise adequate evidence and inference.
4. **Output Contract Violation:** the raw response fails the frozen parser
   contract, such as a missing, non-terminal, malformed, or invalid final line.
5. **Inappropriate Abstention:** the permitted abstention is emitted despite
   sufficient determinate evidence under the frozen rule.
6. **Unknown or indeterminate mechanism:** the observable record cannot support
   a more specific label or distinguish among labels.

Transport/configuration failure, missing or incomplete responses, and exact
code-set mismatch remain observable outcome/resource categories, not
mechanisms. The diagnostic assessor receives the rendered stimulus, frozen
rule specification, raw response, and parser output, but not the paired
response or aggregate results. Complete arm blinding cannot be guaranteed
because response structure may reveal the prompt condition.

A second assessor labels all cases in a prespecified 20% simple random sample,
stratified by case stratum and observable outcome category, plus every case
initially labelled `UNKNOWN_OR_INDETERMINATE` or disputed by assessor one.
The seed and selected IDs are frozen before assessment. Report raw agreement
and Cohen's kappa per label; multi-label agreement is reported per label.
Disagreements are adjudicated and retained. Mechanism labels cannot alter
primary scoring.

## Analysis lock

The final case manifest, references, prompt hashes, randomization seed/order,
and analysis code are frozen before execution. Any deviation is logged with
its time and effect on estimands. CSFP-01 is historical and excluded from all
CSFP-02 denominators.
