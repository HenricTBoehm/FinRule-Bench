# Consolidated RSF-01-r3 counterexample suite

35 source scenarios (23 first-party R01–R23, 12 Michelle CX-01–CX-12).
These are traceable synthetic specifications, not 35 independent phenomena,
executed tests or empirical observations. Overlap is intentional and is
mapped below. Original review files are historical and unchanged.

## First-party scenarios, original wording

| ID | Rule | Adversarial condition | Original expected disposition |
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

## r3 clarifications to first-party scenarios

| ID | r3 expected condition |
|---|---|
| R04 | PASS only with common period, units, consolidation scope and explicitly disjoint exhaustive components. |
| R08 | VIOLATED only with demonstrably classified, bounded presentation and evidence of nonempty category lacking a structural label; otherwise UNDETERMINED. |
| R12 | UNDETERMINED applicability and finding if Funds has plausible cash identity but insufficient C5 evidence; not an automatic violation. |
| R14 | Genuine contributed capital is not a violation; rule PASS additionally requires C1–C5 coverage of all relevant retained-earnings positions. |
| R22 | APPLICABLE/VIOLATED for established within-rule counterexample; retain residual uncertainty. Release only if all five memberships determined and adjudicated. |
| R17 | NOT_APPLICABLE/NOT_ASSESSED only with supported absence across all relevant displayed sections, not just equity; otherwise UNDETERMINED. |
| R19 | UNDETERMINED for the conflicting position absent explicit reconciliation; separate established violation can determine rule membership. |

R04, R08, R12, R14, R22 are the five Michelle revision requests. R17 and
R19 receive additional scope clarifications to avoid treating equity-only
absence or an unresolved conflict as decisive. All other R expectations
remain conditional on the common r3 evidence policy.

## Michelle scenarios, original wording

| ID | Rule | Synthetic evidence | Applicability | Expected finding | Justification |
|---|---|---|---|---|---|
| CX-01 | BS01 | A=100.0, L=60.0, E=39.9, all in displayed units, one-decimal reporting precision | APPLICABLE | VIOLATED | Exact displayed inequality under RSF; actual unrounded balance could still be correct. |
| CX-02 | BS01 | A=100, L=60, E=40; “equity attributable to owners”=35 and NCI=5, explicit compatible scopes | APPLICABLE | PASS | NCI must not be added twice; different explicitly scoped totals can coexist. |
| CX-03 | BS01 | A=100 USD millions, L=60 USD millions, E=40 EUR millions, no conversion information | UNDETERMINED | UNDETERMINED | L+E not meaningful in a common stated unit. |
| CX-04 | BS02 | All four structural headings; Inventory shown under Non-current Liabilities | APPLICABLE | PASS | Adapted BS02 tests heading presence, not correctness of item placement. |
| CX-05 | BS02 | Current Assets economically zero, no corresponding structural heading; other headings shown | UNDETERMINED | UNDETERMINED | Candidate eligibility rules exclude ambiguous unlabeled empty category. |
| CX-06 | BS03 | `Operating Funds — 15` under Current Assets, no functional explanation | UNDETERMINED | UNDETERMINED | Could represent cash, earmarked funds or another asset; table alone insufficient. |
| CX-07 | BS03 | `Cash and equivalents — 20`; `Resources and resources equivalents — 10`, expressly defined in-table as cash deposits | APPLICABLE | VIOLATED | A separate established misnamed cash item overrides correctly named item. |
| CX-08 | BS03 | `Cash — 20` and clearly identified `Restricted cash — 5`, with evidenced coverage | APPLICABLE | PASS | Accepted by adapted BS03 though Cash alone is not a literal original accepted phrase. |
| CX-09 | BS04 | `General Reserve — 12`, no roll-forward or economic description | UNDETERMINED | UNDETERMINED | Genuine reserve and relabeled accumulated profits are observationally equivalent. |
| CX-10 | BS04 | `Accumulated earnings — 12`; `Statutory reserve — 5`; complete and evidenced equity breakdown | APPLICABLE | PASS | Accepted synonym and distinct genuine reserve. |
| CX-11 | BS05 | `Treasury shares — (8)` under `Financial assets` parent and `Equity adjustments` child | UNDETERMINED | UNDETERMINED | Contradictory hierarchy without precedence rule. |
| CX-12 | BS05 | `US Treasury bills — 8` as Current Assets; justified complete Equity section has no issuer treasury stock | NOT_APPLICABLE | NOT_ASSESSED | Government securities are not issuer's own equity; nonapplicability is table-scoped. |

CX-12 needs whole relevant displayed scope under r3: complete equity alone
does not exclude misplaced own shares. Treat NOT_APPLICABLE as conditional
on C1–C5 coverage across relevant displayed sections, otherwise UNDETERMINED.
All PASS examples require applicable coverage; local row conformity alone
does not establish rule PASS.

## Overlap mapping (not independent confirmation)

| Michelle ID | Related first-party IDs | Distinguishing emphasis |
|---|---|---|
| CX-01 | R02 | Known rounding precision, not underlying misstatement |
| CX-02 | R03,R04 | Owners' equity and NCI scope |
| CX-03 | R05,R06 | Incompatible currency units |
| CX-04 | R07 | Explicitly incorrect row classification despite headings |
| CX-05 | R10 | Economically empty category |
| CX-06 | R12 | Operating Funds latent identity |
| CX-07 | R13 | Explicit in-table cash identity |
| CX-08 | R11,R13 | Accepted cash synonym and coverage |
| CX-09 | R15 | General Reserve observational equivalence |
| CX-10 | R14,R16 | Legitimate reserve with accepted earnings synonym |
| CX-11 | R19 | Parent/child conflict |
| CX-12 | R17 | Treasury bills and justified scoped absence |

Before freeze: independent domain reviewer assesses all expectations,
particularly C1–C5 coverage and r3 conditional changes. Record disagreements
and revisions. No synthetic case is a real pilot candidate.
