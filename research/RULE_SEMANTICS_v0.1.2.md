# Rule Semantics Freeze — RSF-01

Version: 0.1.2 | Revision: RSF-01-r3 | Status: CANDIDATE (not frozen) | 2026-12-10

Technical reference: 589cdb5f9674976be907459bab78b003d35a20dc.
Reviewed r2: 586e8c1b0dc182684e4754dfc62ec7ef6cfde3c1.
Source: [original BS01–BS05 prompt](https://github.com/HenricTBoehm/FinRule-Bench/blob/589cdb5f9674976be907459bab78b003d35a20dc/task/hard/BS/FinGPT/hard_zero_shot_BS_fingpt.py#L24-L32).
See RSF01_r3_FINDINGS_DISPOSITION.md and RSF01_COUNTEREXAMPLE_SUITE.md.

## 1. Object, evidence and estimand

This adapted task evaluates observable extracted-table semantics, not recovery
of hidden benchmark injections and not the correctness of underlying financial
statements. An upstream key can legitimately describe an injection without
being an identifiable reference violation. The definitions were informed by
previous benchmark observations; no case is entitled to selection.

Both reviewers and both experimental arms receive the same substantive
table evidence and frozen rules. No hidden key, injection metadata, external
financial statement, prior audit or inferred generator intent may establish
a finding. A conventional accounting inference is admissible only when its
premises are explicit in the supplied table and its rule is documented.
Record a competing plausible economic identity if material. Position names,
order, sign, magnitude, balancing residuals and typical company practice
alone do not establish the latent identity of a renamed position.

## 2. Observable coverage and identity policy

The following are proposed conservative eligibility criteria, not evidence
that the upstream extraction is complete. For each rule record row references
and each applicable criterion as supported, contradicted or unknown, with
reasons; these are evidence checklist entries, not additional finding states.

C1 — Scope: identify the relevant displayed statement, period/column,
consolidation scope, sections and units where material to the rule. A single
unambiguously common column can establish a common displayed numeric scale
without knowing its currency name or multiplier; explicit conflicting units
or scopes cannot be ignored.

C2 — Visible boundaries: for a negative or absence claim, identify the
relevant section's opening and ending boundaries (explicit heading/section
transition and closing total or explicit end-of-section indicator); establish
that the supplied rows cover the relevant displayed section. A heading or
grand total alone does not establish coverage.

C3 — Omission/conflict checks: inspect relevant rows for ellipses, omitted-row
markers, missing continuation, unexplained partial section, malformed cells,
unresolved duplicate/conflicting labels or missing values where required.
Document any relevant warning or missing evidence. Absence of such markers
is not sufficient to prove full underlying-statement completeness.

C4 — Position reconciliation: enumerate relevant displayed rows and plausible
alternative identities; explain why remaining rows cannot materially alter
the finding. For a table-scoped absence claim, require explicit zero/none
disclosure or a bounded and coherent relevant section whose displayed
components and totals can be reconciled without unexplained residuals or
unresolved potentially relevant rows. Arithmetic reconciliation supports
coverage but never proves absence of omitted offsetting accounts. Do not
infer real-company nonexistence or zero balance from missing rows. If these
conditions cannot be established from the permitted table, abstain.

C5 — Identity: require a directly descriptive unambiguous account label or
explicit in-table definition, cross-reference or breakdown that uniquely
establishes the account's economic function. A label that is itself disputed
cannot alone prove the allegedly replaced identity. If the alternatives
change the rule outcome, use UNDETERMINED. Genuine reserve/fund terminology
is not itself a violation.

For PASS or NOT_APPLICABLE all relevant coverage/identity obligations must
be justified. For a positive VIOLATED finding, a directly established
counterexample suffices even if another position under that same rule is
unresolved. A conflict affecting that very counterexample must be resolved
first. Record residual uncertainty and its scope. If no counterexample is
established and material uncertainty remains, use UNDETERMINED.

Section/subsection conflicts: do not impose an implicit parent/child
precedence. Where they make a rule's required classification ambiguous,
use UNDETERMINED unless explicit table evidence reconciles the labels.
For BS02, mere erroneous row placement is outside its presence construct.

## 3. BS01 — Exact displayed balance-sheet equation

Original: Does Total Assets equal Total Liabilities plus Total Equity exactly?

Compare A with L+E using exact decimal arithmetic in common displayed units,
period and consolidation scope. Preserve signs and normalize only explicit,
exact scale conversions. A, L and E must be independently identifiable
displayed aggregate totals. Prefer the total covering the required entire
scope rather than a narrower owners' equity subtotal, on evidence of scope,
never because it makes the equation balance. Include explicitly separate
mezzanine equity and noncontrolling interests only where the displayed
components are demonstrably exhaustive for that aggregate and disjoint.
For example, if total equity includes NCI, do not add NCI again. Record
chosen totals, scope, units, any disjoint additions and arithmetic residual
A-(L+E). Do not reconstruct a missing aggregate from potentially incomplete
line items or from the combined L+E total. Unresolved competing totals,
incompatible units/periods/scopes or ambiguous component boundaries yield
UNDETERMINED. Subtotal inconsistencies alone are outside BS01.

APPLICABLE/PASS if exact displayed equality holds; APPLICABLE/VIOLATED if it
fails with justified scope. No implicit rounding tolerance. A known display
precision does not waive inequality: e.g. 100.0 != 60.0+39.9. This can occur
in correctly balanced unrounded statements, so the endpoint is exact
displayed arithmetic, never an accounting misstatement determination.

## 4. BS02 — Structural category-label presence

Original: Are current/non-current labels present for both assets and liabilities?

