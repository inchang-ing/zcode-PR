Refs #3753

When the wakeup signal subscription ends or raises after startup, its only drain loop exits and subsequent durable triggers remain queued. Retry the subscription with capped exponential backoff, resetting the delay after a successful SUBSCRIBE. Reset serving state before every entry so startup failures still abort when a dispatcher is reused. Cancellation still stops the listener and its retries.

Merged current main (`2fb8607`) and retained its startup error propagation and client-tool capability handling. No public API or dependency change.

Validation on Windows, CPython 3.12.4, using the real checkout sources and project dependencies:

- The four resubscription regressions on baseline `31e511d` produce 3 failed, 1 passed: clean completion, connection failure and retry/backoff behavior fail; the startup guard remains passing.
- Reuse regressions on test-only commit `54535b4` produce 2 failed, 5 passed: a second subscription ending or raising after readiness incorrectly lets entry succeed. A healthy second entry remains able to dispatch a wakeup.
- At `6f9c531`, the wakeup dispatcher, chat input queue, chat run context, in-memory bus and service bus suites produce 203 passed, 56 subtests passed. Branch coverage was collected; all added listener retry paths execute.
- Pinned Black 23.3.0, Flake8 6.1.0, mypy 1.7.0 and Pylint 3.0.2 checks on the two changed files pass with the repository hook arguments.

Limitations: The full suite was not run; full collection stops with 12 missing-optional-dependency errors. No live Redis broker, Linux run or complete pre-commit hook run was validated locally. A subscription that remains open forever without yielding or raising is outside this patch; it does not add an independent periodic drain. The three GitHub workflows on the existing head require maintainer approval (`action_required`), so CI is not green.

AI assistance: OpenAI Codex performed the investigation, merge resolution, regression tests, local checks and this description. No human review is asserted by these automated checks.
