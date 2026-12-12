# Offline verification

Debian 13, Python 3.12.16; command: `python3 -B -m unittest -v test_diagnostic_client.py`.
Run the test suite from the checked-out, approved source and retain its output. Do not query the provider for offline verification.

Synthetic tests cover exact case-payload allowlisting and absence of extraneous
fields, hash and CRC failure, archive inventory and path rejection, preserved
identity and parser outputs, diagnostic schema/quote validation and explicit
unknown/disputed handling, invalid output without repair, approval mismatch and
offline CLI no-network behavior, wrong returned snapshot, system errors,
interruption, no replay of started work, raw/ledger tampering, lane reuse
rejection, direct transport construction/response handling with a mocked
HTTPSConnection, and byte-reproducible return ZIPs. See the delivered test log.

The two original first-stage ZIPs were separately checked as deployment inputs,
not used as inference fixtures. Their SHA-256 and CRC checks passed; each had
100 diagnostic items and three governing members. Rules, instructions and blank
template bytes matched across lanes. The exact offline runner preflight built
200 bounded payload hashes without sending or grading any response. Per-lane
checks and private bindings are in the custodian approval bundle only.
The sealed second selection was not opened or used. The existing outcome lock,
CONF-01 and PROV-01 records were not modified.

Technical checks do not prove provider-side API access or setting behavior,
reviewer competence/independence, substantive label validity, or scientific
acceptance. `execute` returns 3 for technical gaps after summarizing the
partial run; exit 0 only indicates a complete schema-valid intake. Both
statuses leave scientific acceptance on HOLD.
