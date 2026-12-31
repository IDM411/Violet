# Development handoff

Phase 0 implementation is available for review. Local evidence is in [VALIDATION.md](../VALIDATION.md). Verify the [current CI run](https://github.com/IDM411/Violet/actions) before closing the gate. No hardware integration has been validated.

## Suggested first issues, in order

1. **Agent result semantics.** Inject an adapter returning a well-typed failure outcome. Require a failed task and preserve bounded evidence. Today the orchestrator checks the output shape but can mark any returned outcome successful.
2. **Deadline and cancellation boundaries.** Inject a delayed provider and request cancellation between steps. Check final state, retry count and history. Document the maximum cooperative delay.
3. **Evidence durability.** Make summarization fail after successful delegation. Preserve validated evidence separately and define replay rules before any real side effects.
4. **Database upgrades.** Introduce schema versioning with fresh-install, upgrade, incompatible-version and rollback fixtures.
5. **Approval scope.** Design actor, target, expiration, revocation and replay protections before adding consequential tools.

For each handoff record the branch and SHA, task, changed paths, commands and results, open risks, decisions needed and next reproducible action. Keep transient details in the PR. Update this file when the project baseline changes.
