# OpenAI Python SDK contribution gate

The current CONTRIBUTING.md limits PRs, including docs/examples, to repository collaborators. The active account inchang-ing has READ viewerPermission, which alone does not prove whether it is an explicit read-only collaborator; the member check returned403. Current local policy admits this repository without verified qualification.

Use the existing per-repository blocked gate with dated primary-source evidence and the current account's permission observation. Scope only openai/openai-python; do not block the whole OpenAI organization or infer a ban on read-only investigation. Future collaboration access requires explicit re-verification before this local gate is removed.

- [x] Read current contribution policy and the two maintainer schema-follow-up comments; verify the current account is READ.
- [x] Add a regression covering case-insensitive repository identity, all supported contribution kinds, local filtering, live vet and scanning; observe the missing gate fail.
- [x] Add one repository policy record and run the focused test plus affected screening/structure suites.
- [x] Independently review the exact data/test change and evidence; keep unrelated working-tree changes untouched.
- [x] Record the current restriction, candidate dispositions and verified live monitoring state.

No upstream patch or PR is appropriate for #4349/#4350: maintainers already own the schema follow-up and generated files must not be hand-edited. This is local workflow protection, not an SDK implementation change.

Completed local gate and source-backed red/green verification;70 related tests pass and independent clarification review binds the exact working files. Qualification remains unverified, not disproven; no upstream SDK edit or public write.
