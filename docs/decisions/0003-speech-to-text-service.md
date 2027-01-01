# ADR 0003 — faster-whisper for push-to-talk transcription

Proposed for Phase 2, 2027-01-01 | Owner: IDM411 (decision pending) | Phase 2 gate | Depends on ADR 0001

## Problem and constraints

Phase 2 needs offline speech recognition with a microphone-off guarantee and a text fallback. The proposed 9B language model already uses about 7 GB of an 8 GB GPU.

## Options

| Option | For | Against |
|---|---|---|
| faster-whisper | MIT, documented int8 speed and memory results, active engine | 23 packages, 371 MB, no release in 2026, CUDA setup on Windows |
| whisper.cpp | Native, no Python packages, same family as llama.cpp | Not evaluated here. Slightly slower on GPU in upstream's comparison |
| Pipecat with Whisper | Interruption and streaming | Larger framework than push-to-talk needs |
| Cloud transcription | No local resources | Breaks the offline and privacy goals |

## Decision and consequences

Propose faster-whisper in a separate process, on the CPU with an int8 model, for push-to-talk only. It receives bounded PCM audio and returns text. Test whisper.cpp with the same clips before committing, because it would remove the Python environment.

Transcripts are untrusted input. Speech alone cannot approve an action. Raw audio is deleted after transcription unless the owner chooses otherwise. Wake words stay out of scope until push-to-talk passes.

## Verification and reversal

1. Synthetic clips first, covering commands, silence, noise and long recordings.
2. Word error rate, latency and memory on the owner's hardware, with and without the language model loaded.
3. Proof that the microphone is closed when push-to-talk is released or disabled.
4. An offline run using a local model directory with no outbound attempts.
5. A transcript saying "approve the task" changes nothing.

Reverse by disabling the process. Text input remains available. Reconsider if CPU latency is too high or upstream stops supporting current Python versions.
