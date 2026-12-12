# CSFP-02 final offline preparation

The 100 stimuli, 200 stateless A/B jobs, final reference manifest, approval
bundle, transport client, analysis code, and offline tests are prepared.
Reference release is accepted and bound to the preopening membership lock.

Execution remains **HOLD**: a separate final execution authorization and
technical preflight with Responses write access are required. No API
credentials, raw provider results, or inference outputs are present here.

The model-facing client does not import or read `reference/`; restricted
custodian files and the generator key remain outside model-facing resources.

Offline checks:

```bash
python3 -B -m research.csfp02.prepare --draft-jobs /tmp/csfp02-jobs.json
python3 -B -m unittest discover -s research/tests -v
python3 -B -m unittest discover -s research/csfp02 -p 'test_*.py' -v
```

CSFP-01 remains closed and unchanged. FinRule-Bench screening remains
suspended and RSF-01-r3 remains frozen.
