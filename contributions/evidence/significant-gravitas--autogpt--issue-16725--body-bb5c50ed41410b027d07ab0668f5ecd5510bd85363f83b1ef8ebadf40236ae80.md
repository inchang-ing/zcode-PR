Fixes #16725

### Why / What / How

An unset profile timezone is stored as `not-set`. Replacing it with UTC in execution contexts overrides the block's configured fallback: Get Current Time configured for Asia/Tokyo returns `+0000` instead of `+0900` when Use user timezone is enabled.

Preserve the sentinel through internal/external direct execution, new and resumed workflow runs, and Copilot block execution. The time-block helper treats it as absent. A configured profile timezone still wins, and disabling Use user timezone still selects the block setting. Direct execution and Copilot retain their UTC normalization for invalid non-sentinel values.

### Changes 🏗️

- Handle the unset sentinel in the shared time-block helper and all five context producers.
- Cover real block output through the external API and Copilot, and context propagation through internal execution, startup and resumption.
- Synchronize with current `dev`, retaining both sides' tests, including the new Get Current Date offset validation.
- Retain the internal API's previous fallback for an unknown stored timezone; the added regression catches the compatibility gap independently of the unset-profile fix.

### Validation

Real Linux / Python 3.12.16, repository-locked Poetry 2.2.1 and dependencies, real project imports, and identical test blobs:

- Current-dev test-only baseline `bcc3c4b`: 6 intended timezone failures, 36 passed, zero errors or skips.
- Review regression baseline `6190687`: 1 intended invalid-profile fallback failure, 41 passed, zero errors or skips.
- Final source `afb077d`: 42 passed, zero failures/errors/skips (exit 0), including the complete time-block file. [Regression/type-check job](https://github.com/inchang-ing/AutoGPT/actions/runs/46857630373/job/143378194837).
- Whole-backend/library lint and Python 3.12 type checks passed. Branch measurement covers six production files; both resolver and Copilot outcomes were recorded. The direct-route ternaries are checked through their parameterized behavior tests.
- Mandatory architecture/block harness on the same final source: 4,467 passed, 84 skipped, zero failures or errors. [Mandatory-test job](https://github.com/inchang-ing/AutoGPT/actions/runs/46855365921/job/143370418182). That earlier job had an extra default-heap Pyright failure; its passing mandatory step is distinct from the successful final lint/type run using the upstream 8GB setting.

The complete backend suite, live deployment, and frontend end-to-end tests are not part of this targeted validation. Official PR CI will run again after publication. Vercel deployment requires external authorization.

### Agents and large language models used

OpenAI Codex with GPT-6 (exact model version: unknown) assisted with investigation, implementation, test design, validation and this description. A separate Codex reviewer using GPT-6.2-sol identified the invalid-profile regression and reviewed its repair. This is automated review, not a personal human-review attestation.

### Checklist 📋

#### For code changes:

- [x] Changes and test plan are described above.
- [x] Observe intended failures on the two test-only baselines before applying the compatibility repair.
- [x] Verify the final targeted tests, mandatory harness and project checks.

#### For frontend changes:

Not applicable; no frontend changes are introduced by this PR.

#### For configuration changes:

No product configuration changes; existing `.env.default` and `docker-compose.yml` settings remain compatible.
