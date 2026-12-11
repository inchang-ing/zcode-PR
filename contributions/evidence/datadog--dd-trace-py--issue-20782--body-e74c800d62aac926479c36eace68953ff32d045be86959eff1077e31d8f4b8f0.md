Fixes #20782.

## Description

Preserve Anthropic's reported `cache_creation` TTL breakdown from `message_start` while reconstructing streamed responses. Streamed 1h writes then retain their reported TTL instead of falling back to the 5m metric. Non-streamed extraction, the legacy 5m fallback and final delta usage merging keep their existing behavior.

The regression compares streamed and non-streamed metrics for 1h, 5m, mixed and legacy usage, with output-only or updated input usage in the final delta. SDK-compatible fixtures retain the upstream subscriber lifecycle tests.

The signed candidate `ea97b4a0eedbeb3f90f4227920a8d9dd4250bcfc` rebuilds the complete tree of conflict-resolved candidate `482b189a65a6ca24ab215199f1e8ae78ff5f7dfe` on main `14b932594537dc40c50b791bd55532667941dc33`. GitHub's [commits API](https://api.github.com/repos/inchang-ing/dd-trace-py/commits/ea97b4a0eedbeb3f90f4227920a8d9dd4250bcfc) verifies its signature as valid. The original unsigned commits are preserved in backup refs and recorded in the new commit's provenance, rather than retained as ancestors of this replacement.

Reported by @chrikrah in #20782.

## Testing

The [isolated Linux validation run](https://github.com/inchang-ing/dd-trace-py/actions/runs/43856923758) checks out the exact candidate and baseline `e09f13e259789da82b1c17fae3866c67bedcdd8c`. It uses official `scripts/run-tests` environments with real locked Anthropic SDKs 0.28.1 and 0.117.0. Each baseline run has four target TTL assertion failures and four passes; it has no setup errors or skips. The imported project sources and installed SDK versions are checked in the test container.

Both locked SDK environments pass all eight TTL regression cases on this exact candidate.

The complete Anthropic suite reports 108 passed and 16 version-guarded skips with SDK 0.28.1, and 124 passed with SDK 0.117.0.

Official Linux lint, release-note presence and Reno lint checks all pass.

The streaming module reports 86% and 89% coverage with branch measurement enabled, respectively.

The newer SDK also passes the existing 1h cache API fixture. The complete suites exercise streamed, non-streamed, synchronous and asynchronous requests and final usage merging. Coverage emits an early-import warning for ddtrace; the target streaming module still has measured coverage.

## Limits and review

Validation covers the two official Python 3.12 Anthropic environments, not the full repository test matrix.

SDK 0.28.1 skips 16 unsupported beta, thinking and 1h API tests by official version guards; the eight new extraction regressions pass on both SDKs.

The required ml-observability team approval remains outstanding. The original PR mergegate must reevaluate the published head; this fork validation does not grant approval or establish merge readiness.

Prepared with OpenAI Codex. No human review of this candidate is claimed.
