# Upstream dependency and architecture evaluation

Status: ADRs 0001 and 0005 accepted, the rest proposed and awaiting independent Codex review | Evidence date: 2027-01-01 | Base: `main` at `07aa378`

This document changes no runtime code, dependency, permission or phase gate. No integration here is approved for installation. Each "adopt" below means "propose a pilot when its phase opens and the owner agrees".

## Summary

| Project | Recommendation | Form | Earliest phase |
|---|---|---|---|
| ggml-org/llama.cpp | **Adopt first** ([ADR 0002](decisions/0002-local-inference-service.md)) | Independent local service | 1 |
| SYSTRAN/faster-whisper | **Adopt, after a hardware test** ([ADR 0003](decisions/0003-speech-to-text-service.md)) | Separate process with its own environment | 2 |
| OHF-Voice/piper1-gpl | Pilot, with conditions on license and voices | Separate process only | 2 |
| alibaba/OpenSandbox | Pilot against plain Docker ([ADR 0004](decisions/0004-constrained-coding-worker.md)) | Independent local service | 3 |
| OpenHands/software-agent-sdk | Pilot inside the sandbox ([ADR 0004](decisions/0004-constrained-coding-worker.md)) | Independent service | 3 to 4 |
| modelcontextprotocol/python-sdk | Defer until a specific MCP server is needed | Dependency of a separate adapter process | 1 or later |
| dscripka/openWakeWord | Defer, use push-to-talk first | None yet | 2, optional |
| pipecat-ai/pipecat | Reference its architecture | None | 2 |
| letta-ai/letta | Reference its memory design, reject the software | None | 2 |
| langchain-ai/langgraph | Reject, reference its checkpoint tests | None | None |
| BerriAI/litellm | Reject | None | None |
| OpenInterpreter/open-interpreter | Reject | None | None |

No fork is recommended. A fork would make one maintainer responsible for upstream security fixes, and every useful project here can be reached through a process boundary instead.

Four findings matter most:

