# FinRule-Bench v0.1.2 — Run 01 Technical Preparation

Status: TECHNICAL IMPLEMENTATION / PRODUCTIVE HOLD (11 December 2026).
This is an offline operational implementation, not a scientific release or a change to RSF-01-r3.

## Frozen sources and architecture

- RSF-01-r3: research/RULE_SEMANTICS_v0.1.2.md; Git blob e540d7fc0936201983276d9cef7724aa918a7d4b.
- Reference commit: 8323120ad25985f1e3ed70a06adc555e9fd658ad.
- New entry point: python -m research.run01. It NEVER calls a model or network API.
- Legacy run_pilot.py remains unchanged and is not the v0.1.2 execution path.
- Exactly five paired cases and ten planned calls, in order AB / BA / AB / BA / AB.
- Both arms use identical table bytes, pinned complete RSF text, model configuration, output-token ceilings and FINAL contract.
- A: conventional checking with brief justification. B: explicit TABLE EVIDENCE / INFERENCE / RULE ASSESSMENT separation.
- This is a prompt-package feasibility contrast, not an isolated DEA or PADC causal test.

## Three explicit HOLD gates

All three must independently be GO before a real plan can be generated.

1. research/pilot_manifest.json: status GO; rule_semantics.status FROZEN; owner-approved immutable commit recorded.
2. research/run01_reference_release.json: status GO; exactly two clean and three distinct nonempty independently released cases. Each record requires case_id, repository-relative table_path, verified table_sha256, reference_codes and adjudicated reference_lock_sha256. Scoring-only key data must never be shown to the model.
3. research/run01_config.json: status GO, fixed blob and order, nonempty provider/model/version/sampling, positive max_output_tokens and a fixed tool-access configuration.

Both new configuration files and the existing productive manifest are HOLD in this commit. No case is selected or scientifically released. The underlying blind reference and accounting-domain requirements remain binding. If five eligible cases are unavailable under frozen rules, report INFEASIBLE.

## Safe offline checks

    python -m unittest discover -s research/tests -v
    python -m research.run01 --synthetic-dry-run --out synthetic_run01_result.json
    python -m research.run01 --plan   # expected: HOLD error

The synthetic dry run uses fabricated tables and ten simulated replies, not model calls. Synthetic numbers cannot be interpreted as model effectiveness.

## Real plan (only after all gates have passed)

    python -m research.run01 --plan --config research/run01_config.json --release research/run01_reference_release.json --out run01_plan.json

This produces ten sequential jobs. A separately authorized operator must execute each job in its own fresh context with exactly the planned prompt and same frozen provider configuration and token ceiling. Do not copy reference codes or adjudication files into the model context. Do not make unplanned replacement calls.

For each planned call, record a JSON object with case_id, arm, sequence, prompt_sha256 (from the plan), reply (string or null), request_status, failure_retry_events and usage. Usage fields: input_tokens, output_tokens, reasoning_tokens, cached_tokens, latency_ms. Missing provider counts must be null with a corresponding field_missing_reason. Do not estimate realized effort from token ceilings. Keep timestamp, provider request identity, exact model/version, failure and timeout evidence in the private run log. Sequence and prompt hash are checked during scoring.

Example simulated response entry (replace SHA with the planned digest; not a real observation):

    {
      "case_id": "SYN1", "arm": "A", "sequence": 1,
      "prompt_sha256": "<planned prompt sha256>",
      "reply": "Synthetic justification\nFINAL: NONE",
      "request_status": "SIMULATED", "failure_retry_events": [],
      "usage": {
        "input_tokens": null, "input_tokens_missing_reason": "not measured",
        "output_tokens": null, "output_tokens_missing_reason": "not measured",
        "reasoning_tokens": null, "reasoning_tokens_missing_reason": "not exposed",
        "cached_tokens": null, "cached_tokens_missing_reason": "not exposed",
        "latency_ms": null, "latency_ms_missing_reason": "not measured"
      }
    }

## Offline scoring

    python -m research.run01 --score run01_responses.json --config research/run01_config.json --release research/run01_reference_release.json --out run01_score.json

Paired outcomes: both_correct, only_A_correct, only_B_correct and neither_correct. Diagnostics: ABSTAIN, INVALID_OUTPUT, MISSING_RESPONSE; per-arm primary exact match (five planned calls), answered-only diagnostics and descriptive measured tokens/latency. Missing/invalid/unanswered outcomes are never primary successes. No confirmatory inference from n=5.

## Reviewer-record normalization

    python -m research.normalize_reference original_assessment.json separate_normalized_assessment.json

The source is unchanged. The output is sorted UTF-8 JSON with a terminal newline and equivalent JSON values. The routine applies existing structural validation, rejects duplicate keys, rejects unsupported floating numeric fields rather than rounding, verifies equality, and prints original/normalized SHA-256 and the unchanged exposure declaration. Original raw files and lock receipts remain custodian-side. Neither normalization nor structural validity establishes scientific truth, adjudication, immutability or independent review.

## Remaining execution prerequisites

Scientific-owner acceptance of the frozen RSF; independently qualified reference evidence, five eligible cases and key-blind primary locks; protected release manifest; frozen model and call settings; authorized measured ten-call operation; final source and technical checks. Until then, productive model execution stays HOLD.
