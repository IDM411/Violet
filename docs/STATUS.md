# Development handoff

Phase 0 implementation is available for review. Local evidence is in [VALIDATION.md](../VALIDATION.md). Verify the [current CI run](https://github.com/IDM411/Violet/actions) before closing the gate. No hardware integration has been validated.

## Suggested first issues, in order

See [review dispositions](REVIEW.md) for the first review round.

1. **Storage failures.** Expand finalization coverage to lock failures during checkpoint writes.
2. **Deadline and cancellation boundaries.** Test cancellation between steps and document cooperative delay.
3. **Database upgrades.** Preserve the version 1 contract and test rollback before any future layout change.
4. **Approval scope.** Design actor, target, expiration and revocation before real tools.

For each handoff record the branch and SHA, task, changed paths, commands and results, open risks, decisions needed and next reproducible action. Keep transient details in the PR. Update this file when the project baseline changes.
