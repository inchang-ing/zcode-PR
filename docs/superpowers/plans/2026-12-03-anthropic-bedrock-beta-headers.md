# Bedrock beta default headers implementation plan

> **For agentic workers:** Use superpowers:executing-plans inline, then one independent review of the final branch.

**Goal:** Lift the effective `anthropic-beta` header into Bedrock's `anthropic_beta` JSON field, including client defaults, copied defaults, and environment defaults.

**Architecture:** Reuse `build_headers` in the shared Bedrock request preparation function. Preserve request overrides, omission, empty values, explicit JSON body values, and existing comma splitting. Add public-client wire regressions to the existing Bedrock test module; no new dependencies or public API.

**Tech stack:** Python 3.12.4 on Windows, repository uv.lock, httpx2/respx, pytest, Ruff and Pyright via repository scripts.

**Spec:** https://github.com/anthropics/anthropic-sdk-python/issues/2114 and the repository CLAUDE.md/CONTRIBUTING.md saved in qualification evidence.

## Constraints and review focus

- Only handwritten `src/anthropic/lib/bedrock/_client.py` and existing `tests/lib/test_bedrock.py` should change.
- Sync/async and stable/beta callers share preparation and must agree on wire headers/body.
- Constructor defaults, `with_options`, and `ANTHROPIC_CUSTOM_HEADERS` must all work.
- Request overrides, mixed-case headers, Omit, empty headers, no header, and explicit body must retain precedence.
- Keep whitespace splitting separate from older PRs #2024/#2062.
- Control-plane routes, signing, user profiles, and streaming route selection must remain covered by existing tests.
- Never claim real AWS execution: requests are intercepted at the real HTTP transport boundary.

## Task 1: Reproduce, repair, validate, publish

- [ ] Create `codex/fix-2114-bedrock-beta-default-headers` from exact origin/main and set repository identity.
- [ ] Install locked dependencies in an isolated environment; follow repository test/format/lint scripts.
- [ ] Add parameterized public wire tests in `tests/lib/test_bedrock.py`, commit tests without production changes, and capture the expected missing-beta failures.
- [ ] Merge client and request header layers using existing `build_headers`; keep `setdefault` and split semantics.
- [ ] Run the identical regressions green, the whole affected test file, relevant coverage, repository formatting/lint/type checks. Record limitations and baseline failures accurately.
- [ ] Commit final implementation and bind final verification to its exact SHA; obtain an independent review and resolve substantive findings.
- [ ] Refresh policy/collision state and live repository capacity; yield if reporter/another contributor has taken the issue.
- [ ] Prepare truthful Codex-disclosed PR body, contribution record and quality gate, then push/create through an authorized channel.
- [ ] Verify remote head/body/checks, register STATE.md in the same round, and release the local claim.

## Ledger

- Qualification: all 193 open PR file inventories and 11 relevant production patches checked; no same-behavior implementation. Local atomic claim acquired.
- Ruling: provide the release note in the PR description, because CLAUDE.md simultaneously asks for user-visible changelog notes and forbids manual edits to release-please-owned CHANGELOG.md. Do not edit generated release files.
- Ruling: use installed stable Python 3.12.4; the installed 3.10 interpreter is an RC. Report tested Python versions precisely.
