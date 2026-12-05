Refs #3753

When the wakeup signal subscription ends or raises after startup, its only drain loop exits and subsequent durable triggers remain queued. Retry the subscription with capped exponential backoff, resetting the delay after a successful SUBSCRIBE. Startup failures still abort entry, and cancellation still stops the listener and its retries.

Merged current main (`2fb8607`) and retained its startup error propagation and client-tool capability handling. No public API or dependency change.

Validation on Windows, CPython 3.12.4, using the real checkout sources and project dependencies:

- The four resubscription regressions on baseline `31e511d` produce 3 failed, 1 passed: clean completion, connection failure and retry/backoff behavior fail; the startup guard remains passing.
- At `65e72fa`, the wakeup dispatcher, chat input queue, chat run context, in-memory bus and service bus suites produce 200 passed, 56 subtests passed. Branch coverage was collected; all added listener retry paths execute.
- Pinned Black 23.3.0, Flake8 6.1.0, mypy 1.7.0 and Pylint 3.0.2 checks on the two changed files pass with the repository hook arguments.

Limitations: The full suite was not run; full collection stops with 12 missing-optional-dependency errors. No live Redis broker, Linux run or complete pre-commit hook run was validated locally. A subscription that remains open forever without yielding or raising is outside this patch; it does not add an independent periodic drain. The three GitHub workflows on the existing head require maintainer approval (`action_required`), so CI is not green.

AI assistance: OpenAI Codex performed the investigation, merge resolution, additional regression test, local checks and this description. No human review is asserted by these automated checks.
