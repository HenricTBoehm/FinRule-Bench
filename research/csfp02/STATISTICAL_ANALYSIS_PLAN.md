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

Use Robert G. Newcombe (1998), [paired score interval, Method 10](https://www.site.uottawa.ca/~nat/Courses/csi5388/Newcombe.1998.pdf), §5 and Table III. Let e = both exact, b = A only, c = B only, h = neither, and n = e+b+c+h. Compute Wilson limits for the marginal proportions p=(e+c)/n and q=(e+b)/n. With X=e×h−b×c, use corrected X'=max(0,X−n/2) for positive X, and X'=X otherwise. The paired correlation phi is X' divided by sqrt((e+c)(e+b)(b+h)(c+h)), or 0 if that denominator is zero. For Wilson limits Lp/Up and Lq/Uq:

- lower = (p−q) − sqrt((p−Lp)² + (Uq−q)² − 2phi(p−Lp)(Uq−q))
- upper = (p−q) + sqrt((Up−p)² + (q−Lq)² − 2phi(Up−p)(q−Lq))

Clip final endpoints to [−1, 1]. Six published Table III examples and a zero-discordance case are tested offline. The superseded Wilson combination of c/n and b/n without a correlation term is not the paired Newcombe interval. The paired effect, all-planned denominator, and exact McNemar test are unchanged. Neither interval nor test establishes equivalence.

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
Freeze the algorithm and seed before execution: SHA-256 rank / Hamilton apportionment, seed `CSFP-02-diagnostic-20261211-8081acbb`. The sampling units are the 200 planned case-arm records. Cell = case stratum × observed outcome category. Allocate floor(cell size / 5), distribute leftover slots by largest remainder with seeded ties, then select within cells by independent seeded hash ranks, without replacement. This gives exactly 40 base selections, including eligible slots whose record is missing. **No selected IDs exist before outcomes are closed.** After outcome closure, but before any diagnostic assessment, record the 40 IDs and bind the selection to the closed outcome file SHA-256. After the first diagnostic pass is locked, add all its disputed or UNKNOWN_OR_INDETERMINATE IDs. Keep this augmentation distinct from the 40 base draws and withhold the selection reason from assessor two. Report raw agreement
and Cohen's kappa per label; multi-label agreement is reported per label.
Disagreements are adjudicated and retained. Mechanism labels cannot alter
primary scoring.

## Analysis lock

The final case manifest, references, prompt hashes, randomization seed/order,
and analysis code are frozen before execution. Any deviation is logged with
its time and effect on estimands. CSFP-01 is historical and excluded from all
CSFP-02 denominators.
