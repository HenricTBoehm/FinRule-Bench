# Controlled recovery

The `recover` command is a prospective, owner-authorized continuation for one
preserved first-assessment run. It is not a retry mechanism and it never sends
the first already-started item again.

Before any request, recovery verifies the executing source hash, the original
run/package/plan/approval bindings, the original first ledger event and the
durable authorization-consumption records. A separate recovery authorization
is consumed in a per-account registry before continuation begins.

Recovery appends a terminal `INTERRUPTED_NO_RETRY` event for the consumed first
item, then processes only never-started jobs under the original request hashes.
The original artifacts remain an unchanged prefix. A changed package, plan,
ledger, registry, approval, source binding, systemic stop or job count closes
the gate. Recovery preserves the existing budget cap and applies the same
persistent-stop, no-retry and no-replacement rules as normal execution.

Offline tests use only fabricated packages and mocked transport. They do not
authorize, contact or validate a provider. Diagnostic execution, scientific
acceptance and manuscript submission remain HOLD.
