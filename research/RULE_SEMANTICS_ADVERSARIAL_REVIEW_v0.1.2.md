# RSF-01 adversarial review — v0.1.2

Date: 2026-12-10
Reviewed commit: 7a2c65b93cb47fcdb6b1e166dc42e343b47f0182
Reviewer: ChatGPT, first-party AI-assisted adversarial review of its own draft.
Not Michelle, not an independent accountant, not a blinded case review.
Sources: RULE_SEMANTICS_v0.1.2.md, BLIND_REFERENCE_AUDIT_v0.1.2.md,
pilot_manifest.json and original BS prompt at the reviewed commit.
No new benchmark tables or keys examined in this review.

Disposition: CONDITIONAL GO for revised candidate RSF-01-r2 review;
HOLD for freeze, candidate selection and model execution.

## Findings and discriminating synthetic examples

All examples below are invented tests of semantics, not benchmark cases or
executed model tests. Expected results are proposed under r2.

| ID | Rule | Adversarial condition | Expected disposition |
|---|---|---|---|
| R01 | BS01 | A=100, L=60, E=40; subtotal sum=99 | PASS; subtotal outside scope |
| R02 | BS01 | A=100, L=60, E=39.9, displayed combined total=100 | VIOLATED; exact arithmetic |
| R03 | BS01 | A=100, L=60, total E=40 includes NCI=5 | PASS; do not add NCI twice |
| R04 | BS01 | A=100, L=60, ordinary E=35, separate mezzanine E=5 | PASS if disjoint scopes demonstrated |
| R05 | BS01 | Two competing equity totals with unclear scope | UNDETERMINED |
| R06 | BS01 | Combined total equals A, but L missing | UNDETERMINED |
| R07 | BS02 | All four category labels present, one item lacks subsection | PASS on presence only |
| R08 | BS02 | Three labels; item text says non-current but no fourth category label | VIOLATED only if complete classified presentation and absence established |
| R09 | BS02 | Explicit category subtotal supplies fourth structural label | PASS |
| R10 | BS02 | Unclassified presentation or unlabeled empty category | UNDETERMINED; exclude from pilot |
| R11 | BS03 | Cash alone is an explicit asset label | PASS under adapted semantics |
| R12 | BS03 | Funds is an asset label with no economic identity evidence | UNDETERMINED, not automatic violation |
| R13 | BS03 | Explicit evidence identifies one mislabeled cash row; restricted cash correctly labeled elsewhere | VIOLATED |
| R14 | BS04 | Capital Surplus is genuinely contributed capital; retained earnings separately identified | PASS if coverage established |
| R15 | BS04 | General Reserve has no independently identifiable economic function | UNDETERMINED if possible retained earnings identity is material |
| R16 | BS04 | Explicit table evidence identifies mislabeled accumulated profits | VIOLATED |
| R17 | BS05 | Treasury bills in assets, no treasury stock in coherent complete equity section | NOT_APPLICABLE if scope coverage established |
| R18 | BS05 | Identifiable treasury stock explicitly classified as liabilities | VIOLATED under adapted semantics |
| R19 | BS05 | Conflicting equity and asset classifications for same position | UNDETERMINED |
| R20 | BS03–05 | Table omits relevant section or indicates truncation | UNDETERMINED absent established violation |
| R21 | All | Known violation plus uncertainty about a different rule | No released reference until all five rule outcomes resolved |
| R22 | All | Same rule has one established violation and one unresolved position | VIOLATED; retain uncertainty and adjudicate coverage |
| R23 | All | No detected violation but insufficient evidence to assess rule | UNDETERMINED; never NONE solely from absence of detection |

## Identifiability countermodel

Consider two possible underlying balance sheets yielding the same displayed
table containing an equity row named General Reserve. In world W1 it is a
genuine reserve; in W2 accumulated profits have been relabeled. If the rest
of the permitted table evidence is identical and does not identify the
economic function, a table-only reviewer cannot distinguish W1 from W2.
The injection key can distinguish them but is withheld from both arms.
Hence an injection label is not sufficient to establish an observable
reference violation. The same issue can arise for cash terminology.
Do not solve this by supplying hidden provenance to only one arm or by
forcing reviewers to infer the injected error. Exclude unidentifiable cases.

## Proposed resolutions in r2

- BS01: explicit total scope, no circular selection of totals.
- BS02: structural subtotal evidence retained; unclassified or unlabeled
  empty-category cases outside eligible pilot population; not an accounting
  compliance opinion.
- BS03: Cash alone accepted prospectively as an adapted terminology decision;
  identity evidence required for anomalous labels.
- BS04: require economic-function evidence rather than label blacklist alone.
- BS05: apply table-scoped absence policy; distinguish conflicting
  classifications from established violations.
- Common aggregation: established violation suffices for a rule; PASS
  requires coverage; uncertainty is not nonapplicability.

## Remaining obligations

An independent reviewer must challenge these operational decisions, especially
whether table completeness and economic function can be established without
external facts, whether the accepted variants are sufficiently explicit,
and whether the eligibility restriction leaves a feasible sample. This review
does not establish that five suitable cases exist. If the frozen rules cannot
support the required two clean and three distinct nonempty patterns, report
infeasibility or revise the protocol prospectively, not the labels.
The user or designated scientific authority must accept an immutable revision
before candidate selection. Do not infer independence from different LLM names.
No test execution or experimental calls in this change.
