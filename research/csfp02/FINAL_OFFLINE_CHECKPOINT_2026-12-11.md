# CSFP-02 — Final offline checkpoint verification

**Recorded:** 2026-12-11  
**Disposition:** OFFLINE PREPARATION PASS / EXPERIMENTAL EXECUTION HOLD  
**Verified public preparation commit:** `c350b1111d8ff8fa654ca757733ee6760583bbcc` (`research/csfp-02`)

This is a non-normative verification record. It does not amend frozen stimuli, references, prompts, model configuration, analysis, or the scientific-owner approval process.

## Evidence and checks

The scientific coordinator supplied the final approval bundle, a Debian transport ZIP, and a **separate restricted custodian ZIP**. The offline inspection reported:

| Check | Result |
| --- | --- |
| Final approval bundle SHA-256 | MATCH: `0d094c0531ba7dcb180f3819c369f5de6626cda94ad09f48c69737abf9df7633` |
| Debian transport ZIP SHA-256 | MATCH: `3a9a055097e10312e5931ecbadabf438c7638da0117a07189400718a44b6eb41` |
| Both ZIP archives structural integrity | PASS |
| Debian transport `python3 -B run_csfp02.py --offline-check` | PASS |
| Exact planned prompts | 200/200 |
| Paired execution order | 100 pairs: 50 AB, 50 BA |
| Transport manifest SHA-256 | `2a643637d77206ed8e4c4ad0106d02759c855711d248a0e03076b2262e253f57` |
| Experimental model requests | 0 |
| API preflight | NOT RUN |
| Experimental execution authorization | HOLD |

The reported offline-check terminal output was:

```text
PASS: 200 exact prompts, 100 pairs (50 AB/50 BA).
Transport manifest SHA-256:
2a643637d77206ed8e4c4ad0106d02759c855711d248a0e03076b2262e253f57
Execution HOLD.
```

**Verification scope:** ZIP integrity and offline transport verification were performed; the coordinator's previously reported **58 regression tests and two offline smoke tests were not rerun** in this checkpoint review. Custodian contents were not read or reconciled with the transport, and no private reference decisions, reference keys, raw reviewer assessments, or credentials are included in this Git commit.

## Governance and boundaries

- The final bundle explicitly states `execution_authorized: false`, `experimental_execution: HOLD`, and `experimental_requests_made: 0`.
- Its execution configuration specifies the OpenAI Responses API, model `gpt-5.4-nano-2026-03-17`, temperature `0`, reasoning effort `none`, output ceiling `1536`, timeout `60` seconds, retries `0`, `store: false`, and no tools.
- The accepted reference memberships are custodian-only. The Debian transport must not receive reference answers.
- Diagnostic sampling remains outcome-locked; no actual diagnostic case IDs were selected.
- FinRule-Bench empirical screening remains suspended; RSF-01-r3 remains frozen.

## Next authorization gate

Obtain **separate, explicit scientific-owner acceptance of the exact final commit and approval-bundle digest, and explicit experimental execution authorization**. Only after that gate may the authorized Debian operator perform the prescribed API preflight and, if the exact approved model and settings are available, execute the 200 requests. This record **is not** that authorization.

**No repository source code, frozen study artifacts, reference manifests, or execution flags are modified by this checkpoint note.**
