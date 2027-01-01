# ADR 0001 — Third-party code runs behind replaceable adapters

Accepted by the owner, 2027-01-01 | Owner: IDM411 | P0-01, P0-02, P0-05, P0-06, SECURITY.md

## Problem and constraints

Later phases need model inference, speech and coding agents. The [upstream evaluation](../UPSTREAM_EVALUATION.md) found that candidates bring 7 to 189 packages each, and several have their own schedulers, approvals, telemetry or state. Violet must keep its engine, permission system, audit history and persistent queue. SECURITY.md requires process isolation and hard timeouts before real delegation.

## Options

| Option | Security | Portability and maintenance | Reversibility |
|---|---|---|---|
| Import libraries into Violet | Upstream code gets the operator's permissions and cannot be killed | Conflicting dependencies and Python versions | Hard to remove |
| Fork upstream projects | Owner must port every security fix | Highest cost | Hard |
| Separate process behind a Violet protocol | Killable and can be confined | One more process to run | Delete the adapter |

## Decision and consequences

Use the third option, with these rules:

1. `violet` stays standard-library only. Each integration has its own pinned environment and process.
2. Violet owns the protocol, and every adapter has a fake built from recorded data.
3. The registry and policy authorize each call. Upstream approvals, annotations and success claims are data.
4. Violet sends the smallest request needed and no credentials by default.
5. Adapters are off by default, connect only to a configured loopback address or stdio, and have telemetry, updates and downloads disabled.
6. Every call has a hard deadline, an output limit and a kill path.

Accepting this record sets a design rule. It does not approve any integration, dependency or permission.

New failure modes: a service may be missing, start slowly, return a different version or survive a crash. A separate process alone is not a sandbox, because it still runs as the same user. Code execution also needs ADR 0004.

## Verification and reversal

- The Phase 0 suite and demo pass with all adapters removed.
- A test fails if the `violet` package imports anything outside the standard library. It catches accidents and is not a security control, because it does not see dynamic imports.
- Tests cover a stalled, crashed, oversized and wrong-version adapter.
- Reconsider if the boundary adds delay that a measured requirement cannot accept.
