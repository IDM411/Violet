# ADR 0002 — llama.cpp as the first local inference service

Proposed for Phase 1, 2027-01-01 | Owner: IDM411 (decision pending) | P0-01, Phase 1 gate | Depends on ADR 0001

## Problem and constraints

Phase 1 needs a local model that works offline on Windows and Linux with an 8 GB GPU. STAGES.md requires fixture tests first and agreed targets before a backend is chosen, so this ADR selects a candidate to measure and not a final backend. ROADMAP.md names LM Studio and Ollama as examples.

## Options

| Option | For | Against |
|---|---|---|
| llama.cpp `llama-server` | MIT, no Python packages, direct control of memory and versions | Frequent builds, recent server vulnerabilities, manual model management |
| Ollama | Simpler model management | Another service layer with its own updates and downloads |
| LM Studio | Easy desktop setup | Not fully open source, harder to automate |
| LiteLLM in front of any of these | Many providers | 61 packages and a 2026 supply chain compromise, for one endpoint |

Ollama and LM Studio were not evaluated in depth here. Measure them with the same test if llama.cpp misses its targets.

## Decision and consequences

Propose `llama-server` behind `AIProvider`, called with the standard library using the OpenAI-compatible chat endpoint. The operator starts the service. Violet does not download, start or update it.

Proposed settings: `--host 127.0.0.1`, `--api-key-file`, `--offline`, `--no-ui`, `--no-slots`, `--parallel 1`, a fixed `--ctx-size` and a local model file. Do not use `--tools`, `--agent`, `--sleep-idle-seconds`, the MCP proxy or RPC.

Consequences: the provider contract needs calls that can be stopped first (ADR 0005). Output that matches a JSON schema can still be false. Model files are untrusted input to a native parser, so use a known source and record the hash and license.

## Verification and reversal

1. Against recorded replies: valid, malformed, truncated, oversized, slow, wrong model and refused connection.
2. Before the pilot, choose build b11393, v0.6.0 or newer, which fixes CVE-2026-107183. Check again for newer advisories. No fix was named for CVE-2026-43632, so leave `--sleep-idle-seconds` unset.
3. On the owner's hardware: cold start, median and p95 latency, peak VRAM and valid-response rate on a fixed prompt set, compared with limits agreed beforehand.
4. With the network disabled, the same results and no outbound attempts.

Reverse by selecting MockAI or another OpenAI-compatible server. No database change is involved. Reconsider if 8 GB is not enough, or if targets are missed.
