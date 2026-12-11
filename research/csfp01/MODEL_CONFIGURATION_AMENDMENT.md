# CSFP-01 prospective model configuration amendment

Status: **HOLD pending explicit scientific-owner acceptance of this amended
commit**.

The original approved snapshot `gpt-5.4-mini-2026-03-17` was inaccessible
through the experimental API account: its model-metadata request returned HTTP
404. No experimental inference request was issued. The exact snapshot
`gpt-5.4-nano-2026-03-17` was confirmed through the same model-metadata
endpoint with HTTP 200 and is proposed as the replacement.

This amendment changes only `model.model_id`. The provider, snapshot date,
output-token ceiling, temperature, reasoning effort, tools, timeout, retry
count, storage setting, stimuli, references, prompt texts, AB/BA order,
execution cardinality, and scoring logic remain unchanged. The frozen parent
commit `dcf99069a9d37c4d6dd25257f14386dfaf8f3a33` and its scientific content
are unchanged. FinRule-Bench empirical screening remains suspended and the
RSF-01-r3 freeze remains untouched.

The updated `approval_bundle.json` binds the amended configuration and retains
the existing bindings for all other approval-bound files and the ten exact
draft prompts. Execution requires explicit scientific-owner acceptance that
identifies this amended commit.
