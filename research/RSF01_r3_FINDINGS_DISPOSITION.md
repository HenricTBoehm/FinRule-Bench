# RSF-01-r3 — findings disposition

Date: 2026-12-10. Source: reviews/RSF01_r2_Independent_Review.md.
Reviewed r2 commit: 586e8c1b0dc182684e4754dfc62ec7ef6cfde3c1.
Disposition vocabulary: PROPOSED_RESOLUTION (draft change, not verified
closure), OPEN (deferred obligation). No finding is independently closed.

| ID | Severity | r3 action / location | Status | Acceptance evidence still required |
|---|---|---|---|---|
| F-01 | BLOCKER | Rules §§1–2,5–6: table-only identity C5; exclude latent ambiguity | PROPOSED_RESOLUTION | Domain review and actual blinded evidence for each selected BS03/04 finding |
| F-02 | MAJOR | Rules §2: C1–C5 observable boundaries, omissions, reconciliation and conflicts; BS05 whole-table relevant scope | PROPOSED_RESOLUTION | Independent application to synthetic challenges; demonstrate reproducible coverage judgments |
| F-03 | MAJOR | Rules §3: scope, units, disjoint components, total-selection and residual record | PROPOSED_RESOLUTION | Verify unique justified aggregate selection, including NCI/mezzanine examples |
| F-04 | MAJOR | Rules §9 adaptation register; protocol states adapted target | PROPOSED_RESOLUTION | Reviewer acceptance of all semantic departures and final reporting scope |
| F-05 | MAJOR | Rules §8: separate rule membership from complete case reference set | PROPOSED_RESOLUTION | Review R21/R22 and full-code release condition |
| F-06 | MAJOR | Rules §4: explicit presence-only endpoint and eligibility | PROPOSED_RESOLUTION | Review structural-label scenarios; no classification-correctness claims |
| F-07 | MAJOR | Rules §3: exact displayed precision, not actual accounting correctness | PROPOSED_RESOLUTION | Review CX-01 and reporting language |
| F-08 | MAJOR | Blind protocol: separate source-grounding, exposure, locks and adjudication; template coverage fields | PROPOSED_RESOLUTION | Two independently completed, source-grounded records and verified adjudication for each released case |
| F-09 | MAJOR | Pilot protocol: prompt-package estimand; equal ceiling not equal effort | PROPOSED_RESOLUTION | Frozen prompts/settings and interpretation review |
| F-10 | MAJOR | No technical code change in r3; legacy runner and paired reporting mismatch explicitly retained | OPEN | Implement frozen-rule prompt binding and paired summary, test and verify before GO |
| F-11 | MINOR | Rules §§5–6: finite glossary, normalization, unknown-variant policy | PROPOSED_RESOLUTION | Domain approval before freeze; no retrospective whitelist exceptions |
| F-12 | OBSERVATION | Blind protocol: prospective screening log, exclusion flow, INFEASIBLE outcome | PROPOSED_RESOLUTION | Reproducible screening counts/exclusions after freeze, or documented infeasibility |

The F-01 non-identifiability result is not solved for arbitrary tables;
r3 proposes an eligibility restriction rather than a general inference
solution. F-02 coverage criteria cannot prove completeness of the hidden
original statement. They delimit claims to the observable table and may
exclude many or all cases. These are first-party proposed corrections,
not independent domain validation. The five material R revisions and
twelve CX examples are traceable in RSF01_COUNTEREXAMPLE_SUITE.md.
No case data or key inspection, no candidate selection, no model runs.
