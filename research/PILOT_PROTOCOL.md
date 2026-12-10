# Pilot protocol — candidate v0.1.2

Status: GO for preparation; HOLD for model execution.
Technical reference: 589cdb5f9674976be907459bab78b003d35a20dc.

## Design

Five distinct cases, each once in both arms (10 model calls). Two independently
confirmed clean cases and three cases with distinct nonempty violation sets.
No prior candidate has a reserved slot. Report screening exclusions and permit INFEASIBLE without retrospective relaxation. Select only after RSF-01 is frozen;
see RULE_SEMANTICS_v0.1.2.md and BLIND_REFERENCE_AUDIT_v0.1.2.md.

A: ordinary rule checking with brief justification.
B: same task, explicitly separate table evidence, inference and final judgment.
This is a prompt-package contrast on adapted observable-table semantics, not injection recovery, independent DEA release or technical enforcement. Equal token ceilings do not establish equal reasoning effort; no isolated causal attribution to evidence/inference separation. Both arms use identical tables, frozen clarified rules, model
version, token budget, sampling settings, tool access and FINAL format.
Fresh context for every call; order AB / BA / AB / BA / AB.
Freeze prompts, settings and case order before calls. No keys, injection
details, prior assessments or quarantine records in model context.
Public benchmark contamination remains possible.

## Evaluation

Primary outcome: exact match of terminal FINAL codes against the released
reference set. Report five paired outcomes as counts: both correct, only A,
only B, neither correct. Denominator is five planned pairs. ABSTAIN,
INVALID_OUTPUT and missing remain separately visible by case and arm;
none is a primary success. Report coverage, overall and answered-only exact
match, answered-only micro-F1 as secondary diagnostics; undefined ratios null.
Retain raw outputs and run metadata. For each of the ten planned calls,
record case ID, arm, order, exact model/version, configuration, request status,
provider-reported input/output token counts (reasoning and cached tokens
separately where available), elapsed wall-clock latency in milliseconds,
and any failure/retry event. Do not estimate unavailable provider counts:
use null with a reason. Measure elapsed latency consistently from request
start to terminal response or failure; record timeout policy and report
failed calls separately. No unplanned replacement calls. Report realized
token use and latency descriptively by arm and pair, alongside the primary
endpoint; equal ceilings do not equalize realized effort. No confirmatory
inference from n=5.

## Release boundary

The existing v0.1.1 runner/parser/scorer/tests remain unchanged. The runner
still extracts the original rules and uses the old prompt variant, and the
scorer does not yet emit the proposed paired summary. Before GO a separate
technical change must bind the frozen rules, match the arm definitions,
implement paired reporting and pass regression tests. Do not use the legacy
GO path as evidence of v0.1.2 conformance.

The previous preflight audit is historical, not a blinded reference record.
No cases released. Palantir remains quarantined; Peloton is held pending
semantics and independent review. The genuine manifest remains HOLD.
No model calls. No changes to original benchmark files.
