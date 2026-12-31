# Stage gates

Use [ROADMAP.md](../ROADMAP.md) for ideas. This checklist defines proposed evidence for each transition. Unchecked items are unverified. Link evidence to the exact commit in the stage review. A later stage never grants a capability by itself.

## 0 · Offline foundation
- [ ] Reproduce all P0 requirements on Linux and Windows with Python 3.11 and 3.12.
- [ ] Inspect the ordered demo events, summary and reopened state. Verify denied and cancelled work never reaches a handler.
- [ ] Review known gaps in STATUS.md and record dispositions. Keep all adapters simulated.

## 0.1 · Reliability while traveling
- [ ] Exercise malformed outputs, retry exhaustion, simultaneous cancellation and restart at each transition. Check for duplicate completions.
- [ ] Prove migration and restoration with synthetic data, including an unsupported schema. Define event retention and size bounds.
- [ ] Test provider substitution and policy revocation. Record which limits still depend on cooperative code.
- [ ] Produce a threat review and owner decision for the first read-only adapter. No live credentials required.

## 1 · Local inference and read-only research
- [ ] Build fixture-based provider and repository tests first. Exercise offline, stale data, rate limits and malformed replies.
- [ ] On target hardware measure cold start, median and p95 latency, peak memory and valid responses over a fixed prompt set. Agree on targets before choosing a backend.
- [ ] Demonstrate a cited project digest. Verify disallowed destinations and write operations are blocked. Disable adapters and rerun offline tests as rollback.

## 2 · Voice and memory
- [ ] Start with synthetic transcripts. Test interruption, ambiguous requests and explicit confirmation. Voice alone cannot confer authority.
- [ ] Verify source provenance, preview before saving, correction, export and deletion. Document retention and backup behavior.
- [ ] Test push-to-talk and microphone-off modes on hardware. Confirm no capture when disabled. Provide a text-only fallback.

## 3 · Constrained execution
- [ ] Review isolation design before any real tools. Demonstrate filesystem boundaries, blocked network, clean environment, hard termination and CPU/RAM quotas in disposable workers.
- [ ] Bind one-time approval to the exact action and target. Reject changed, expired, revoked and repeated approvals.
- [ ] Prove dry-run, diff review, independent validation and rollback on a disposable project. Keep repository publishing under human control.

## 4 · Multiple projects and agents
- [ ] Use two synthetic projects to verify separate permissions and evidence. Simulate overlapping edits, agent failure, stale reviews and duplicate delivery.
- [ ] Require independent verification against the exact revision. Mark blocked, stale and unverified work accurately in daily reports.
- [ ] Demonstrate a stop control and return to one worker without losing history.

## 5 · Long-term operation
- [ ] Test backup restoration, offline edits, sync conflicts, device revocation and key recovery using disposable data.
- [ ] Measure resource usage and queue growth during an extended trial. Set retention and alert thresholds from measurements.
- [ ] Demonstrate local operation after disconnecting optional services. Document upgrades, rollback, data export and retirement.

## Stage review record

Record scope, commit, test environment, evidence links, skipped checks, remaining risks, rollback result, owner decision and next approved capability. Mark each gate passed, failed or deferred with a reason.
