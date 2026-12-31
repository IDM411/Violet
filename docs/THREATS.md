# Trust boundaries

Current trust roots are the local operator, installed Python code and local storage. The CLI and SQLite database share the same OS identity. There is no hostile-plugin isolation.

| Input or failure | Current response | Required before expansion |
|---|---|---|
| Task text requests new permissions | Fixed workflow and tool policy | Test hostile comments, pages and documents as inert fixtures |
| Agent fabricates success | Schema and outcome checks; a claimed `completed` is trusted | Independent evidence validation |
| Operator approval reused | Local status transition | Bind identity, payload, revision and expiry to one action |
| Worker dies mid-task | Mark interrupted on next run | Reconcile external effects before replay |
| Adapter hangs | Cooperative checkpoints | Killable isolated worker and enforced quotas |
| Sensitive input appears in history | Synthetic inputs only | Minimize, redact, expire and restrict access |
| Database is altered | Local OS trust | Integrity checks and tested restoration |

When adding an integration, document data flows, destinations, credentials, allowed actions, denial behavior and emergency disable procedure. Test with synthetic secrets. If exposure is suspected, disable the integration, restrict access to evidence, revoke affected credentials and notify the owner privately.
