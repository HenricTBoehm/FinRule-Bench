# CSFP-02 resource estimate (2026-12-11)

- 200 serial Responses requests: 100 case pairs, 50 AB and 50 BA. No retry.
- Actual prepared request prompt text totals **2,972,266 UTF-8 bytes**; largest prompt 16,069 bytes.
  With 3–5 bytes per token as a heuristic (not provider counts or a hard bound), estimated input is
  **594,453–990,755 tokens**, midpoint 743,066, excluding any provider overhead.
- Output cap: **307,200 tokens** (1,536 × 200). The serial per-call timeout ceiling sums to
  **3 h 20 min**, excluding metadata/preflight, local processing and any manual pauses.
- [OpenAI Standard pricing](https://developers.openai.com/api/docs/pricing) lists the
  [exact Nano snapshot](https://developers.openai.com/api/docs/models/gpt-5.4-nano) at $0.20/M
  uncached input and $1.25/M output. Midpoint input estimate **$0.149**;
  full-ceiling output **$0.384**; illustrative total **$0.53**
  before taxes, any provider overhead or project/account funding requirements.
  No caching discount assumed. Actual usage and latency must come from the execution logs.
- The snapshot is [deprecated with shutdown announced for 2027-04-01](https://developers.openai.com/api/docs/deprecations).
  No live availability or API-account test was run. After genuine reference release and owner acceptance,
  use authenticated metadata-only preflight and confirm project Responses permission. Stop if unavailable;
  do not substitute a model/configuration.
- Separate reviewer workload: **200 case assessments × 5 rules = 1,000 judgments**,
  plus conflict adjudication, followed after execution by 200 first-pass diagnostic records
  and at least 40 second-pass slots. For budgeting only, at 5–10 minutes per case per
  independent validator the reference passes alone take roughly 17–33 person-hours total;
  no qualified reviewer or cost has been assumed or booked.
