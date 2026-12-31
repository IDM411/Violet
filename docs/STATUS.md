# Development handoff

The Phase 0 implementation is on `main` (07aa378). The [stage gate](STAGES.md) stays open until the owner records a decision. Local evidence is in [VALIDATION.md](../VALIDATION.md). Verify the [current CI run](https://github.com/IDM411/Violet/actions) before closing the gate. No hardware integration has been validated.

## Suggested first issues, in order

See [review dispositions](REVIEW.md) for decisions on earlier findings.

1. **Regression tests.** Add the remaining cases in [issue 5](https://github.com/IDM411/Violet/issues/5): step limit, input bounds, timeout retry, late cancellation and schema version.
2. **Queue order.** Tasks with equal priority and an identical timestamp run in random order. Decide whether submission order is required, then test it.
3. **Database upgrades.** Preserve the version 1 contract and test rollback before any future layout change.
4. **Approval scope.** Design actor, target, expiration and revocation before real tools.

For each handoff record the branch and SHA, task, changed paths, commands and results, open risks, decisions needed and next reproducible action. Keep transient details in the PR. Update this file when the project baseline changes.