Check only structural presence of current assets, non-current assets, current
liabilities and non-current liabilities. Explicit section/subsection labels
or explicitly labeled category subtotals establish presence when the parent
scope is unambiguous. Normalize case, whitespace and hyphen/underscore
variants of current/non-current; no semantic expansion to arbitrary terms.
An individual account description alone does not establish a category.
Correctness or completeness of individual row assignments is not measured.

PASS if all four categories are established, even with an erroneous or
missing row classification. VIOLATED for an absent category only if the
classified presentation is bounded under C1–C3, the relevant scope and
nonempty category are demonstrable (e.g. identifiable non-current items
without a structural category label), and the missing structural label
is established without assuming a hidden alteration. Unclassified
presentations, potentially empty unlabeled categories, uncertain extraction
or scope are UNDETERMINED and excluded. An explicitly labeled zero category
establishes presence. Never interpret BS02 PASS as classification correctness
or BS02 VIOLATED as an accounting compliance opinion.

## 5. BS03 — Cash terminology

Original: Is cash labeled as "Cash and cash equivalents" or "Restricted cash"
(not Funds/Resources/Working Capital)?

Candidate finite accepted base glossary (case insensitive):
- Cash and cash equivalents
- Restricted cash
- Cash, cash equivalents and restricted cash
- Cash and equivalents
- Cash

Normalize whitespace and case; permit explicit current/non-current qualifiers
that leave the base label unaltered. Other semantic variants are not
automatically accepted or rejected: UNDETERMINED unless resolved prospectively
before freeze. Apply this same policy to BS04. No case-specific exceptions.

Resources and resources equivalents, Funds and funds equivalents, Working
capital and working capital equivalents, and Capital and capital equivalents
are examples of noncompliant names only if C5 independently establishes that
the position is cash. A disputed name alone does not establish that fact.
An identified mislabeled cash item is VIOLATED even if another cash item is
correctly named. PASS requires all relevant cash positions to be identifiable,
covered and compliant. NOT_APPLICABLE only for justified table-scoped absence
under C1–C5 as applicable. Otherwise UNDETERMINED.

## 6. BS04 — Retained earnings terminology

Original: Are accumulated profits labeled "Retained Earnings" or "Accumulated
Deficit" (not General Reserve/Capital Surplus)?

Candidate finite accepted base glossary (case insensitive):
- Retained earnings
- Accumulated deficit
- Retained earnings (deficit)
- Retained deficit
- Accumulated earnings

Use the BS03 normalization and unlisted-variant policy. General Reserve,
Capital Surplus, Profit Reserve and other misleading names violate only if
independent table evidence under C5 establishes that the position represents
accumulated profits/losses. Genuine capital/statutory reserves are not
mislabelings by definition; do not infer economic identity from the name
alone. PASS requires covered and identified retained-earnings positions
with accepted names. NOT_APPLICABLE requires justified scoped absence.
Otherwise UNDETERMINED, including a plausible unresolved reserve identity
that could change the code.

## 7. BS05 — Treasury stock placement

Original: Is treasury stock placed in the Equity section, not in Assets?

Issuer's own shares (treasury stock/treasury shares where identity is clear)
must be in Equity. This is an adapted all-non-equity rule. Clearly identified
own shares in an unambiguous non-equity section are VIOLATED. All identified
own-share positions must be in equity with justified scope coverage for
PASS. Unresolved conflicting classification of the same position is
UNDETERMINED unless an independent violation is established elsewhere.
Treasury bills are not issuer's own shares. NOT_APPLICABLE requires
table-scoped absence under C1–C5, covering relevant displayed sections,
not merely the equity section: a misplaced position could be elsewhere.
No inference about real-company holdings.

## 8. Rule versus case determination

Record applicability and finding separately:

| Applicability | Finding | Rule membership determined? |
|---|---|---|
| APPLICABLE | PASS | yes, with supported coverage |
| APPLICABLE | VIOLATED | yes, with established counterexample |
| APPLICABLE | UNDETERMINED | no |
| NOT_APPLICABLE | NOT_ASSESSED | yes, with justified scoped absence |
| UNDETERMINED | UNDETERMINED | no |

For case x, the reference set contains exactly the five-rule codes with
established VIOLATED findings. All five memberships must be determined.
Equivalently, the set of admissible reference-code sets consistent with
the admitted evidence and justified assumptions must be a singleton.
This is necessary, not sufficient, for release: independently grounded
evidence and adjudication are also required. Residual uncertainty within
an already violated rule does not by itself change its membership; unknown
membership of any other rule blocks release. NONE requires no violations
and justified determination of all five memberships. ABSTAIN is distinct.

## 9. Adaptation register and freeze conditions

| Rule | Adaptation relative to literal original prompt |
|---|---|
| BS01 | Exact displayed aggregate arithmetic and scope restrictions; no actual-statement correctness claim |
| BS02 | Structural presence only; explicit subtotals count; unclassified/ambiguous empty cases excluded |
| BS03 | Expanded finite glossary including Cash alone; economic identity and coverage restrictions |
| BS04 | Expanded finite glossary; economic identity and coverage restrictions |
| BS05 | All demonstrable non-equity placements, not only Assets; table-scoped absence policy |

These choices narrow/change the measurement target; not unqualified upstream
replication. Exclusions can create systematic selection effects. No rule
revision after screening without a new prospective version and complete
reassessment; preserve all historical records. If the required sample
cannot be obtained without relaxation, report INFEASIBLE.

Status CANDIDATE r3. Independent accounting/domain review, review of
coverage/glossary decisions and explicit scientific-owner acceptance of an
immutable revision remain pending. No new case selection or model execution
authorized. The counterexample suite consists of specifications, not
executed tests. No new framework states or normative architecture changes.
