# CSFP-02 diagnostic API preparation

A proposed first-pass diagnostic transport, separate from the experiment and
the scorer. Python 3.11+ standard library on Debian/Linux. Review the
[proposed amendment](DIAGNOSTIC_EXECUTION_AMENDMENT.md), [configuration and
budget](REVIEWER_AND_BUDGET.md), and [Debian runbook](DEBIAN.md). For offline
tests: `python3 -B -m unittest -v test_diagnostic_client.py` from this folder.

Only source, synthetic tests and documentation belong in this repository
directory. Do not copy diagnostic ZIPs, case-level plans or manifests,
approvals, raw returns, receipts, sample selections, credentials or other
custodian materials into it. No experimental or diagnostic inference is
authorized by a checkout, package hash, test pass or metadata check.

The publication path is `research/csfp02_diagnostic_api`, outside the frozen
`research/csfp02` input inventory. Do not copy it back into that inventory:
the original preparation verifier hashes that complete directory tree. The
earlier development commit is historical and not an execution source.
