# CSFP-01 protocol, acceptance, and timing record

## Owner acceptance

The scientific-owner acceptance supplied for the Nano amendment is dated
**2026-12-11** and identifies commit
`f158a8e7e5a6e641787163cede37b4951b752d22`. No more precise acceptance
timestamp was supplied, so none is asserted here. The run transport record
shows execution began at `2026-12-11T16:51:33.611663+00:00`; this is recorded
as an observed run time, not as an acceptance time.

## Protocol deviations

The original model snapshot was inaccessible to the experimental API account
(HTTP 404). The owner-approved prospective amendment substituted the exact
Nano snapshot before execution. This is the documented configuration
amendment, not a retrospective change.

No other protocol deviation was recorded: all ten planned calls were sent
serially in `ABBAABBAAB` order, all returned HTTP 200, no calls were retried,
and no response was missing. The A-arm invalid output and abstention were
handled by the pre-existing frozen scorer and are results, not protocol
deviations.

FinRule-Bench empirical screening remains suspended. RSF-01-r3 and all frozen
stimuli, references, prompts, and scoring logic remain unchanged.
