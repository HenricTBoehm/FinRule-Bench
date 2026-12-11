# CSFP-01 quantitative results

This is an exploratory five-pair feasibility-pilot result, not a claim of
general comparative effectiveness.

## Run

- Commit: `f158a8e7e5a6e641787163cede37b4951b752d22`
- Model: `gpt-5.4-nano-2026-03-17`
- Calls attempted/completed: 10/10
- Order: `AB / BA / AB / BA / AB`
- HTTP status: 200 for all ten calls
- Retries: 0
- Missing responses: 0

## Frozen-scorer results

| Arm | Planned | Answered | Coverage | Answered exact | Overall exact | Abstain | Invalid |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 5 | 3 | 0.60 | 0.6667 | 0.40 | 1 | 1 |
| B | 5 | 5 | 1.00 | 0.80 | 0.80 | 0 | 0 |

Paired outcomes:

- both correct: 2
- only A correct: 0
- only B correct: 2
- neither correct: 1

Resource totals:

| Arm | Input tokens | Output tokens | Cached tokens | Latency ms |
|---|---:|---:|---:|---:|
| A | 13,904 | 1,720 | 7,168 | 16,127 |
| B | 14,029 | 3,844 | 8,960 | 26,290 |

The result was independently regenerated with the frozen scorer from
`transport/replies.json`; the regenerated JSON is byte-identical to
`transport/csfp01-results.json`.
