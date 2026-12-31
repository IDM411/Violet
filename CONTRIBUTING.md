# Development loop

1. Choose one unmet requirement or stage gate. Record observable behavior, exclusions and a failing example in an issue. Use synthetic inputs.
2. Branch from current main using a short name such as fix/agent-outcome. Note the starting commit. Keep unrelated edits separate.
3. Write a regression test, implement the smallest change and run the full suite from the root. Use a fresh temporary directory for state. Run the demo only against an isolated database because it drains queued work.
4. Update the requirements mapping, relevant stage evidence and security assumptions. For major decisions copy docs/decisions/TEMPLATE.md into a numbered file and link it in ARCHITECTURE.md.
5. Open a PR using the template. Reviewer checks the diff and independently reproduces behavior. Record results for the reviewed SHA, including skipped environments. Owner decides whether to merge.
6. After merge, refresh docs/STATUS.md when priorities or gates change. Never mark a stage complete based on a roadmap entry.

## Release check

Run the suite and demo from a clean checkout on both operating systems. Confirm the package version and changelog reflect actual behavior. Test upgrades on a disposable database copy and prove restoration before deploying a schema change. Document rollback and known incompatibilities. Keep real databases, secrets and generated logs outside the release.
