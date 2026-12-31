# Phase 0 review decisions

[Claude's review](https://github.com/IDM411/Violet/pull/1#issuecomment-8245882787) evaluated f3fe13d. These dispositions are proposed for independent verification.

| Finding | Decision |
|---|---|
| H1 | Only completed advances. Failed and unknown outcomes retain evidence and consume the configured retry budget. |
| M1 | Persist completed delegation before summary. Retry summary from saved evidence across worker runs. Interrupted tasks still require manual inspection. |
| M2 | Cap mock summary at 4096 characters and keep the original evidence. |
| M3 | Reserve denied for PolicyDenied. Ordinary OS permission errors follow failure handling. |
| M4 | Deferred reads allow a reserved writer. Extended write contention can still abort a worker. Treat as unfinished for 0.1 and inspect interrupted work before resubmission. |
| M5 | Approval covers the simulation and retries. Require scoped, expiring authorization before real operations. |
| M6 | Keep disposable databases for Phase 0. Version checks and upgrades precede durable personal data. |
| M7 | Keep the two fixed steps for simulation. Separate simulation controls and introduce immutable execution context before live adapters. |
| M8 | Cooperative checkpoints only. Require isolated termination before untrusted execution. |

Track retention, CLI errors and CI pinning in 0.1. Revisit fairness before multiple projects. Logs remain mutable by the local operator. License choice remains with the owner.
