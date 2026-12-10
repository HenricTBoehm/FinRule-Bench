# RSF-01-r3 targeted final review

Scope: current revision, not another review of r2. Review the immutable
commit containing this checklist and the three recheck corrections.
The r2 recheck's finding IDs are distinct from the original r2 review IDs.

| Recheck item | Acceptance criterion |
|---|---|
| F-11 | Both assessments AND primary adjudicated reference locked before upstream key disclosure; key diagnostic only, historical records retained |
| F-14 | Actual token usage and latency recorded per planned call, unavailable measurements null with reason; no DEA/PADC efficacy attribution |
| F-16 | Minimal validator rejects duplicate/missing rules, illegal pairs, missing evidence and malformed hashes; positive/negative fixtures; structural validation not truth or immutable storage |

Also check the existing r3 findings disposition against the current
rules, in particular observable identity, scoped coverage, aggregate
scope, and five-rule reference determinacy. Do not treat already disclosed
limitations or post-freeze technical obligations as new rule blockers.
No new architecture, guard, state, candidate selection or model calls.

## Stopping rule

Report PASS, MATERIAL BLOCKER, or DOCUMENTED LIMITATION for each acceptance
criterion, with exact current-commit source locations. A material blocker
must identify a concrete contradiction or missing necessary condition that
prevents the restricted exploratory pilot from answering its stated
question. Give a minimal correction only for such a blocker.
Nonessential enhancements, generic risks and known scope limitations do
not trigger another general review. If no material semantic blocker remains,
recommend owner acceptance of the immutable rule revision and closure of
the document-review loop. Distinguish readiness for rule freeze from
actual case eligibility and technical execution readiness. The owner must
explicitly approve freeze; any outstanding domain-expertise limitation
must be acknowledged and resolved or explicitly accepted for restricted
exploratory screening, not silently represented as accounting validation.
If a domain qualification is necessary for defensible reference release,
that requirement remains in force. The technical execution gate remains
HOLD until all required reference and implementation checks pass.
If the frozen rules cannot yield five eligible cases, report INFEASIBLE.