1. **Two repositories are no longer what their names suggest.** `letta-ai/letta` now only points to `letta-code`, a Node.js coding agent, and its Python server is retired. `open-interpreter` is now a Rust fork of OpenAI Codex. Its Python package has had no release since October 2024.
2. **One 8 GB GPU cannot hold the proposed language model and a large speech model together.** See [the memory budget](#8-gb-vram-budget).
3. **Licensing needs care when Violet is distributed.** Violet and Piper are both GPL-3.0-or-later, and the pre-trained openWakeWord models forbid commercial use.
4. **Violet's current contracts cannot carry a real adapter yet.** See [contract gaps](#contract-gaps-to-close-first). These matter more than the choice of any upstream project.

## Method and limits

- Read each project's public README, license, security policy and relevant documentation, without signing in.
- Resolved dependencies with `uv pip compile` for Python 3.12 on Linux x86_64 and Windows x86_64. "Packages" below counts the project itself and everything it pulls in.
- Checked each resolved version against the advisories in the PyPI JSON API. Package history was sampled (up to about 65 releases per project), so historical advisory counts are minimums.
- Read the published wheels for telemetry and network code.
- Installed the Python candidates in disposable Linux environments outside this repository. Imported each one with network calls blocked and logged. LangGraph also ran a one-node graph, and MCP ran one in-memory tool call.

**Not tested:** Windows execution, any GPU, model downloads, speech quality, latency, sandbox escape, or any upstream test suite. Windows statements come from published wheels, resolver results and upstream documentation. This is not legal advice. Third-party benchmark figures are marked as such.

**Estimates:** development time saved is a rough judgment in developer-days, compared with building only the part Violet needs. Confidence is low. Use it to rank options, not to plan dates.

### Measured footprint

| Package and version | Latest release | Packages, Linux / Windows | Installed size, Linux | Network calls on import |
|---|---|---|---|---|
| openhands-sdk 1.73.1 | 2026-12-18 | 133 / 135 | 383 MB | 3 to raw.githubusercontent.com |
| openhands-agent-server 1.73.1 | 2026-12-18 | 189 / 191 | Not measured | Not tested |
| pipecat-ai 1.19.0 | 2026-12-18 | 44 / 46 | 234 MB | None |
| litellm 1.116.0 | 2026-12-29 | 61 / 62 (146 with proxy) | 313 MB | None |
| mcp 2.4.1 | 2026-12-23 | 28 / 29 | 34 MB | None |
| opensandbox 1.3.2 (client) | 2026-12-30 | 17 / 17 | Not measured | Not tested |
| opensandbox-server 1.3.2 | 2026-12-30 | 63 / 63 | Not measured | Not tested |
| faster-whisper 1.2.1 | 2025-10-31 | 23 / 24 | 371 MB | None |
| piper-tts 1.9.3 | 2026-12-28 | 7 / 7 | 183 MB | None |
| openwakeword 0.6.0 | 2024-02-11 | Unresolvable on Linux 3.12 / 19 | 292 MB (Python 3.11) | None |
| langgraph 1.3.6 | 2026-12-22 | 38 / 38 | 58 MB | None |
| open-interpreter 0.4.3 | 2024-10-26 | 151 / 152 | Not measured | Not tested |

llama.cpp is a native program, so it adds no Python packages. Letta's PyPI package is now one bundled Node.js application of about 75 MB compressed.

### 8 GB VRAM budget

| Component | Reported memory | Source |
|---|---|---|
| Qwen3.5 9B, Q4_K_M, 32K context | 6.8 GB | [Third-party calculation](https://localllm.in/blog/llamacpp-vram-requirements-for-local-llms) |
| Qwen3.5 9B, Q4_K_M, 8K context | 7.1 GB, about 33 tokens/s on an RTX 4060 | [Third-party test](https://dev.to/plasmon_imp/i-pitted-3-qwen35-models-against-each-other-on-an-rtx-4060-8gb-what-spec-sheets-dont-tell-you-ko0) |
| Whisper large-v2, int8, on GPU | 2.9 GB | [faster-whisper README](https://github.com/SYSTRAN/faster-whisper) |
| Whisper small, int8, on CPU | 1.5 GB of system RAM, 13 minutes of audio in 1m42s on an i7-12700K | Same README |

The two 9B figures use different methods and do not agree exactly, but both leave too little room for a large Whisper model. Start with speech recognition on the CPU. The fallbacks are a smaller language model or loading one model at a time. Measure this on the owner's hardware before choosing models.

## Contract gaps to close first

Found while checking how each candidate would fit `violet/contracts.py` and `violet/engine.py`:

| Current behavior | Why it blocks real adapters | Smallest change to propose |
|---|---|---|
| `summarize` receives no checkpoint callback | A slow model call cannot be cancelled and can outlast its deadline. Reproduced: a 2-second call finished under a 0.1-second timeout | Calls that Violet can stop, as set out in [ADR 0005](decisions/0005-adapter-call-contract.md) |
| Handlers run inside the worker process | A stalled or hostile adapter has the operator's permissions and cannot be killed | Killable child process, also in ADR 0005. Full isolation is still required before real delegation |
| Task timeout is capped at 30 seconds | A cold model load or coding task may take longer | Separate limits for each adapter, chosen from measurements |
| Every field is a string of 1 to 4096 characters | Diffs, transcripts and audio do not fit | Store artifacts separately and pass a bounded reference with a hash |
| `scenario` accepts only simulation values | Real requests would carry simulation controls | Separate the simulation controls, already noted as M7 in [REVIEW.md](REVIEW.md) |
| Approval is one flag on a task | It is not bound to an action, target or expiry | Scoped one-time approvals, already listed in [STATUS.md](STATUS.md) |

These belong to Phase 0.1 or to the first adapter design. They are not part of this change.

## Rules for every integration

[ADR 0001](decisions/0001-third-party-adapter-boundary.md) (accepted) sets these out in full:

- Violet's engine, policy, audit history and SQLite queue stay the only authority. No upstream framework schedules Violet tasks, grants permission or owns the task record.
- The `violet` package stays standard-library only. Third-party code runs in another process with its own pinned environment.
- Each adapter implements a small Violet protocol and has a fixture-based fake. Removing the adapter must leave the offline tests passing.
- Upstream output is untrusted data. Upstream approval prompts never count as Violet approval.
- Telemetry, auto-update, model download and remote access are off. Versions and model files are pinned by hash.

## Evaluations

### 1. ggml-org/llama.cpp

| Question | Finding |
|---|---|
| 1. Requirements | The live form of P0-01 (replaceable provider), and the Phase 1 local inference goal. |
| 2. Recommendation | **Independent service.** Run `llama-server` and call it over loopback HTTP with Python's standard library. Do not use `llama-cpp-python`, which puts native code in Violet's process and ships only source on PyPI. |
| 3. License | MIT. Keep the notice if Violet ever ships the binary. Bundled components have their own permissive notices. Each model has a separate license that must be recorded. |
| 4. Maintenance and risk | Very active, with new development builds daily. Recent advisories include unauthenticated memory corruption in `llama-server` ([CVE-2026-107183](https://access.redhat.com/security/cve/CVE-2026-107183)), another in its tokenization endpoints when `--sleep-idle-seconds` is set ([CVE-2026-43632](https://access.redhat.com/security/cve/cve-2026-43632)), and several in the optional RPC server ([CVE-2026-118375](https://access.redhat.com/security/cve/CVE-2026-118375)). The first is [fixed in build b11393 and v0.6.0](https://security-tracker.debian.org/tracker/CVE-2026-107183). The second is [reported for builds b7492 to b9060](https://security-tracker.debian.org/tracker/CVE-2026-43632), with no fix named. [Model file parser flaws](https://openwall.com/lists/oss-security/2026/05/15/19) were also reported. Upstream's security policy says private disclosure is disabled until further notice. |
| 5. Offline and telemetry | Runs offline with a local model file, and `--offline` blocks network access. No telemetry is mentioned in the documentation reviewed, but the source was not audited. The `-hf` option downloads models, so do not use it. |
| 6. Platforms | Windows and Linux builds exist for CPU, CUDA and Vulkan. |
| 7. 8 GB VRAM | Good fit. A 9B model at Q4 fits with a limited context. |
| 8. Effort and saving | Low complexity: 2 to 4 days for the adapter and tests. Saves well over 100 days, because writing an inference engine is not realistic. |
| 9. If abandoned | The adapter speaks the OpenAI-compatible protocol, so Ollama or LM Studio can replace it. MockAI remains the fallback. Keep the last good binary and model files. |
| 10. Tests | Integration: recorded replies for valid, malformed, truncated, oversized and slow output. Regression: same prompt set after every binary or model update. Security: refuses non-loopback addresses and redirects, hostile text cannot change policy, key never reaches logs, no outbound traffic. |

GitHub releases contain only development builds. Upstream publishes stable versions as tags and through its installer. Pin an exact build by hash, no older than b11393 or v0.6.0. Leave `--tools`, `--agent`, the MCP proxy and RPC off, because they expose files or the network.

### 2. SYSTRAN/faster-whisper

| Question | Finding |
|---|---|
| 1. Requirements | Phase 2 local speech recognition. No Phase 0 requirement. |
| 2. Recommendation | **Separate process** with its own environment, used as a pinned dependency there and not in Violet. |
| 3. License | MIT. The Silero voice detection model is bundled. Its PyAV dependency bundles FFmpeg, so review FFmpeg's license terms before distributing an installer. Record the license of the chosen Whisper model. |
| 4. Maintenance and risk | Mature but slow: no PyPI release in 2026. Its engine, CTranslate2, had 16 releases in 2026, the latest on 2026-12-24. No advisories found in PyPI data. The main risk is decoding hostile audio files, which microphone-only PCM input avoids. |
| 5. Offline and telemetry | Offline with a local model directory and `local_files_only=True`. By default it downloads from Hugging Face. No telemetry code found in the package. |
| 6. Platforms | Wheels resolve on both systems. GPU use on Windows needs separate NVIDIA CUDA 12 and cuDNN 9 libraries. |
| 7. 8 GB VRAM | Fits alone: 2.9 GB for large-v2 at int8. Not alongside the 9B language model. Use the CPU first. |
| 8. Effort and saving | Medium: 4 to 7 days including push-to-talk. Saves roughly 20 to 40 days. |
| 9. If abandoned | whisper.cpp behind the same transcript contract. It shares maintainers and tooling with llama.cpp. |
| 10. Tests | Integration: synthetic clips, silence, noise, cancellation and a missing model. Regression: fixed word error rate and latency limits. Security: oversized and malformed audio, no capture when the microphone is off, a transcript that says "approve" grants nothing. |

### 3. OHF-Voice/piper1-gpl

| Question | Finding |
|---|---|
| 1. Requirements | Phase 2 local speech output. |
| 2. Recommendation | **Pilot as a separate process.** Do not import it into Violet. |
| 3. License | GPL-3.0-or-later. Running it privately creates no source obligation. Distributing it does: provide the license and corresponding source. Violet uses the same license, so the two can be distributed together. Keep it in a separate process anyway, as ADR 0001 requires. **Voices are licensed separately.** Many derive from a dataset that excludes commercial use. Choose one from upstream's [commercial use list](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/COMMERCIAL_USE.md), such as `en_US-ljspeech-medium`, and keep its `MODEL_CARD`. |
| 4. Maintenance and risk | 12 releases in 2026, but the README says the project is looking for maintainers and the package is marked alpha. Small footprint of 7 packages. No advisories found in PyPI data. |
| 5. Offline and telemetry | Offline after a voice is downloaded. No telemetry code found. Its web server listens on all interfaces by default, so pass `--host 127.0.0.1` or use the command line. |
| 6. Platforms | Wheels for Windows x86_64 and Linux x86_64 and ARM64. |
| 7. 8 GB VRAM | Runs on the CPU, so it does not compete for VRAM. |
| 8. Effort and saving | Low: 2 to 3 days. Saves roughly 20 to 30 days. |
| 9. If abandoned | Windows and Linux system voices, or another ONNX speech engine behind the same text-to-audio contract. Text output always remains. |
| 10. Tests | Integration: fixed phrases, long text, cancellation and a missing voice. Regression: output format and latency. Security: text passed as data and never through a shell, loopback only, secrets and hidden evidence not spoken, license record for the chosen voice. |

### 4. alibaba/OpenSandbox

| Question | Finding |
|---|---|
| 1. Requirements | Phase 3 isolation: filesystem limits, blocked network, clean environment, hard termination and quotas. |
| 2. Recommendation | **Independent service, as a pilot** against a plain `docker run` baseline. Plain Docker may be enough for one worker. |
| 3. License | Apache-2.0. Keep the license and notices, and state changes if modified. The server pulls in LGPL psycopg. |
| 4. Maintenance and risk | Active: the server had 26 releases in 2026. The project moved to `opensandbox-group/OpenSandbox` under the Agentic AI Foundation. The package is marked alpha. The server needs Docker access, which is close to administrator access on Linux. It can start without an API key after an explicit acknowledgment. Upstream reports a signing and provenance gap in current releases. No advisories found in PyPI data, which is weak evidence for a young project. |
| 5. Offline and telemetry | Runs locally once images are stored. OpenTelemetry export is optional and needs configuration. |
| 6. Platforms | Linux with Docker. Windows would need Docker Desktop or WSL2, and this was not tested. |
| 7. 8 GB VRAM | Needs no GPU. A sandbox should not receive GPU access. |
| 8. Effort and saving | High: 8 to 15 days including adversarial tests. Saves roughly 10 to 25 days over a full custom sandbox service, but possibly nothing over plain Docker for a single worker. |
| 9. If abandoned | Plain Docker or Podman behind the same worker contract. |
| 10. Tests | Integration: create, run, collect output, destroy, and recover after a crash. Regression: no leftover containers. Security: host file access, symlink escape, network and metadata addresses, fork bomb, memory limit, kill during execution, no credentials inside. |

The default container runtime shares the host kernel. Upstream supports gVisor for stronger isolation, but its outbound network policy does not work with gVisor. gVisor itself [can run with external networking off](https://gvisor.dev/docs/user_guide/networking).

There is a larger mismatch. OpenSandbox controls each sandbox through an HTTP agent inside the container. Reading the 1.3.2 server code, no address for that agent is available when Docker networking is `none`, so it appears unable to run commands in that mode. Violet wants no network by default, which plain Docker supports directly. This comes from the code, not from a running server, so confirm it first in the pilot.

### 5. OpenHands/software-agent-sdk

| Question | Finding |
|---|---|
| 1. Requirements | The live form of P0-05 (coding agent with checkpoints), Phase 3 execution and Phase 4 orchestration. |
| 2. Recommendation | **Independent service, as a later pilot** behind `CodingAgent`, and only inside an approved sandbox. |
| 3. License | MIT. Its tracing library pulls in `lmnr-claude-code-proxy`, whose package metadata says proprietary. Resolve that before any redistribution. |
| 4. Maintenance and risk | Very active: 111 releases in 2026, which also means frequent change. Largest footprint here, with 133 packages for the SDK and 189 for the server. It depends on LiteLLM. On the evidence date the newest compatible orjson and Pillow versions had open advisories. It exists to run shell commands and edit files, so its full authority must be contained from outside. |
| 5. Offline and telemetry | Can use a local model endpoint. SDK tracing starts only when its environment variables are set. The server contains PostHog analytics that need recorded consent, and `DO_NOT_TRACK=1` forces them off. Importing the SDK made three attempts to reach GitHub. Setting `LITELLM_LOCAL_MODEL_COST_MAP=True` stopped them in our test. |
| 6. Platforms | Resolves on both systems and contains a Windows terminal implementation. Requires Python 3.12, while Violet supports 3.11, which is another reason for a separate environment. |
| 7. 8 GB VRAM | The SDK needs no GPU. Whether a 9B model can complete coding tasks reliably is unproven and must be measured. |
| 8. Effort and saving | High: 10 to 20 days after the sandbox exists. Saves roughly 30 to 60 days over a custom coding agent. |
| 9. If abandoned | Another coding agent behind `CodingAgent`, or `SimulatedAgent` with human-run tools. Keep no Violet state in its conversation store. |
| 10. Tests | Integration: a disposable repository, progress mapping, cancellation and timeout. Regression: false success claims rejected using independent test evidence. Security: hostile repository instructions, attempted push, credential search, writes outside the worktree. |

### 6. modelcontextprotocol/python-sdk

| Question | Finding |
|---|---|
| 1. Requirements | Could supply external tools behind P0-02 (typed tools) and P0-06 (policy), such as Phase 1 read-only research. |
| 2. Recommendation | **Defer.** When a specific MCP server is needed, use the SDK as a dependency of a separate adapter process. The planned read-only GitHub adapter needs only a few HTTP requests, so it does not justify the SDK. |
| 3. License | MIT. Keep the notice if redistributed. |
| 4. Maintenance and risk | The official SDK, active, with a written support policy for 1.x and 2.x. 28 packages. At least 11 past advisories, mostly in HTTP, OAuth and session handling. No known advisory affects 2.4.1. The larger risk is each MCP server, which is separate code with its own permissions. |
| 5. Offline and telemetry | Works offline over stdio. It includes the OpenTelemetry API but no exporter. |
| 6. Platforms | Windows and Linux, Python 3.11 or newer. |
| 7. 8 GB VRAM | No GPU use. |
| 8. Effort and saving | Medium: 3 to 6 days for a safe client adapter. Saves roughly 5 to 10 days for each protocol feature used, and nothing until a server is chosen. |
| 9. If abandoned | The protocol is open. A small stdio client for the few calls Violet uses could replace it. |
| 10. Tests | Integration: a local fake server over stdio. Regression: schema changes are refused until reviewed. Security: tool names and descriptions treated as data, unlisted tools denied, tool definition changed after approval, oversized output, child process killed, no inherited credentials. |

If adopted, allow stdio only, one pinned server at a time, with an explicit tool allowlist in `policy.py`. MCP annotations such as "read-only" are claims by the server, not permissions.

### 7. dscripka/openWakeWord

| Question | Finding |
|---|---|
| 1. Requirements | The Phase 2 wake word idea. It is optional, because push-to-talk is already the planned fallback. |
| 2. Recommendation | **Defer.** Build push-to-talk first. |
| 3. License | Code is Apache-2.0. Included models are CC BY-NC-SA 4.0, which forbids commercial use and adds share-alike terms. A self-trained model may avoid this if its training data allows it. |
| 4. Maintenance and risk | The last release was in February 2024. The repository is not archived. 116 issues were open in November 2026. No advisories found in PyPI data, which says little about an inactive package. |
| 5. Offline and telemetry | Offline after its models are downloaded from GitHub. No telemetry code found. |
| 6. Platforms | **Version 0.6.0 cannot be installed normally on Linux with Python 3.12**, because `tflite-runtime` has no matching build. An unpinned install silently selects the older 0.4.0. It works on Python 3.11, and it resolves on Windows. |
| 7. 8 GB VRAM | Runs on the CPU. |
| 8. Effort and saving | Medium: 4 to 8 days including false activation tests. Saves roughly 15 to 30 days over training a detector, but nothing if push-to-talk is enough. |
| 9. If abandoned | Treat it as unmaintained already. Alternatives to evaluate are `pyopen-wakeword` and `livekit-wakeword`. The second needs LiveKit Cloud for training, and its bundled model license was not established. |
| 10. Tests | Integration: recorded positive and negative clips. Regression: false activations per hour and missed activations. Security: microphone off means no capture, audio is discarded before activation, a wake word grants no authority. |

### 8. pipecat-ai/pipecat

| Question | Finding |
|---|---|
| 1. Requirements | Phase 2 voice pipeline: turn-taking, interruption and streaming. |
| 2. Recommendation | **Reference its architecture.** Its frame pipeline and interruption handling are useful designs. Push-to-talk needs only record, transcribe, answer and speak. |
| 3. License | BSD-2-Clause. Keep the notice if code is copied. Its Piper option brings in GPL code. |
| 4. Maintenance and risk | Active: 32 releases in 2026. 44 packages before any voice service is added. Two past advisories, including [remote code execution through unsafe deserialization](https://nvd.nist.gov/vuln/detail/CVE-2025-62373), fixed in 0.0.94. The resolved Pillow version had an open advisory on the evidence date. |
| 5. Offline and telemetry | Can run with local Whisper, Piper and Ollama services. Tracing and Sentry support are optional. Most integrations are cloud services. |
| 6. Platforms | Resolves on both systems. Local audio needs PyAudio. |
| 7. 8 GB VRAM | The framework needs no GPU. The models it calls follow the budget above. |
| 8. Effort and saving | High: 8 to 15 days, including mapping its event loop to Violet's checkpoints. Saves roughly 15 to 30 days only if full-duplex conversation becomes a requirement. |
| 9. If abandoned | Nothing to replace while it is only a reference. |
| 10. Tests | If reconsidered: interruption during each stage, dropped frames, local transport only, no unplanned network access, and proof that it cannot start a Violet task without policy. |

Reconsider it if the owner asks for natural interruption without push-to-talk and a measured prototype shows the simple loop is not enough.

### 9. letta-ai/letta

| Question | Finding |
|---|---|
| 1. Requirements | Phase 2 personal knowledge. |
| 2. Recommendation | **Reject the software, reference the memory design.** The idea of small, editable memory blocks with separate archival storage is useful. Violet also needs approval before saving, provenance, correction, export and deletion. |
| 3. License | Apache-2.0. Keep the license and notices if code is copied. |
| 4. Maintenance and risk | The named repository now only points to `letta-ai/letta-code`. The Python API server that earlier guides describe is retired and kept in an `archive` branch. The replacement is a very active Node.js coding agent with its own tools, scheduler and sub-agents, which overlaps with Violet's engine. |
| 5. Offline and telemetry | A local mode works without an account and supports llama.cpp, Ollama and LM Studio. **Telemetry is on by default** in the 0.34.12 package. The code turns it off with `LETTA_CODE_TELEM=0` or `DO_NOT_TRACK=1`. The npm package also includes an install analytics library. |
| 6. Platforms | Windows and Linux packages exist. The npm version needs Node.js 22.19 or newer. |
| 7. 8 GB VRAM | No GPU use of its own. Agent prompts would compete for the small context of a 9B model. |
| 8. Effort and saving | High: 10 to 20 days, mostly spent disabling overlapping features. Likely saves nothing over a small SQLite store with full-text search. |
| 9. If abandoned | The Python server is the abandoned case. Violet's own SQLite memory avoids the risk. |
| 10. Tests | For Violet's own memory: preview before saving, provenance, correction, export, real deletion including backups, and injected text that cannot write a memory. |

### 10. langchain-ai/langgraph

| Question | Finding |
|---|---|
| 1. Requirements | Overlaps P0-03, P0-04, P0-07 and P0-09, which Violet already implements and tests. |
| 2. Recommendation | **Reject.** It would replace the engine the owner asked to preserve. Reference its checkpoint and resume behavior when writing recovery tests. |
| 3. License | MIT. Hosted LangSmith services are separate and commercial. |
| 4. Maintenance and risk | Very active: 59 releases in 2026. 38 packages. The checkpoint packages had at least seven past advisories, including unsafe deserialization and SQL injection in the SQLite store. No known advisory affects the resolved versions. Violet stores plain JSON, which avoids object deserialization. |
| 5. Offline and telemetry | Runs offline, confirmed with a one-node graph. LangSmith tracing is installed as a dependency but stays off unless enabled. An inherited tracing variable would turn it on. |
| 6. Platforms | Windows and Linux, Python 3.11 or newer. |
| 7. 8 GB VRAM | No GPU use. |
| 8. Effort and saving | High: 10 to 20 days to migrate and prove the same guarantees. Saves nothing for a fixed two-step workflow. |
| 9. If abandoned | Nothing to replace. |
| 10. Tests | None needed. If it ever runs inside one delegated adapter: no second source of task state, tracing forced off, cancellation passed through, and no approval decided by a graph. |

### 11. BerriAI/litellm

| Question | Finding |
|---|---|
| 1. Requirements | P0-01, by offering one interface to many model providers. |
| 2. Recommendation | **Reject.** Violet needs one local OpenAI-compatible endpoint, which the standard library can call. |
| 3. License | MIT outside the enterprise directory, which has a separate license. The proxy extra installs `litellm-enterprise`, marked proprietary. |
| 4. Maintenance and risk | Extremely active: 302 releases in 2026, including pre-releases and older lines. 61 packages, 146 with the proxy. On 2026-03-24, [versions 1.82.7 and 1.82.8 on PyPI contained a credential stealer](https://docs.litellm.ai/blog/security-update-march-2026). Upstream says 1.83.0 came from a rebuilt release process. At least 43 advisories appeared across sampled versions, mostly in the proxy. None is known for 1.116.0. |
| 5. Offline and telemetry | Works with local endpoints. It can fetch a price list from GitHub unless `LITELLM_LOCAL_MODEL_COST_MAP=True`. Many optional logging integrations can send prompts to outside services. |
| 6. Platforms | Windows and Linux wheels of about 60 MB. |
| 7. 8 GB VRAM | No GPU use. |
| 8. Effort and saving | Low: 1 to 2 days. Saves roughly 1 day with one endpoint, and perhaps 5 to 10 if many cloud providers were approved. |
| 9. If abandoned | Nothing to replace. |
| 10. Tests | None needed directly. OpenHands brings it in, so the worker needs a locked version, blocked network and a check that no malicious version is ever allowed. |

### 12. OpenInterpreter/open-interpreter

| Question | Finding |
|---|---|
| 1. Requirements | P0-05 and Phase 3 execution. It also offers desktop control, which Violet has not approved. |
| 2. Recommendation | **Reject.** It is a complete agent that runs commands on the host, with its own sessions and permissions. OpenHands covers the same need with a clearer service boundary. |
| 3. License | Current Rust version: Apache-2.0, with a notice file to keep. The old Python package pulls in GPL-3.0 `html2text`, and its own license metadata is empty. |
| 4. Maintenance and risk | The repository is active, but it is a new product: a Rust fork of OpenAI Codex. The PyPI package has been unchanged since October 2024. Installing it today selects LiteLLM 1.83.0 with 16 distinct advisories and Starlette 0.37.2 with 7. |
| 5. Offline and telemetry | Works with OpenAI-compatible endpoints, including local ones. The telemetry default of the Rust version could not be confirmed. Its configuration page does not mention telemetry. |
| 6. Platforms | Upstream says it has native sandboxing on Windows, macOS and Linux. Not tested. |
| 7. 8 GB VRAM | No GPU use of its own. Same open question as OpenHands about small models. |
| 8. Effort and saving | High: 10 to 20 days. Saves little beyond what an OpenHands pilot would. |
| 9. If abandoned | The Python version is the abandoned case. OpenAI Codex is the direct upstream of the Rust version. |
| 10. Tests | If reconsidered: everything in the OpenHands row, plus proof that desktop control, auto-update and telemetry are off. |

## Shared test plan

No adapter should be enabled until these pass, in addition to its own row above.

| Type | Required evidence |
|---|---|
| Integration | The same contract suite passes for the fake and the real adapter. A missing service gives a clear failure and leaves the queue usable. |
| Regression | The full Phase 0 suite and demo pass with every adapter removed, on Windows and Linux with Python 3.11 and 3.12. Cancellation, retry, restart and evidence reuse behave the same. |
| Policy | An unregistered adapter is denied before its handler runs. Text from a model, file, transcript or tool cannot grant permission. |
| Containment | A stalled adapter is killed at its deadline. Oversized or malformed output is rejected. The audit history records the outcome without secrets. |
| Supply chain | Dependencies and binaries are locked by hash, checked for advisories and licenses, and installed without network access from a local copy. |
| Network | Only the configured loopback address is contacted. Any other connection fails the test. |
| Rollback | Disabling the adapter restores the previous behavior without changing the database. |

## Order of work

1. Finish the open Phase 0 reliability work and the Phase 0 gate. This evaluation does not block it or depend on it.
2. Close the contract gaps, starting with ADR 0005.
3. In Phase 1, build the inference adapter against recorded replies, then measure llama.cpp on the owner's hardware (ADR 0002).
4. In Phase 2, add push-to-talk with faster-whisper on the CPU (ADR 0003), then a Piper pilot.
5. In Phase 3, compare plain Docker and OpenSandbox before any coding agent runs (ADR 0004).

## Owner decisions

Decided on 2027-01-01:

- Violet uses GPL-3.0-or-later, because the owner does not want it used in closed products.
- ADR 0001 is accepted as the rule for all third-party code.
- ADR 0005 is accepted as the design for adapter calls.

Open: which of ADRs 0002 to 0004 may move to a pilot. This can wait until each phase opens.

## Independent review

| Reviewer | Scope | Result |
|---|---|---|
| Claude | Author of this version | Not an independent review |
| Codex | Reproduce the evidence and challenge the recommendations | Pending |
| Claude | Review of Codex's findings | Pending |

Reviewers should check the evidence before reading the recommendations, record the commit reviewed, and list disagreements here instead of overwriting them. Neither review is owner approval.

## Reproducing the evidence

```sh
echo "mcp==2.4.1" | uv pip compile - --python-version 3.12 --python-platform x86_64-pc-windows-msvc
echo "openwakeword==0.6.0" | uv pip compile - --python-version 3.12 --python-platform x86_64-manylinux_2_28
curl https://pypi.org/pypi/litellm/1.83.0/json
```

The second command is expected to fail. The third returns license metadata and a `vulnerabilities` list. Results change as upstream projects publish new versions. Run installs only in a disposable environment.
