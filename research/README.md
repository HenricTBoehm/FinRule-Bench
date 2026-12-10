# Adapted FinRule-Bench pilot (v0.1.1)

Status: HOLD for model execution. Original benchmark files are unchanged.
Run from repository root with Python 3.10+ and no third-party packages:

    python -m unittest discover -s research/tests -v
    python -m research.run_pilot

The second command intentionally refuses execution until the manifest and audit
are released. After release it emits ten prompts without answer keys. Run
externally using the frozen model configuration, save raw replies as a JSON
array of objects with company, arm and reply, and score with:

    python -m research.run_pilot --responses replies.json

This is a technical feasibility pilot, not a replication or confirmatory
study. Three active candidates remain provisional; two replacement slots are open. Palantir is quarantined and Peloton held pending BS02 clarification.
See PILOT_PROTOCOL.md, quarantine.json and preflight_audit.json.
No model calls have been performed. Tests are supplied; execution status must
be recorded separately. No framework-level normative changes.

The synthetic GO-path test exercises preparation and paired scoring without editing the real manifest or calling models.
