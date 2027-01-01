# ADR 0005 — Adapter calls that can be stopped

Accepted by the owner for Phase 0.1, 2027-01-01 | Owner: IDM411 | P0-04, P0-10 | Follows ADR 0001

## Problem and constraints

Violet checks deadlines and cancellation only between steps. In a reproduction on `07aa378`, a provider that slept for 2 seconds ran to the end under a 0.1-second timeout. The task was then correctly marked `timed_out`, but nothing stopped the call. The same applies to cancellation: `summarize` receives no checkpoint. SECURITY.md accepts this for the simulation only.

A child process adds a second problem. If Violet itself is killed, an ordinary child keeps running. Two separate reproductions confirmed this on Linux. In one of them, a new worker recovered the queue and finished the next task while the old child was still active.

## Options

| Option | For | Against |
|---|---|---|
| Pass a checkpoint to `summarize` | Smallest change, matches `execute` | Still depends on the adapter to cooperate |
| Run the call in a thread and abandon it | Simple | Python cannot stop the thread, so work continues unseen |
| Run each real adapter in a child process that Violet can kill | Enforces the deadline, matches ADR 0001 | Starting a process costs time. Windows and Linux end processes differently |

## Decision and consequences

Use the third option for real adapters. Accepting this record sets the design. It does not approve building or connecting an adapter. Simulated adapters stay in-process, so the Phase 0 tests remain fast.

1. The child reads one JSON request from standard input and writes one JSON reply. Violet checks the reply with the existing schema rules.
2. While waiting, Violet checks for cancellation and the deadline. On either one it kills the child and everything it started.
3. Reply size is limited while reading, not after.
4. The child starts with a minimal environment and no inherited credentials.
5. Progress from a child is data. It can be recorded but cannot extend the deadline.
6. A child and everything it started must not outlive Violet, even if Violet crashes or is killed. The operating system should enforce this where it can, such as a Windows job object that ends its processes on close. A child noticing that its standard input closed is only a backup, because a stalled child may never notice. The Linux mechanism must also cover processes the child started, and is to be chosen by test.
7. After a crash, a new worker starts no task until children from the previous worker are confirmed gone. If it cannot confirm that, it stops and tells the operator.

Killing the child stops Violet's side only. A separate service such as `llama-server` may keep generating until it notices the closed connection, so the llama.cpp pilot must measure that.

Larger outputs, per-adapter time limits and scoped approvals remain separate decisions. Each needs its own evidence.

## Verification and reversal

Write these tests first, using small scripted children:

1. A child that sleeps is gone within one second of its deadline.
2. Cancelling a running call kills the child and marks the task cancelled.
3. A child that starts its own child leaves neither running, on Windows and Linux.
4. Endless, malformed or empty output fails the task and leaves the queue usable.
5. A test secret in Violet's environment is not visible to the child.
6. Violet is killed during a call, including while the child is stalled and has a child of its own. All of them are gone within five seconds on Windows and Linux, and no new task starts before then.

No database change is needed. Reverse by removing the child-process adapter.
