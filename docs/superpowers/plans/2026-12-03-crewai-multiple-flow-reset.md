# Multiple Flow reset contract test plan

> **For agentic workers:** Execute inline with executing-plans; request independent review before publication.

**Goal:** Address #10181 comment 7363506063 by pinning the existing stop-at-first-error and partial-progress behavior through the actual Click command.

**Architecture:** Add one parameterized test to the existing core CLI file. Build three real Flow/Memory objects with separate local stores, seed records directly without an embedding provider, inject an OSError only into the second store's reset, and verify that the first store remains reset while the third is untouched. Production behavior stays the same.

**Tech Stack:** Existing pinned CrewAI uv workspace, Python 3.12.4, real Click/Flow/Memory/local LanceDB and pytest.

**Spec:** https://github.com/crewAIInc/crewAI/pull/10181#issuecomment-7363506063 — both --memory and --all stop at the first failure; earlier resets are not rolled back.

- [ ] Verify original branch/head and acquire issue lease before editing.
- [ ] Read real reset command and memory storage paths; add both flag cases through CliRunner with real stores.
- [ ] Confirm current public-head behavior with the tests; these are contract tests for existing behavior, not a newly fixed defect.
- [ ] Run the affected core CLI file, existing 20-case before/after regression selection, formatter/linter and targeted coverage; retain exact commit and logs.
- [ ] Obtain independent review, update the existing evidence record and actual body, then pass the quality gate.
- [ ] Recheck remote feedback/head and publish an incremental test-only commit, preserving required AI disclosure. No separate public comment is necessary; the updated description links the review request and explains the contract.
