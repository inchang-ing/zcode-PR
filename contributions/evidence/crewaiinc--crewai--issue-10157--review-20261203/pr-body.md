## Related issue

Part of #10157: Flow memory-reset CLI failure reporting. The separate upload-cache cleanup problem is covered by #10161.

## Summary

When a Flow reset raised `OSError` or `RuntimeError`, the helper printed a skipped-reset warning and returned. The command then printed a success message and exited with status 0.

Let those exceptions reach the existing command error handler, which reports the error on stderr and exits with status 1 before printing success for that Flow. Keep `FileNotFoundError` as a successful no-op when storage has never been created.

With multiple Flows, the command stops at the first error. Earlier successful resets are not rolled back, and later Flows are not attempted.

## Verification

- The original 20 regression cases produced 14 failures and 6 passes before the fix; all 20 are included in the final passing core CLI run. They exercise both flags with real Flow, Memory, MemoryScope and MemorySlice objects, injected storage errors, missing storage and an unbound scope.
- The follow-up requested in [this review](https://github.com/crewAIInc/crewAI/pull/10181#issuecomment-7363506063) adds both `--memory` and `--all` cases using three real Flow/Memory instances and three local LanceDB stores, each seeded with a record. The second reset checks that the first store is already empty, then raises `OSError`. The third reset must not run; the final store counts must be `[0, 1, 1]`.
- All 43 tests in the core reset-command test file pass on the final commit. Ruff check passes for the touched test file, the added test region passes Ruff formatting, and the diff passes whitespace checks.

The follow-up changes only tests; the production helper is unchanged.

- [x] Tests added or updated for the changed behavior
- [x] Relevant tests and quality checks pass locally

Validation uses Python 3.12 on Windows with the existing lockfile. The full test suite and Linux matrix were not run; no real provider calls were made. Records are seeded directly into the local stores without an embedding provider.

## Additional context

AI disclosure: this contribution and its follow-up were prepared and validated by OpenAI Codex. The required label is `llm-generated`; maintainers, please apply it if the author cannot label the PR.
