# Debian handoff

The coordinator provisions **two isolated directories / OS accounts**, ideally
two restricted API projects. Copy the verified source and only the assigned
first-lane ZIP to each; never copy the frozen outcome lock, repository,
opposite lane, references, mapping, provider auth file, or second selection
into a lane. Restrict egress to the approved provider endpoint. Keep each
output directory on a reliable local filesystem, not a network share. Do not
reuse a manual assessment environment. Use the same signed-off snapshot and
settings in both lanes.

From the coordinator's handoff directory, verify `sha256sum -c SHA256SUMS`
and check the approval bundle status and hash via the handoff receipt.
Run the offline synthetic tests before any approval. The coordinator's
package intake receipt is not a reviewer input. The original ZIPs are not
included in this software handoff. No installation from PyPI, no API key for
offline checking, no provider inferencing or token-count calls at this step.

On each OS account with Python 3.11+, set `LANE` to **only** the assigned
two-digit lane, and set `ZIP_SHA` to its pinned hash from the coordinator.
In a fresh private directory (substitute the actual assigned copy of the
unchanged ZIP; browser-added filename suffixes do not change bytes):

```bash
umask 077
python3 -B --version
LANE=01
ZIP="CSFP-02-Diagnostic-first-lane-${LANE}.zip"
ZIP_SHA='PASTE_APPROVED_ASSIGNED_ARCHIVE_SHA256_HERE'
python3 -B diagnostic_client.py offline-check --lane "$LANE" --package "$ZIP" \
  --sha256 "$ZIP_SHA" --plan lane-plan.json
sha256sum diagnostic_client.py lane-plan.json "$ZIP"
```

Local plan contains opaque IDs and hashes; do not share outside custody.
Preserve the exact plan. No network request is made by `offline-check`.
Inspect package integrity, bound plan, permitted payload construction, and
byte envelope before release. If verification fails stop; don't rebuild a
diagnostic package or substitute a case.

**Metadata availability only:** on Debian and only for the intended provider
project, set `OPENAI_API_KEY` securely (never post it in chat). For an
interactive Bash shell: `read -rsp 'OpenAI API key: ' OPENAI_API_KEY; printf '\\n'; export OPENAI_API_KEY`.
Use `python3 -B diagnostic_client.py availability`. It performs only
`GET /v1/models/gpt-5.4-2026-03-05` and sends no study data. A successful
metadata lookup does not prove request-setting compatibility; on material
settings failure stop. No live setup or test diagnostic calls are covered by
preparation.

**STOP here until explicit scientific-owner API authorization.** The owner
must affirm the amendment, approved project/privacy/retention posture,
reviewer assignment, statistical-lane separation, first-attempt ceiling
and technical-gap policy. Receive the owner-authored lane-specific JSON and
its SHA-256 separately via the custody channel; the client validates
bindings, not the authenticity of the human decision. No approval file is
provided; do not create one to bypass HOLD. Required owner record fields:

```json
{
  "decision": "AUTHORIZE_DIAGNOSTIC_FIRST_PASS",
  "protocol": "CSFP-02-DIAG-API-v0.2",
  "stage": "first",
  "lane": "01",
  "scientific_owner": "<verified scientific owner>",
  "approved_at_utc": "<actual ISO-8601 UTC timestamp ending Z>",
  "package_sha256": "<approved ZIP SHA-256>",
  "plan_sha256": "<SHA-256 of exact lane-plan.json bytes>",
  "client_sha256": "<SHA-256 of exact diagnostic_client.py bytes>",
  "reviewer_model": "gpt-5.4-2026-03-05",
  "job_count": 100
}
```

After approval only, execute using the approved ZIP, plan and scope:

```bash
APPROVAL_SHA='PASTE_OWNER_APPROVAL_SHA256_HERE'
python3 -B diagnostic_client.py execute --lane "$LANE" --package "$ZIP" \
  --sha256 "$ZIP_SHA" --plan lane-plan.json \
  --approval owner-approval.json --approval-sha256 "$APPROVAL_SHA" \
  --output-dir "diagnostic-first-lane-${LANE}-run"
python3 -B diagnostic_client.py archive \
  --output-dir "diagnostic-first-lane-${LANE}-run" \
  --archive "CSFP-02-Diagnostic-first-lane-${LANE}-Return.zip"
sha256sum "CSFP-02-Diagnostic-first-lane-${LANE}-Return.zip"
unset OPENAI_API_KEY
```

On interruption back up the existing output directory without modifying it.
Resume only the same output directory, plan and approval; **do not create a
new output directory** for that authorization. Started or ambiguous
attempts are not reissued; actual response bytes and any derived object
remain separate. If the approval, plan, package or ledger fails
verification, a return is incomplete, the approved snapshot/configuration
cannot be used, or there is a provider stop, preserve and seal the partial
records. Document assessment gaps with no labels assigned. Do not force them
into the second-stage workflow; consult the scientific owner. Archive a
stable checkpoint with no running client. An archived lane may contain
technical gaps and schema-valid assessments are not scientific acceptance.
Send the ZIP only to the scientific coordinator via a private custody
channel. Maintain one run directory and one job count per lane, with no
manual retries or writes into the archive. Keep the second selection sealed.

## Release operations

This runbook supersedes the first draft. Do not execute v0.1 or repurpose its plans or approval format. Obtain the actual source revision and private hashes from the scientific coordinator separately. Verify your Git worktree is clean before any fast-forward. Use a separate source copy and working directory for each lane; only the assigned ZIP and exact lane-specific authorization may be present.

For live use (not authorized here), dedicate one Debian account with persistent local storage, one output directory and one provider project/key to each lane. The authorization registry is anchored under the account home from the passwd database, not the current directory or `HOME` override. Do not delete, restore, move, or reset the state directory and run directory while a run may still be opened. Back them up together as evidence, not as a way to restart a spent authorization. Do not run the same lane from another host or account. The registry does not provide global cross-host exclusion and cannot protect against deliberate privileged rollback. Record the single authorized account/host and release lane externally. If state is missing, corrupt, or mismatched, hold and preserve it; never make a replacement run directory or reset state to force a continuation.

A systemic API error, including configuration/authentication/model/rate/budget rejection, or a wrong returned snapshot, quarantines that authorization persistently. Reinvocation is not a reset. Stop and hand the available partial ZIP and ledger to the coordinator. Resume only after an ordinary interruption with intact state and no systemic latch, in the identical directory, for never-started jobs only. No human or API request is a workaround for uncertain or spent attempts.
