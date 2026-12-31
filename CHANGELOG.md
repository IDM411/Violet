# Changelog

## Unreleased

- Added the offline Phase 0 queue, simulated workflow, operator CLI and test matrix.
- Corrected outcome handling, summary retry and evidence retention, permission error classification and status reads during reserved writes.
- Kept agent evidence when a resumed attempt or the first write after delegation fails. Unknown task IDs now exit 2 for cancel and approve.
