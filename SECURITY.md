# Security policy and threat model

Phase 0 is a local trusted-operator simulation; it is not a secure sandbox or multi-user service.

## Enforced

- Default deny: unknown workflows and tools denied independently of model output. Only the built-in delegate and summarize tools are allowed for explicitly registered workflows.
- The review simulation requires an explicit persisted CLI approval before execution. The task request is immutable through supported interfaces.
- Tool schemas reject missing/extra properties, invalid types or excessive string lengths.
- No shell, subprocess, filesystem editing tool, GitHub write integration, credential access, or external network tool exists in the runtime. The user-selected SQLite path is the only intended application write target (plus its lock/journal files).
- No model or untrusted process receives credentials. Synthetic input is not interpreted as code.
- Per-attempt timeout up to 30 seconds, maximum 3 retries, 512 checkpoints and 100 attempts per worker run; cancellation checked cooperatively at checkpoints and before finishing.
- Structured audit events for approval, progress, lifecycle and outcome; arbitrary exception messages are not logged.
- CI token read-only, checkout credentials not persisted. No deployment workflow.

## Limits and trust assumptions

Python adapters are trusted code running with the operator's permissions: a malicious or stalled replacement can bypass deadlines or access the host. Do not register untrusted plugins. Hard timeouts, memory/CPU quotas, controlled filesystem/network access, process isolation and credential brokering are mandatory before real delegation. SQLite is not encrypted and audit logs are not tamper-evident. Local OS access is the operator identity; anyone with DB access can modify state and anyone with CLI access can approve. There is no ingress authentication. Store synthetic data only, keep DB local, restrict OS access, and do not expose the CLI remotely. No automatic recovery of interrupted work; inspect before resubmitting. A malicious input cannot grant permission through current interfaces, but do not mistake the mock for validated prompt-injection defenses of a real model.

Report security issues privately to the owner; do not post secrets or exploit details in public issues.
