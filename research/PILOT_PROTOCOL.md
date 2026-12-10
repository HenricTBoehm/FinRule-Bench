# Pilot protocol — candidate v0.1.1

Purpose: compare a conventional rule-checking prompt (A) with a PADC/DEA-inspired
prompt (B), not technical enforcement or independent adjudication. Both arms
receive identical table, original BS01–BS05 definitions and final answer contract.
A is an adapted baseline, not the original benchmark parser. B is prompt-level
role differentiation only. Freeze model/version, sampling, token budget, context,
tool access and order before any calls; fresh isolated contexts, one call per
case and arm, alternate arm order. No reference labels, injection details or
quarantine records in prompts. Public benchmark contamination remains possible.

Preflight: compare each rule, displayed table and key; document applicability,
ambiguity and observed errors separately from injected errors. Do not silently
expand BS01 to subtotal checks or BS02 to row-level correctness. Resolve the
meaning of absent treasury stock and naming variants before release. Five distinct
cases only after independent domain review; exclude quarantined cases from both
arms. Freeze source blobs and case labels. Current candidate list is purposive,
not representative; do not infer general superiority. Palantir is quarantined because exact BS01 equality fails by 10 despite the upstream key. Peloton is held outside the active candidate list pending BS02 clarification. Two replacement slots remain open; no case is released.

Output: exactly one terminal FINAL line with distinct BS01–BS05 codes, NONE,
or ABSTAIN. All other text retained but excluded from primary code parsing.
Malformed/missing responses are INVALID_OUTPUT, not NONE. Report coverage,
abstention, invalid/missing counts, all-planned exact match (nonanswers not
successes), answered-only exact match and answered-only micro-F1. Undefined
ratios are null. Retain all raw responses externally with run metadata.
Do not publish held-out labels to model context. No significance claims from n=5.

Release remains HOLD pending semantic review, model settings and executed tests.

The synthetic GO-path regression uses five fabricated cases and ten simulated replies in an isolated temporary directory. It does not release the real manifest or constitute model evidence.
