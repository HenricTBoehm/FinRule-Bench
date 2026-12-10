# Reference assessment validation

Use the existing blank JSON template; populate every field required by
the validator. For table_evidence use a list of nonempty text entries
with row references or explicit missing-evidence descriptions. For each
C1-C5 use an object with status (SUPPORTED, CONTRADICTED, UNKNOWN, or
NOT_RELEVANT) and nonempty reason; NOT_RELEVANT is a checklist annotation,
not a new scientific finding state. For determinate BS01 provide textual
selected_aggregates (including scope and units) and calculation. Explicitly
record uncertainty, even when none is reported.

Run from repository root:
    python -m research.validate_reference path/to/completed.json
    python -m unittest discover -s research/tests -v

The blank template is intentionally invalid until completed. Validation
checks structural contracts, not actual evidence adequacy, reviewer
independence, rule/table hash correspondence, or release eligibility.
Verify source hashes against actual source bytes separately. The CLI
prints the actual record-byte SHA-256 for the custodian's lock receipt.
It does not enforce write-once storage or verify timestamps/disclosure
chronology. Use the procedure in BLIND_REFERENCE_AUDIT_v0.1.2.md.
The validator is separate from the historical runner; integration into
the production gate remains required before GO.
