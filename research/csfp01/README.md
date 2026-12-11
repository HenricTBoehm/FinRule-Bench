# CSFP-01 · Controlled Synthetic Feasibility Pilot

**Preparation complete; model execution HOLD pending explicit owner approval.**
This is separate from the suspended FinRule-Bench empirical screening. It compares
two prompts on five deliberately constructed statements; it is neither a benchmark
replication nor evidence of PADC/DEA efficacy. All references are fixture-specific
judgments under RSF-01-r3, not accounting certification.

## Inputs and approval

- `stimuli/`: five model-facing statements, with embedded independent row-ID disclosures.
- `reference/`: custodian/scorer only. Do not mount, attach, paste, or let the model fetch it.
- `config.proposed.json`: fixed snapshot, equal 1,536-output-token ceiling,
  temperature 0, reasoning effort none, 60s timeout, zero retries, no tools,
  no web, no prior messages, no shared model state, no unplanned replacements.
  Provider availability in the owner's API account was not tested.
- `prompt_definitions.json`: existing A/B text from `research.run01.prompt`,
  with the shared output contract. Both arms use the same unaltered RSF-01-r3
  operative sections 1–8 (excluding repository/status material and adaptation
  history) and byte-identical statement. Never pass the case ID, arm, sequence,
  hashes or configuration as part of the model input; send only `job.prompt`.
- `approval_bundle.json`: SHA-256 bindings for stimuli, references, proposed
  configuration, and the ten exact draft prompts. Owner approval must identify
  this commit and approve all stimuli, references, prompts and configuration.
  Any relevant change requires a new approval. Do not change Run 01's empirical
  HOLD flags. The planning/scoring adapter contains no live API path.

## Offline commands (from the repository root)

    python -m research.csfp01.prepare --validate
    python -m research.csfp01.prepare --dry-run
    python -m unittest discover -s research/tests -v
    python -m unittest research.csfp01.test_prepare -v
    python -m research.csfp01.prepare --draft-plan --out /tmp/csfp01-draft.json

The draft is only for inspection before approval. After explicit approval, use a
separate stateless model client with the approved settings. Run serially in
`AB / BA / AB / BA / AB` order, exactly one request per case and arm. Do not provide
references, repository links, or previous replies. The repository is public;
this separation avoids deliberate key disclosure, not all prior exposure.

Save a JSON array with `case_id`, `arm`, `sequence`, `prompt_sha256`, raw `reply`
(or null), `request_status`, `failure_retry_events`, and `usage` (provider input,
output, reasoning and cached token counts, elapsed wall-clock latency in ms,
null plus reason if unavailable). Record actual provider model/version and
request identifiers alongside the record; measure latency to terminal success
or failure. Do not retry to replace a failed call.

    python -m research.csfp01.prepare --score replies.json --out csfp01-results.json

Use the existing final-line parser and paired exact-match scoring. Report all
five pairs (both, only A, only B, neither correct), and separately abstentions,
invalid outputs, missing responses and resource use. This design makes no
confirmatory inference from five pairs.
