# Requirements and acceptance traceability

| ID | Phase 0 requirement | Acceptance evidence |
|---|---|---|
| P0-01 | Replaceable AI provider + deterministic mock | test_mock_is_deterministic, test_full_workflow_restart |
| P0-02 | Typed tools and strict schemas | test_registry_rejects_bad_input_and_output |
| P0-03 | Persistent SQLite queue | test_full_workflow_restart, test_cli_across_processes |
| P0-04 | Priorities, statuses, retries, deadlines, cancellation, history | test_priority_and_bounded_worker, test_failure_and_retry_history, test_timeout, test_timeout_retry_budget, test_cancel_queued, test_cancel_running, test_cancellation_before_final_commit |
| P0-05 | Simulated coding agent and checkpoints | test_full_workflow_restart |
| P0-06 | Independent default-deny policy and approval | test_unknown_workflow_denied, test_unknown_tool_denied_before_handler, test_approval_gate_persists, test_prompt_text_cannot_grant_permission, test_queued_review_without_approval, test_workflow_unregistered_after_submission |
| P0-07 | Workflow delegate -> summarize | test_full_workflow_restart |
| P0-08 | Structured execution audit and evidence | test_full_workflow_restart, test_failure_and_retry_history |
| P0-09 | Interrupted execution | test_killed_worker_recovery, test_worker_exclusion |
| P0-10 | Resource bounds | test_schema_and_resource_validation, test_timeout |
| P0-11 | Windows/Linux and Python 3.11/3.12 | CI matrix; local Linux 3.12 run; remote matrix must be checked |

Nonfunctional: offline operation, no third-party runtime dependency, no arbitrary execution or network, small replaceable interfaces, approval for new capabilities, documented limitations. No hardware or model integration is required to pass Phase 0.

Later phases require separate acceptance matrices. Do not claim requirements beyond tested evidence.

## First review regression requirements

See tests/test_review.py and [review decisions](docs/REVIEW.md). Only completed delegation can succeed. A summary retry must reuse persisted evidence, including after reopening the database. Preserve full valid evidence while bounding mock summaries. Distinguish OS errors from policy refusal. A reserved writer must permit status reads.

Storage acceptance tests in tests/test_storage.py cover schema adoption, incompatible database refusal (including a populated known layout with a newer version), fresh status readers during reserved writes, bounded finalization retries, restart after sustained contention and CLI errors. See README for operator recovery.

P0-10 additional coverage in tests/test_review.py includes test_step_limit, test_submit_bounds and test_run_bounds. Invalid requests must leave the queue unchanged.
