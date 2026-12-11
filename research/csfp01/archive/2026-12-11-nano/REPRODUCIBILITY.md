# CSFP-01 archival reproducibility

From the repository root, using the archived response records:

```bash
python3 -m research.csfp01.prepare \
  --score research/csfp01/archive/2026-12-11-nano/transport/replies.json \
  --out /tmp/csfp01-reproduced-results.json

cmp /tmp/csfp01-reproduced-results.json \
  research/csfp01/archive/2026-12-11-nano/transport/csfp01-results.json
```

The comparison must be byte-identical. This procedure is offline and makes no
model or network calls. The archive contains the original approved
configuration, the Nano amendment, exact requests, raw provider response
bodies, per-call metadata, attempts ledger, resource measurements, summary,
and scorer output.
