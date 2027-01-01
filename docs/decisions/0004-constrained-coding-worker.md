# ADR 0004 — Prove the sandbox before choosing a coding agent

Proposed for Phase 3, 2027-01-01 | Owner: IDM411 (decision pending) | P0-05, Phase 3 gate | Depends on ADR 0001

## Problem and constraints

Real coding work needs filesystem limits, no network by default, a clean environment, hard termination, and CPU and memory limits. Any coding agent runs commands chosen by a model, so its own confirmation prompts are not a security boundary.

## Options

Isolation:

| Option | For | Against |
|---|---|---|
| Plain Docker or Podman | Few moving parts, `--network none`, standard limits | Violet must write lifecycle and cleanup code. Shares the host kernel |
| Docker with gVisor | Stronger isolation | Linux setup, some software may not run |
| OpenSandbox | Lifecycle API, limits, optional gVisor or Kata | 63-package server with Docker access, marked alpha. Its network policy does not work with gVisor, and it appears unable to run commands with networking off |

Agent:

| Option | For | Against |
|---|---|---|
| OpenHands SDK | Service interface, active | At least 133 packages, changes often, large authority |
| Open Interpreter | Active, works with low-cost models | New Codex fork that overlaps with Violet's permissions and sessions |
| Continue with `SimulatedAgent` | No new risk | No real work done |

## Decision and consequences

Propose two separate steps, each needing its own owner approval:

1. Compare plain Docker with OpenSandbox using a harmless scripted worker and the same escape tests. Start with plain Docker. Choose OpenSandbox only if it can run commands with no network and removes measurable work.
2. Only after that gate passes, pilot OpenHands inside the chosen sandbox on a disposable repository, behind `CodingAgent`.

The agent returns a diff and evidence. Violet checks them independently, and a human decides on publishing. The sandbox receives no credentials, no host paths except one temporary worktree, and no Docker access. A local model connection needs a specific, reviewed exception to the no-network rule.

Consequences: Docker access on the host is powerful, so the process that holds it must be small and separate from the agent. Windows would depend on WSL2 or Docker Desktop and needs its own test.

## Verification and reversal

1. Attempts to read host files, follow symlinks out, reach the network or metadata addresses, and exhaust processes, memory or disk all fail.
2. Killing the worker at any point leaves no container, and the task is marked interrupted.
3. Changed, expired, revoked and repeated approvals are refused.
4. A false claim of success is caught by independent tests.
5. The network is fully off with gVisor, if gVisor is used.

Reverse by removing the worker and returning to `SimulatedAgent`. Reconsider if any escape test fails or if a small local model cannot complete the agreed tasks.
