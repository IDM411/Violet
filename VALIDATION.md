# Validation — Phase 0

Executed locally on Linux, Python 3.12.16:
- `python -m unittest discover -s tests -v`: 16 tests passed, exit 0.
- `python -m violet --db /tmp/violet-demo-test.db demo`: successful simulation with stored outcome, evidence, summary and persistent history.

The integration tests launch separate CLI processes and forcibly terminate a child process after it claims a task (exit 17); the next worker records interrupted state. Timeout and running cancellation are cooperative, not hard process termination. No real AI or coding changes were performed.

GitHub Actions is configured for Windows/Linux × Python 3.11/3.12. Its results are not asserted here; inspect the Actions run after publishing. See SECURITY.md for limitations.

## First review revision

Linux Python 3.12 passed 21 tests including five review regressions. The original outcome test failed for both failed and unknown values before the fix. Remote checks are revision specific.

## Storage revision

Linux Python 3.12 passed 28 tests. A separate check upgraded a copy of an original unversioned demo database and compared all 12 event rows before and after. Contention tests use real SQLite reserved locks with shortened busy timeouts.

## Merged Phase 0 baseline

At 07aa378, 33 tests and the demo passed on Linux with Python 3.13; the suite also passed with 3.11 and 3.12. Separate checks stopped a worker before and after each database commit in two scenarios (104 points): databases passed SQLite's integrity check and interrupted work was not replayed. Windows is covered by GitHub Actions only.
