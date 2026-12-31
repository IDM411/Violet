# Phase 0 review decisions

[Claude's review](https://github.com/IDM411/Violet/pull/1#issuecomment-8245882787) evaluated f3fe13d. These dispositions are proposed for independent verification.

| Finding | Decision |
|---|---|
| H1 | Only completed advances. Failed and unknown outcomes retain evidence and consume the configured retry budget. |
| M1 | Persist completed delegation before summary, including when the first write after the agent returns fails. Retry summary from saved evidence across worker runs. Interrupted tasks still require manual inspection. |
| M2 | Cap mock summary at 4096 characters and keep the original evidence. |
| M3 | Reserve denied for PolicyDenied. Ordinary OS permission errors follow failure handling. |
| M4 | Existing v1 databases open without a write transaction. Finalization retries only the storage transaction. Persistent contention requires operator recovery. See README. |
| M5 | Approval covers the simulation and retries. Require scoped, expiring authorization before real operations. |
| M6 | Version 1 adopts matching legacy databases transactionally. Reject unsupported layouts and versions. |
| M7 | Keep the two fixed steps for simulation. Separate simulation controls and introduce immutable execution context before live adapters. |
| M8 | Cooperative checkpoints only. A valid agent result that arrives after the deadline is saved, and a remaining retry resumes at the summary instead of running the agent again. Revisit this and require isolated termination before untrusted execution. |

CLI reports unknown IDs without tracebacks (L3). Track retention and CI pinning in 0.1. Revisit fairness before multiple projects. Logs remain mutable by the local operator. License choice remains with the owner.
