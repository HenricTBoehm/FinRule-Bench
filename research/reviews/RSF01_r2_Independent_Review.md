# Independent Adversarial Review — FinRule-Bench RSF-01-r2

**Review date:** 2026-12-10  
**Repository:** [HenricTBoehm/FinRule-Bench](https://github.com/HenricTBoehm/FinRule-Bench)  
**Branch:** `Research`  
**Review commit:** `586e8c1b0dc182684e4754dfc62ec7ef6cfde3c1`  
**Technical reference commit:** `589cdb5f9674976be907459bab78b003d35a20dc`  
**Reviewer:** Michelle / ChatGPT — independent adversarial *document review* relative to the first-party review, not an independent accountant or empirically blinded evaluator  
**Scientific status:** Review completed; no rule freeze, case release, or model execution authorized.

## A. Source Access Register and review sequence

All six requested documents were directly accessed via the GitHub connector, pinned to the requested commit, except the original benchmark code, which was accessed at the technical reference commit. No upstream solution keys, injection metadata, existing case-level assessments, or quarantine records were inspected.

| Source | Inspected version / blob SHA | Access and limitation |
|---|---|---|
| Original BS01–BS05 prompt, `task/hard/BS/FinGPT/hard_zero_shot_BS_fingpt.py` | Commit `589cdb5…`; blob `43049d13b502efbbecc4023bf72fdad3010c2038` | Direct source inspection, including `HARD_PROMPT`. No upstream data or keys inspected. |
| `research/RULE_SEMANTICS_v0.1.2.md` | Commit `586e8c1…`; blob `371abcd82b9992ebce6c062b0eebf61d6ca30ade` | Direct inspection, **before** first-party review. |
| `research/RULE_SEMANTICS_ADVERSARIAL_REVIEW_v0.1.2.md` | Commit `586e8c1…`; blob `b253c10d7cbe286313e9cea565bd9ad11508c7c5` | Direct inspection **after** initial independent critique. Its header records earlier review commit `7a2c65b…`; this is not an independent accounting review. |
| `research/BLIND_REFERENCE_AUDIT_v0.1.2.md` | Commit `586e8c1…`; blob `0bd97be679233003db28204d389d4d154c7ae6b4` | Direct inspection after first-party review. |
| `research/reference_assessment_template.json` | Commit `586e8c1…`; blob `9dc94814077ae7ad5a8454c3de46b78f17bda0f7` | Direct inspection. |
| `research/PILOT_PROTOCOL.md` | Commit `586e8c1…`; blob `e8020b39c9795f4efc332c5ce6deb5b19603c43b` | Direct inspection. |

**Sequence:** (1) Read original rules and RSF-01-r2. (2) Independently identified concerns about reporting precision, conflicting structural labels, latent account identities, table completeness, and rule/case-level uncertainty. (3) Recorded preliminary critiques before accessing the first-party review. (4) Inspected R01–R23 and compared findings. (5) Inspected blind reference audit, JSON template and pilot protocol. **No deviation from the prescribed document-review order.** This does not constitute a blinded case-level assessment.

**Source URLs:**

- [Original prompt](https://github.com/HenricTBoehm/FinRule-Bench/blob/589cdb5f9674976be907459bab78b003d35a20dc/task/hard/BS/FinGPT/hard_zero_shot_BS_fingpt.py#L24-L32)
- [RSF-01-r2](https://github.com/HenricTBoehm/FinRule-Bench/blob/586e8c1b0dc182684e4754dfc62ec7ef6cfde3c1/research/RULE_SEMANTICS_v0.1.2.md)
- [First-party review R01–R23](https://github.com/HenricTBoehm/FinRule-Bench/blob/586e8c1b0dc182684e4754dfc62ec7ef6cfde3c1/research/RULE_SEMANTICS_ADVERSARIAL_REVIEW_v0.1.2.md)
- [Blind Reference Audit](https://github.com/HenricTBoehm/FinRule-Bench/blob/586e8c1b0dc182684e4754dfc62ec7ef6cfde3c1/research/BLIND_REFERENCE_AUDIT_v0.1.2.md)
- [Reference assessment template](https://github.com/HenricTBoehm/FinRule-Bench/blob/586e8c1b0dc182684e4754dfc62ec7ef6cfde3c1/research/reference_assessment_template.json)
- [Pilot Protocol](https://github.com/HenricTBoehm/FinRule-Bench/blob/586e8c1b0dc182684e4754dfc62ec7ef6cfde3c1/research/PILOT_PROTOCOL.md)

## B. Executive Disposition

**Overall: HOLD — RSF-01-r2 should not be frozen as written.**

RSF-01-r2 is substantially more defensible than a literal interpretation of the original five rules, but observable reference identifiability and reproducible completeness judgments are not yet established. Several adaptations materially change the measurement target relative to the original benchmark and must remain explicit.

| Dimension | Disposition | Reason |
|---|---|---|
| Formal coherence | **CONDITIONAL GO** | Rule-level and case-level determinations are largely consistent; ambiguity remains in coverage and release assumptions. |
| Rule operationalization | **HOLD** | Completeness, reporting scope, terminology and latent account identity require tighter rules or explicit exclusions. |
| Observable reference identifiability | **HOLD** | Some BS03 and BS04 intended errors cannot be identified from the permitted table evidence. |
| Rule Semantics Freeze | **HOLD** | Material ambiguities remain. |
| Candidate screening | **HOLD** | Freeze semantics before screening; do not choose cases now. |
| Blind reference assessment protocol | **CONDITIONAL GO** | Good locking/blinding structure, but independent reference validity is not guaranteed by two agreeing reviewers. |
| Pilot preparation | **GO** | Protocol and engineering design may be prepared without selecting cases or running models. |
| Model execution | **HOLD** | No released cases, frozen rules, or conforming v0.1.2 runner. |

### Rule-specific assessment

**BS01 — Balance-sheet equation:** Exact displayed decimal equality is well-defined when all three relevant aggregate totals are identifiable in a common unit and compatible consolidation scope. It may flag legitimate differences attributable to display precision, and does not demonstrate incorrectness of the financial statement. Subtotal consistency is expressly out of scope. Mezzanine equity, NCI and nested totals can be treated correctly only with non-overlapping, evidenced aggregation scopes. A combined total cannot substitute for independent L and E; a missing aggregate cannot be reconstructed from potentially incomplete components by assumption.

**BS02 — Current/non-current labels:** The adapted rule checks **presence of four structural categories**, not whether every individual balance-sheet position is correctly classified. Explicit category subtotals may supply structural evidence under the candidate RSF, but missing sections, genuinely empty categories and extraction truncation complicate negative determinations. Exclusion of unclassified presentations and unlabeled zero categories narrows the target population, potentially systematically.

**BS03 — Cash terminology:** Acceptance of `Cash` alone and semantic variants beyond the literal original prompt is an explicit adaptation. Not every `Funds`, `Resources` or `Working Capital` line is an identifiable cash position. Multiple positions require position-level assessment; a properly named restricted-cash line cannot cure a separate established mislabeling. Without independent table evidence of economic function, a generator's intended renaming is not necessarily inferable.

**BS04 — Retained earnings terminology:** The label `General Reserve` may denote a genuine reserve or an injected renaming of accumulated profits. The same applies to `Capital Surplus`, which can be genuine contributed capital. A label blacklist cannot establish identity; legitimate synonyms and multiple equity positions must be adjudicated under prospective rules. If the table does not distinguish the worlds, BS04 is not determinately assessable from the permitted evidence.

**BS05 — Treasury stock placement:** `Treasury stock` and `Treasury bills` are different instruments. Equity placement passes and clear non-equity placement violates the **adapted** all-non-equity rule. The original prompt explicitly contrasted equity with assets; applying it also to liabilities is a substantive extension. Absence, conflicting section/subsection labels, and incomplete extraction require separately justified uncertainty or nonapplicability.

## C. Findings Register

Each acceptance criterion below is a proposed review exit condition, not a finding of satisfaction.

| ID | Severity | Exact source location | Problem / counterexample | Consequence for validity | Minimal correction | Acceptance criterion |
|---|---|---|---|---|---|---|
| F-01 | **BLOCKER** | `RULE_SEMANTICS_v0.1.2.md`, `## BS03`, `## BS04` | Two worlds can expose identical `General Reserve` or `Operating Funds` rows while differing in latent economic identity. | Hidden injection labels may not be observable reference truths. | Restrict determinate assessment to identities established by allowed table evidence; otherwise `UNDETERMINED`. | No definitive BS03/04 reference depends solely on undisclosed generator intent. |
| F-02 | **MAJOR** | RSF, `## Common evidence and aggregation policy`, `## BS02`, `## BS05` | “Sufficiently complete” / “structurally coherent full presentation” lack operational criteria. | Reviewers may disagree on absence, PASS and NOT_APPLICABLE. | Declare objective coverage/truncation indicators and conflict policy. | Prospective reviewers apply predeclared coverage tests consistently on synthetic challenges without inferred missing facts. |
| F-03 | **MAJOR** | RSF, `## BS01` | NCI, mezzanine and overlapping subtotals may have incompatible scopes. | Double counting or cherry-picking can fabricate equality or inequality. | State component selection and compatible reporting scope rules. | Unique justified A, L and E selection for every eligible case; otherwise `UNDETERMINED`. |
| F-04 | **MAJOR** | Original prompt `HARD_PROMPT` / RSF `## BS03`, `## BS04`, `## BS05` | `Cash` alone, added synonyms and treasury stock outside any non-equity section are not literal original rules. | The estimand changes from original labels to adapted table semantics. | Version and disclose every material semantic adaptation. | All claims and comparisons identify the adapted task, not unqualified upstream replication. |
| F-05 | **MAJOR** | RSF, `## Reference assessment`; first-party `R21`, `R22` | One within-rule violation is decisive even if other positions remain unknown; uncertainty in **another rule** may still leave full code set ambiguous. | Premature case-level release. | Make separate rule-level and five-rule reference-vector release conditions explicit. | All five code memberships independently determined before case release. |
| F-06 | **MAJOR** | RSF, `## BS02` | All four headings can exist while individual assets/liabilities are wrongly assigned. | BS02 PASS must not be interpreted as classification correctness. | State measured construct explicitly as structural label presence. | Documentation and endpoints preserve this distinction. |
| F-07 | **MAJOR** | RSF, `## BS01` | A=100.0, L=60.0, E=39.9 can reflect rounded displays of an underlying correct equation. | False interpretation as actual accounting misstatement. | Constrain claim to exact displayed-table arithmetic; handle unclear precision/scope as uncertainty or documented restriction. | No inference from extraction inequality to underlying statement incorrectness. |
| F-08 | **MAJOR** | `BLIND_REFERENCE_AUDIT_v0.1.2.md`, steps 3–7 | Two reviewers may share accounting assumptions or prior benchmark exposure. | Agreement is not independent reference proof. | Preserve source-grounded independent evidence, locked disagreements and reasoned adjudication; track contamination. | Every released label has adequate observable support beyond consensus. |
| F-09 | **MAJOR** | `PILOT_PROTOCOL.md`, `## Design`, `## Evaluation` | B's structured evidence/inference/judgment prompt may induce different work, even with equal token ceiling. | Cannot attribute changes to DEA or isolated reasoning separation. | Freeze full prompts, configurations and narrowly define estimand as prompt-package contrast. | Report only the tested contrast and its limited n=5 scope. |
| F-10 | **MAJOR** | `PILOT_PROTOCOL.md`, `## Release boundary` | Legacy runner uses original rules and scorer lacks paired report. | Technical readiness for v0.1.2 cannot be inferred from earlier regression passes. | Implement frozen arm prompts and paired scoring; retest. | Code conforms to v0.1.2 contracts with reproducible tests before model calls. |
| F-11 | **MINOR** | RSF, `## BS03` | Open semantic variant list invites post hoc language decisions. | Reference drift. | Freeze accepted glossary and ambiguity rule. | No case-specific synonym exceptions after freeze. |
| F-12 | **OBSERVATION** | `BLIND_REFERENCE_AUDIT_v0.1.2.md`, steps 2, 6–7 | Excluding ambiguous cases may eliminate intended patterns. | Selection bias and possible pilot infeasibility. | Preserve screening counts, exclusion reasons and allow `INFEASIBLE` outcome. | Eligible sample and exclusions reproducible, without retrospective relaxation. |

## D. Independent Counterexample Suite

Constructed independently as semantic stress tests; **not** screened repository candidates, upstream case records, model executions or empirical findings.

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

**Observational-equivalence pair, BS04.** Both worlds present the same table:

```text
Equity
  Share capital       100
  General Reserve      20
  Total Equity        120
```

- World W1: `General Reserve` is a genuine reserve and is not misnamed accumulated profits.
- World W2: underlying accumulated profits were relabeled as `General Reserve` during benchmark generation.

If no other permitted evidence identifies the function, `π(W1)=π(W2)` but intended original rule outcomes differ. The same construction is possible for `Operating Funds` representing a real fund in W1 versus relabeled cash in W2.

### Formal identifiability audit

Let `W` be the underlying accounting state, `π(W)` the extracted table and `R(W)` the intended assessment. If there are W1 and W2 with

\[
\pi(W_1)=\pi(W_2)=x,\qquad R(W_1)\ne R(W_2),
\]

then a deterministic function `f` operating only on `x` cannot satisfy both `f(x)=R(W1)` and `f(x)=R(W2)`. This is a valid elementary non-identifiability argument, not a claim of theoretical novelty.

- **Logical impossibility:** Uniformly correct deterministic recovery across both indistinguishable worlds.
- **Empirical difficulty:** Accurately identifying an account type across heterogeneous but partly informative tables.
- **Ordinary uncertainty:** A specific case with insufficient evidence to justify PASS or VIOLATED.
- **Probabilistic prediction:** Possible, but priors and statistical correlations do not manufacture distinguishing evidence; identical observed input alone cannot guarantee correctness in both worlds.
- **Upstream injection keys:** May legitimately label a generator's hidden alteration or define an inference benchmark. They do **not** by themselves validate the observability of a reference rule violation to a table-only evaluator. A table-semantics benchmark and an injection-recovery benchmark have different targets.

## E. Individual review of first-party R01–R23

`CONFIRMED` means the described expected outcome is supported **under its stated conditions**, not independently validated on accounting records.

| ID | Disposition | Reason / disagreement |
|---|---|---|
| R01 | **CONFIRMED** | Subtotal inconsistency is outside the aggregate BS01 rule. |
| R02 | **CONFIRMED** | Exact displayed arithmetic yields VIOLATED; no implicit rounding tolerance. |
| R03 | **CONFIRMED** | NCI included in equity is not added again. |
| R04 | **REQUIRES REVISION** | PASS needs explicit compatible reporting scopes and non-overlap of mezzanine/equity components. |
| R05 | **CONFIRMED** | Conflicting equity totals with unknown scopes produce uncertainty. |
| R06 | **CONFIRMED** | Combined total does not replace independently established liabilities. |
| R07 | **CONFIRMED** | Four categories present satisfy a presence-only rule despite an unclassified item. |
| R08 | **REQUIRES REVISION** | Missing category label is VIOLATED only if completeness and actual structural absence are evidenced; empty/truncated sections remain possible. |
| R09 | **CONFIRMED** | Explicit labeled subtotal supplies structural category label under adapted semantics. |
| R10 | **CONFIRMED** | Unclassified or unlabeled empty categories are excluded prospectively, not judged noncompliant. |
| R11 | **CONFIRMED** | Cash alone is PASS under adapted semantics, not literal upstream equivalence. |
| R12 | **REQUIRES REVISION** | Add separate applicability rationale and show why the `Funds` row could actually denote cash. |
| R13 | **CONFIRMED** | Established mislabeled cash item gives VIOLATED despite another correctly labeled restricted-cash position. |
| R14 | **REQUIRES REVISION** | A genuine contributed-capital item is not a violation; overall PASS additionally requires retained-earnings scope coverage. |
| R15 | **CONFIRMED** | Unexplained General Reserve is not automatically mislabeled accumulated profits. |
| R16 | **CONFIRMED** | Independently identifiable misnamed accumulated profits justify violation. |
| R17 | **CONFIRMED** | Treasury bills ≠ treasury stock; justified scope absence can yield NOT_APPLICABLE. |
| R18 | **CONFIRMED** | Treasury stock clearly placed in liabilities violates adapted all-non-equity requirement. |
| R19 | **CONFIRMED** | Contradictory placement requires uncertainty absent a precedence rule. |
| R20 | **CONFIRMED** | Truncation makes unestablished results uncertain; a separately established violation can remain decisive. |
| R21 | **CONFIRMED** | Unknown membership of another rule blocks the complete reference-code set. |
| R22 | **REQUIRES REVISION** | A known violation is decisive within a rule, but residual uncertainty and other-rule uncertainty must remain explicit for case release. |
| R23 | **CONFIRMED** | No detected violation does not imply PASS, or NONE, without sufficient coverage. |

**Counts:** 18 `CONFIRMED`; 5 `REQUIRES REVISION`; 0 `REJECTED`; 0 `NOT ASSESSABLE` (all descriptions directly inspected, not independently tested).

### Assessment semantics and release

The proposed permitted combinations are coherent when interpreted as **rule-level** assessment records:

| Applicability | Finding | Rule-level status |
|---|---|---|
| APPLICABLE | PASS | Determinate only with justified coverage. |
| APPLICABLE | VIOLATED | Determinate if one relevant violation independently established. |
| APPLICABLE | UNDETERMINED | Not releasable. |
| NOT_APPLICABLE | NOT_ASSESSED | Determinate only when table-scoped absence justified. |
| UNDETERMINED | UNDETERMINED | Not releasable. |

A rule can be conclusively VIOLATED even though a second position under the same rule remains unresolved. But **case-level release** requires the membership of **all five codes** to be determined. If `𝓡(x)` is the set of reference-code sets consistent with admitted evidence, a necessary condition is `|𝓡(x)|=1`. This is a consistency restatement, not a new predicate family. The reference assessment template already records separate applicability/finding and evidence; the explanatory release text should emphasize rule-level vs full-case determinacy.

## F. Minimal Revision Proposal — RSF-01-r3

| Classification | Minimal proposed modification |
|---|---|
| **Clarification** | Explicit observable coverage tests, truncation indicators and structural-conflict policy; avoid inferring absence from grand-total agreement. |
| **Clarification** | BS01 reporting-scope and unit policy, and treatment of ordinary equity, mezzanine and NCI without double counting. |
| **Clarification** | Rule-level VIOLATED vs full five-code reference-set determinacy before scientific release. |
| **Benchmark semantics changes** | Version and disclose BS03 `Cash`/synonym adaptations and BS05 all-non-equity extension (and any BS04 synonym adaptations). |
| **Eligibility restrictions** | Exclude cases where economic identity, relevant scope or extraction completeness is not justified by permitted table evidence. |
| **Empirical assumptions** | Reviewer agreement and generator keys may be fallible; separately verify source-bound evidence and adjudicator reasoning. |
| **Unresolved epistemic limitation** | Identical observable tables can encode distinct latent accounting identities; exclusion narrows the sample but does not solve general non-identifiability. |

No new framework guard, status or architectural layer is recommended without an independent counterexample demonstrating necessity. Do not select or relabel actual cases during this rule-review stage.

## G. Blind Reference Audit and Pilot Interpretation

### Blind reference protocol

The procedure appropriately requires two independent, locked assessments of every case-rule pair, withheld upstream keys until after both locks, preserved disagreement, source/version hashes and explicit resolution. It does **not** make two reviewers logically independent sources of accounting truth, eliminate shared LLM training contamination, or guarantee five eligible cases. Reviewer agreement is insufficient for release without independently checkable source grounding. The exclusion of ambiguous cases must be reported and must not be relaxed retrospectively to obtain the target pattern.

The pilot is **not known to be feasible** under current evidence constraints. If two clean and three distinct nonempty violation patterns cannot be found without hidden provenance or relaxed rules, an `INFEASIBLE` outcome is scientifically acceptable.

### Five-pair prompt pilot

- **Arm A:** ordinary rule checking with brief justification.
- **Arm B:** same task, explicitly separate table evidence, inference and final judgment.
- **Controlled conditions proposed:** identical table, clarified rules, model and sampling settings, token ceiling, tools and terminal `FINAL` format; order AB/BA/AB/BA/AB.
- **Primary estimand:** difference in paired terminal exact-match outcomes for **this prompt-package contrast**; it is **not** an estimate of DEA enforcement or independent adjudication.
- **Interpretation:** Equal output budgets do not guarantee equal effort; structured prompting may change deliberation. No confirmatory inference from five pairs.
- **Primary scoring:** preserve all five planned pairs; terminal `ABSTAIN`, `INVALID_OUTPUT` and missing responses are separate non-success types. Secondary answered-only results must not replace the planned denominator.
- **Technical blocker:** Existing runner/parser/scorer still use the legacy task/prompt path, and the paired summary is not implemented. Reported 7/7 regression and 3/3 source-integrity checks at `589cdb5` are historical reports, not a verification of v0.1.2 execution conformance.

Beyond feasibility and descriptive case-level differences, claims of general model superiority, DEA effectiveness, PADC necessity, governance enforcement or population-level validity would exceed the evidence.

## H. Freeze recommendation

**RSF-01-r2: NOT READY TO FREEZE.** Recommend narrowly revised candidate **RSF-01-r3**, followed by independent domain review and formal acceptance before case screening.

Binding proposed exit conditions:

1. Resolve material ambiguities in F-01–F-07 or set explicit prospective eligibility restrictions.
2. Every eligible case must have a uniquely justified complete five-rule reference-code set from permitted table evidence.
3. Independent accounting reviewers must be able to apply the frozen rule definitions without upstream injection metadata.
4. All deviations from the original benchmark semantics must be versioned and clearly disclosed.
5. Eligibility, uncertainty, contamination and infeasibility policies must be fixed **before** screening.
6. Subsequent reference release requires locked source-grounded assessment and adjudication, not agreement alone.
7. Model execution additionally requires runner/prompt/scorer conformance, reproducible regression checks and explicit scientific authorization.

**Research conclusion:** The measurement instrument is not yet demonstrated scientifically defensible for the intended five-case sample. The largest unresolved issue is the possibility that generator labels describe **hidden alterations**, not violations identifiable from the model's permitted extracted-table evidence. A narrower observable-table pilot may be defensible if suitable cases exist. If not, report infeasibility without post hoc rule or label changes.

**Non-actions:** No repository modifications; no upstream key or case data inspection; no candidate selection; no model calls; no scientific release. Productive manifest remains **HOLD**.
