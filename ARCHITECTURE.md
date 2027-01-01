# Architecture — Phase 0

## Scope and component plan

- **Interface**: `violet/__main__.py` accepts explicit operator commands. No natural-language command execution.
- **Orchestration**: `engine.py` owns submission, priority dispatch, workflow sequencing, per-attempt deadlines and progress.
- **Inference**: `AIProvider` protocol in `contracts.py`, deterministic `MockAI`.
- **Delegation**: `CodingAgent` protocol and `SimulatedAgent`; progress via checkpoint callback.
- **Execution**: typed Tool/Registry validates exact input/output schemas and authorizes every invocation.
- **Permissions**: `policy.py` statically allowlists workflows and tools. Review requires explicit persisted approval.
- **Storage and evidence**: `storage.py`, SQLite tasks and ordered timestamped events. No general-purpose memory or integrations yet; later adapters must sit behind permission boundaries.

Operator -> submit -> policy -> durable queue -> exclusive worker -> authorized delegation -> authorized summary -> result and history. Model output cannot choose commands, permissions or tools.

## State and failure behavior

```text
submit -> denied | awaiting_approval | queued
awaiting_approval -> queued (operator approval) | cancelled
queued -> running | cancelled
running -> succeeded | failed | timed_out | cancelled | denied | interrupted
failed/timed_out -> queued (if retries remain)
```

Attempt outcome and optional result are recorded atomically with state transitions. A separate SQLite lock database enforces one running worker per canonical DB path, leaving queue operations available. A killed worker loses the OS database lock; the next worker marks running tasks interrupted (or cancelled if cancellation was requested). No automatic replay of interrupted work.

## Decision records

| Decision | Alternative | Rationale |
|---|---|---|
| Python CLI + stdlib | web service, frontend framework | minimal hardware-independent test surface |
| SQLite | PostgreSQL or Redis | persistence with no server |
| Single worker | distributed queue | simple ownership and deterministic recovery |
| Explicit protocols | vendor agent framework | change providers without coupling policy to inference |
| Cooperative deadlines | subprocess sandbox | enough for trusted simulation only; not a security boundary for real code |
| Fixed sequential workflow | DAG engine | minimal accepted example; expand only from measured use |
| Application audit events | external event store | local and inspectable; not tamper-evident |
| Explicit interrupted state | auto-retry | avoids replay of potentially consequential future actions |

## Numbered decision records

ADRs 0001 and 0005 are accepted as design rules. The others are proposed and await owner decisions. None approves an integration. Evidence is in the [upstream evaluation](docs/UPSTREAM_EVALUATION.md).

- [ADR 0001](docs/decisions/0001-third-party-adapter-boundary.md): (accepted) third-party code runs behind replaceable adapters.
- [ADR 0002](docs/decisions/0002-local-inference-service.md): (proposed) llama.cpp as the first local inference service.
- [ADR 0003](docs/decisions/0003-speech-to-text-service.md): (proposed) faster-whisper for push-to-talk transcription.
- [ADR 0004](docs/decisions/0004-constrained-coding-worker.md): (proposed) prove the sandbox before choosing a coding agent.
- [ADR 0005](docs/decisions/0005-adapter-call-contract.md): (accepted) adapter calls that can be stopped.

## Unresolved decisions

Hard process isolation and termination; scoped capabilities/identity and approval expiry; model inference adapters and benchmarks; knowledge storage/retention; GitHub read-only integration; workflow definitions, idempotency and checkpointing; cross-device sync; voice UI. Revisit them after the Phase 0 gate and hardware availability.

## Acceptance

See REQUIREMENTS.md for traceability and VALIDATION.md for actual test evidence.
