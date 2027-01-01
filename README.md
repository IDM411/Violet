# Violet

A lifelong, local-first personal AI assistant and engineering orchestration platform.

**Version 0.1.0 — Phase 0: hardware-independent foundation.** No GPU, microphone, LLM, API key, internet connection, or third-party runtime dependency required. This is a simulation, not a real coding agent.

## Quick start (Windows and Linux)

Install Python 3.11 or newer, then:

```sh
git clone https://github.com/IDM411/Violet.git
cd Violet
python -m violet demo
python -m unittest discover -s tests -v
```

Use `python3` on Linux or `py -3` on Windows if your system uses those commands. Run from the repository root. No pip install is needed. Optional virtual environment: `python -m venv .venv`.

## Operator workflow

```sh
python -m violet submit "Review a sample project and propose tests"
python -m violet run
python -m violet status TASK_ID
python -m violet history TASK_ID
```

Replace TASK_ID with the returned ID. Each CLI call opens the same SQLite database, so queue state survives restarts. Use `--db path.db` before the subcommand to select a separate database. Higher priority values run first; retries are additional attempts (0–3).

Other examples:

```sh
python -m violet submit "Simulated protected review" --workflow review
python -m violet approve TASK_ID
python -m violet run
python -m violet submit "Failure test" --scenario failure --retries 2
python -m violet submit "Timeout test" --scenario slow --timeout 0.05
python -m violet cancel TASK_ID
```

The review workflow demonstrates an explicit local operator approval gate. Cancellation can be requested from a separate terminal during a run. The worker processes at most 100 attempts per invocation; interrupted tasks are marked interrupted at the next worker start, not automatically replayed.

## Documents

- [Architecture](ARCHITECTURE.md): components, contracts, state transitions, decisions.
- [Security](SECURITY.md): threat model and limits.
- [Requirements](REQUIREMENTS.md): traceable acceptance criteria.
- [Roadmap](ROADMAP.md): phases, ideas, and gates.
- [Agent instructions](AGENTS.md): rules for contributors and coding agents.
- [Validation](VALIDATION.md): local evidence and CI scope.

The database is local and ignored by Git. Use only synthetic task descriptions; never store secrets or proprietary employer data. Do not use this prototype to run untrusted code or grant access to personal systems.

## Continuing development

Start with [current state](docs/STATUS.md), [stage gates](docs/STAGES.md) and the [contribution guide](CONTRIBUTING.md). Claude can start at [CLAUDE.md](CLAUDE.md). See the [threat model](docs/THREATS.md) before expanding permissions.

## License

Copyright 2026-2027 IDM411. Licensed under the [GNU General Public License, version 3 or later](LICENSE) (GPL-3.0-or-later). Anyone who distributes Violet or a modified version must offer its source under the same license. Third-party tools and models keep their own licenses.

## Database recovery

Stop workers and back up the closed database before upgrading. Version 1 automatically marks matching unversioned Phase 0 databases without rewriting task or event rows. Other layouts and unknown versions are rejected. Preserve incompatible files and select a fresh path with --db. To roll back, stop all clients and restore the closed backup alongside the original code.

When finalization encounters SQLite busy or locked errors, Violet tries the transaction up to three times with a 10-second SQLite busy timeout per connection. This wait can exceed the cooperative task deadline. If writing remains impossible, release the competing writer and run the worker again. Recovery marks abandoned work interrupted or cancelled and then processes other queued work. Inspect history before manually resubmitting. Earlier checkpoint writes can also fail during prolonged contention.
