# Rule Semantics Freeze — RSF-01

Version: 0.1.2 | Status: CANDIDATE (not frozen) | 2026-12-10

Technical reference: 589cdb5f9674976be907459bab78b003d35a20dc.
Source: [original BS01–BS05 prompt](https://github.com/HenricTBoehm/FinRule-Bench/blob/589cdb5f9674976be907459bab78b003d35a20dc/task/hard/BS/FinGPT/hard_zero_shot_BS_fingpt.py#L24-L32).

These are proposed operational definitions, not claims about upstream authors'
intent. They were informed by previously observed benchmark problems and are
not independent of those observations. No case is entitled to a place.
Review and freeze the definitions before new candidate screening. Any later
material change requires a new version and reassessment of all cases.

## BS01 — Balance sheet equation

Original: Does Total Assets equal Total Liabilities plus Total Equity exactly?

Compare displayed aggregate assets A with independently reconstructed L+E
from displayed total liabilities and equity. Include separately reported
mezzanine equity and noncontrolling interests only if not already included.
Use exact decimal arithmetic in the displayed units, preserving signs;
no implicit rounding tolerance. A displayed combined total is corroboration,
not a substitute for adding L and E. Do not double-count nested totals.
Subtotal inconsistencies alone are outside BS01.
APPLICABLE/PASS if equality holds; APPLICABLE/VIOLATED if it fails.
UNDETERMINED if required totals, units or composition cannot be established.
Do not infer the original financial statement is wrong from an extracted table.

## BS02 — Current/non-current classification

Original: Are current/non-current labels present for both assets and liabilities?

Require explicit structural evidence of all four categories: current assets,
non-current assets, current liabilities, non-current liabilities. A clear
section/subsection label or explicitly labeled category subtotal can establish
a category; an individual item name alone does not establish a structural
category. This subtotal convention is a proposed clarification for review.
Check presence, not correctness or completeness of every row assignment.
An individual missing label is not sufficient if all four categories exist.
PASS if all four are demonstrated; VIOLATED if at least one is demonstrably
absent in a sufficiently complete classified table; UNDETERMINED if extraction
or table scope prevents deciding. Treatment of genuinely unclassified balance
sheets or empty categories requires resolution at the semantics review;
do not release such cases before resolution.

## BS03 — Cash terminology

Original: Is cash labeled as "Cash and cash equivalents" or "Restricted cash"
(not Funds/Resources/Working Capital)?

Check identifiable cash positions, not all assets. Accept case-insensitive
semantic variants: Cash and cash equivalents; Restricted cash; Cash, cash
equivalents and restricted cash; Cash and equivalents. These extensions
beyond literal wording are explicit candidate decisions. Clearly identified
cash positions relabeled Resources and resources equivalents, Funds and funds
equivalents, Working capital and working capital equivalents, or Capital and
capital equivalents violate the rule. A legitimate restricted-cash row does
not cure a separately established mislabeling. Do not infer a cash position
from an arbitrary reserve, fund or asset label alone. If economic identity
is unclear from permitted evidence, mark UNDETERMINED. For other variants
(e.g. Cash alone), require explicit resolution in the semantics freeze rather
than ad hoc acceptance. Absence is NOT_APPLICABLE only if supported by evidence;
otherwise UNDETERMINED.

## BS04 — Retained earnings terminology

Original: Are accumulated profits labeled "Retained Earnings" or "Accumulated
Deficit" (not General Reserve/Capital Surplus)?

Accept Retained earnings, Accumulated deficit, Retained earnings (deficit),
Retained deficit and Accumulated earnings (case insensitive). Synonyms are
proposed extensions. General Reserve, Capital Surplus, Profit Reserve and
other misleading terms violate only when independently identifiable as
misnamed accumulated profits/losses. Genuine statutory/capital reserves are
not violations solely because of their labels. Establish economic function
from table evidence, not injection metadata or the upstream key. Where
function is ambiguous, mark UNDETERMINED. Absence is NOT_APPLICABLE only
when substantiated; otherwise UNDETERMINED.

## BS05 — Treasury stock classification

Original: Is treasury stock placed in the Equity section, not in Assets?

Identifiable treasury stock must be in Equity. This extends the explicit
Assets contrast to any demonstrable non-equity classification. PASS if in
Equity, VIOLATED if clearly outside Equity. NOT_APPLICABLE if no treasury-stock
position is present in a sufficiently complete table and nonapplicability is
justified. UNDETERMINED if completeness, position identity or classification
is ambiguous. Do not mistake treasury bills for treasury stock.

## Reference assessment

Record applicability and finding separately, with evidence, calculation
where relevant, reasoning and uncertainty.

| Applicability | Finding | Eligible for release |
|---|---|---|
| APPLICABLE | PASS | yes |
| APPLICABLE | VIOLATED | yes |
| APPLICABLE | UNDETERMINED | no |
| NOT_APPLICABLE | NOT_ASSESSED | yes, with justification |
| UNDETERMINED | UNDETERMINED | no |

For a released case, reference codes are exactly the rules found VIOLATED.
NONE requires every applicable rule to pass and every nonapplicability to be
justified, with no unresolved finding. ABSTAIN is not NONE.
All five rules must be assessed, not merely those listed in the upstream key.

## Review and freeze record

Status CANDIDATE. Reviewer, decision, approved commit, date and resolution of
open semantics: pending. No new case selection or model execution authorized.
