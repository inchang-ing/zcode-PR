Fixes #16725

### Why / What / How

When a profile timezone is `not-set`, Get Current Time should use its configured block timezone. Converting that sentinel to UTC while building the execution context overrides the block setting: a block configured for Asia/Tokyo returns `+0000` instead of `+0900` when Use user timezone is enabled.

Preserve `not-set` through internal and external direct execution, new and resumed workflow execution, and Copilot block execution. The shared time-block helper treats it as unset and selects the block timezone. A configured profile timezone still wins; disabling Use user timezone selects the block setting. External and Copilot execution retain their existing UTC fallback for missing or invalid profile values.

### Changes 🏗️

- Preserve the unset sentinel at context producers and handle it in the shared time-block timezone helper.
- Cover real time-block output through the external API and Copilot executor, including configured, explicit UTC, invalid, missing and opt-out cases.
- Check context propagation through internal direct execution, new runs and review resumption, retaining configured-timezone assertions.
- No configuration changes; scheduler timezone normalization keeps its existing behavior.

### Validation

Linux / Python 3.12, using the project's locked Poetry dependencies and real backend imports:

- Test-only baseline `dbfe175`: 3 intended assertion failures, 14 passed, zero errors or skips. The failures exercise the unset profile through external execution, review resumption and Copilot execution. [Baseline job](https://github.com/inchang-ing/AutoGPT/actions/runs/43849875872/job/133239365074).
- The same 17 regression cases passed on final source `623b2ca` (17 passed, exit 0). [Final regression job](https://github.com/inchang-ing/AutoGPT/actions/runs/43864500643/job/133289456789).
- The complete time-block suite and those 17 regressions passed together (35 passed, exit 0). [Related-suite job](https://github.com/inchang-ing/AutoGPT/actions/runs/43864500643/job/133289457109).
- Mandatory architecture and block harness tests passed on the same final source: 4,175 passed, 84 skipped, zero failures or errors, with real ClamAV. The completed test step is verified from its JUnit report; the subsequent six-file step stalled, so the overall job is not a success. [Mandatory-test job](https://github.com/inchang-ing/AutoGPT/actions/runs/43857314218/job/133264787286).

The complete six-file run stalls at the existing `test_prepare_block_missing_credentials` on the original PR, test-only and final sources. All three bounded runs fail rather than being marked green. [Three-source comparison](https://github.com/inchang-ing/AutoGPT/actions/runs/43862152493). This PR does not modify that test or its fixtures.

Coverage reporting is unverified. An all-backend coverage attempt did not finish within its bound; a separate six-module coverage attempt failed before collection with NumPy's `cannot load module more than once per process` ImportError. No measured branch-coverage percentage is claimed. The successful 17/35-case commands run without coverage and retain their JUnit reports. isort and Black checks pass; Ruff reports the same 46 diagnostics on the original, test-only and final sources, with no new diagnostics.

The official remainder-shard failure in `test_roster_routines_are_declared` also occurs on the exact PR base `83f6ce5` under the same backend workflow and runner image. [Base job](https://github.com/Significant-Gravitas/AutoGPT/actions/runs/42842561731/job/129921330029), [original PR job](https://github.com/Significant-Gravitas/AutoGPT/actions/runs/42881199630/job/130057610711). Vercel authorization remains external to this change.

Live deployment and a complete backend-suite pass have not been verified. Windows route-test collection stops at the existing POSIX-only `os.O_DIRECTORY` import; that attempt is an environment error.

### Agents and large language models used

OpenAI Codex with GPT-6 (exact model ID/version: unknown) assisted with investigation, implementation, regression tests, verification and this description. CodeRabbit supplied automated review feedback. Automated review is not represented as personal human review.

### Checklist 📋

#### For code changes:

- [x] I have clearly listed my changes in the PR description.
- [x] I have made a test plan.
- [ ] I have tested my changes according to the complete test plan:
  - [x] Run the 17 regression cases on the test-only baseline and inspect the three intended failures.
  - [x] Run the mandatory architecture and block harness on the final source with real ClamAV.
  - [x] Verify the same 17 regression cases and complete time-block suite on the final source.
  - [x] Compare all six files on the original, test-only and final sources; disclose the common blocked test.
  - [ ] Obtain measured branch-coverage reports; the coverage attempts did not complete successfully.

#### For frontend changes:

Not applicable; no frontend files change.

#### For configuration changes:

No product configuration changes. Existing `.env.default` and `docker-compose.yml` settings remain compatible.
