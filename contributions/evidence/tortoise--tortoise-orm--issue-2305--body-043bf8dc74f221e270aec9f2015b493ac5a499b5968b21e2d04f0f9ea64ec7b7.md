## Description

`MigrationGraph.leaf_nodes(app_label)` and `root_nodes(app_label)` now ignore edges to other apps when an app label is given. An app keeps its own leaf when another app depends on it, and keeps its own root when its first migration depends on another app. Calls without an app label retain the global behavior.

This fixes empty `app.__latest__`/`app.__first__` targets in migration planning and rollback. The executor and loader use the same graph helpers.

Fixes #2305.

## Review follow-up

- The shared boundary filter selects `parents` for roots and `children` for leaves. `Literal` is imported with `TYPE_CHECKING` at module level.
- The changelog references #2307.
- Merge commit `8116caf` incorporates fetched `develop` at `7b43710`. Its only manual conflict resolution is in `CHANGELOG.rst`, retaining both this fix and the upstream #2381 entry.

## Validation

- On upstream `7b43710` plus the unchanged regression test (`293e8c3`), `tests/migrations/` reports 1 failed, 318 passed, 6 skipped. The failure is the reported cross-app leaf/root regression.
- On `8116caf`, `tests/migrations/` reports 319 passed, 6 skipped.
- Both runs use the real package, Python 3.12.4, SQLite, and branch coverage. Targeted Ruff lint and format checks pass with Ruff 0.17.0.

Local verification used Windows and SQLite. PostgreSQL, MySQL, MSSQL, Linux CI, and the full make check were not rerun.

## Checklist

- [x] The changelog and regression tests are included.
- [x] The contributor guide was read for this follow-up.
- [ ] All repository tests and required CI checks have passed on the updated head.

## AI assistance

Earlier work used WorkBuddy. This follow-up used OpenAI Codex agents for conflict resolution, source inspection, and local test execution. Human review remains pending.
