# Violet development roadmap

## Phase 0 — hardware-independent foundation
Deliver offline CLI, deterministic inference, simulated delegation, permission engine, queue, logs, tests and CI. Gate: reproducible demo and green Linux/Windows matrix; review security limitations. Work entirely in GitHub/cloud.

## Phase 0.1 — reliability hardening (cloud-capable)
- Expand fault injection: DB lock contention, concurrent submit/cancel, corrupted records, abrupt restart between every state transition.
- Establish versioned DB migrations, bounded audit retention and export.
- Test adapter substitution, schema versioning, step limits and policy regression.
- Document owner-approved operations and propose scoped approval records.
- Evaluate CI action SHA pinning and branch protection; never grant CI write access by default.
Gate: tests with genuine failure evidence and explicit review; no hardware needed.

## Phase 1 — local inference and read-only assistant
Benchmark LM Studio/Ollama-compatible local provider against the mock interface; compare latency, VRAM, output validity and offline operation on the desktop/laptop. Add a read-only GitHub adapter with fixture-based tests and a local research adapter (consider Aegis-Research). Keep untrusted source text isolated from policy. Build a project digest and queue dashboard.
Gate: local latency/quality measurements; no mutation permissions.

## Phase 2 — personal knowledge and voice
Explore local speech recognition, wake word, TTS, push-to-talk fallback, encrypted personal data storage, source links, approval-based memory writes and deletion/export.
Gate: user can speak, receive a summary, inspect evidence and control retention.

## Phase 3 — constrained execution
Design isolated workers with scoped filesystem, allowlisted commands, no network by default, hard timeout/CPU/RAM limits and credential separation. Use ephemeral worktrees. Add dry-run, diff and independent test evidence prior to owner approval.
Gate: adversarial sandbox tests and explicit security review; no automatic push/merge.

## Phase 4 — engineering orchestration
Coordinate coding and reviewer agents, track project dependencies, read CI, summarize PRs, maintain per-project policies, daily progress reports, detect stalled agents, propose work with evidence. Evaluate existing agent frameworks only as replaceable adapters.
Gate: end-to-end verified multi-agent workflow with human decision controls.

## Phase 5 — lifelong platform
Optional cross-device sync, homelab workers, offline-first knowledge graph, private research, configurable routines, desktop/voice UI. Explore backup/restore, encrypted local secrets, and operational monitoring.
Gate: maintainable, recoverable system with user-controlled data.

## Idea backlog
- Research requests with source citations via Aegis-Research.
- Daily spoken engineering status report across personal repositories.
- Engineering Academy curriculum quality monitoring.
- Personal engineering decision journal; owner approves memory persistence.
- Read-only project and CI dashboard.
- Script recipes with registered argument schemas and dry runs.
- Safe coding-agent proposal/review/verification pipeline.
- Local hardware and model benchmark tool, power-conscious routing.
- Offline-first sync and conflict resolution.
- Agent quality scorecards (correctness, evidence, cost, latency; not just activity).

Prioritize one measurable workflow at a time, not features for their own sake. Keep long-term ideas out of Phase 0 implementation.
