### Related Issues

- Fixes #13701

### Proposed Changes

An application deadline could expire while awaiting `PipelineStreamHandle.aclose()` and the request would still continue. `aclose()` now propagates caller cancellation and bounds the time it spends waiting for pipeline cleanup.

The cleanup deadline still triggers a second cancellation if the caller has already left. A task completion callback clears the deadline timer and retrieves late cleanup failures. `result` still raises the original failure.

### How did you test it?

- The same three regression cases failed on the test-only commit and passed after the fix. They cover a request deadline expiring during cleanup and a late cleanup failure after either caller cancellation or cleanup timeout.
- The pipeline unit suite passed all 465 selected tests. Coverage exercised all statements and branches in `aclose()` and its cleanup callback.
- Hatch's format and lint checks passed for both changed Python files.

### Notes for the reviewer

The local run selected unit tests on Windows with Python 3.13.14 and a frozen Hatch environment. Integration tests and the remaining platform and Python matrix are pending CI.

This PR was fully generated with AI assistance. OpenAI Codex (GPT-6.2-sol) prepared and tested this follow-up, and a separate Codex agent reviewed the implementation. The late-failure regression builds on its-amann’s reproduction.

### Checklist

- [x] Added regression tests and updated the `aclose()` docstring.
- [x] Used the `fix:` title prefix and included a release note.
- [x] Ran the format and lint checks on the changed Python files.
