### Related Issues

- fixes #13701

### Proposed Changes:

`PipelineStreamHandle.aclose()` cancelled the pipeline task and then awaited `asyncio.wait_for()` inside `contextlib.suppress(BaseException)`. That scope suppresses not only failures from the pipeline task, but also cancellation of the *task calling* `aclose()`. As a result a request whose deadline expired while it was awaiting cleanup kept executing and returned normally instead of raising `TimeoutError`.

`aclose()` now uses `asyncio.wait()` for the bounded cleanup wait. `asyncio.wait()` does not raise exceptions from the pipeline task, so cleanup failures stay suppressed during cleanup and are still surfaced later by `result` (the exception is retrieved explicitly to avoid an unretrieved-task warning). Cancellation of the caller is no longer caught and propagates, so `asyncio.timeout()` and task cancellation behave normally. If the task is still pending when the cleanup bound expires, a second cancel is issued, matching the previous `wait_for()` timeout behaviour. The now-unused `contextlib` import is removed.

Only `aclose()` is changed. A separate in-flight change to `stream()` moves end-of-stream delivery to a done callback; that is a different region of the same file.

Two regression tests are added to `test/core/pipeline/test_async_pipeline_stream.py`: one cancels the task calling `aclose()` directly, and one reproduces the expired-deadline scenario through the public `Pipeline.stream()` API.

### How did you test it?

All commands were run through Hatch, as required by `AGENTS.md`, against an editable checkout of the current default branch on Windows / Python 3.13:

- Both new regression tests **fail on the unpatched code** (`DID NOT RAISE asyncio.CancelledError` / `DID NOT RAISE TimeoutError`) and **pass with the fix**. Fail→pass A/B was done as two separate commits, with the regression test committed before the fix.
- `hatch run python -m pytest test/core/pipeline/test_async_pipeline_stream.py -q`: **22 passed** (20 existing + 2 new).
- `hatch run python -m pytest test/core/pipeline/test_async_pipeline.py test/core/pipeline/test_pipeline.py test/core/pipeline/test_pipeline_lifecycle.py -q`: **61 passed**.
- Full `test/core/pipeline/` directory: **605 passed, 9 failed, 4 skipped**. The same directory on a pristine unpatched checkout of the default branch produces the **same 9 failures** (optional converter/graph dependencies missing from the lightweight Hatch environment); comparing the sorted failure sets gives **no new failures** introduced by this change.
- The reproduction script from the issue changes from `Request returned normally` to `Request raised TimeoutError`.
- `hatch run fmt-check` on both touched Python files: clean.
- `ast.parse` on the modified module: clean.

### Notes for the reviewer

The full Hatch `test` environment (which pulls in torch/transformers and the optional converters) was not created locally; a lightweight Hatch `default` environment with pytest, pytest-asyncio, pytest-bdd and pandas was used instead. CI covers the rest of the matrix. The 9 environmental failures above are therefore not claimed as passing here.

A release note is included under `releasenotes/notes/`, and both code commits carry a DCO sign-off.

### Checklist

- [x] I have read the contributors guidelines and the code of conduct.
- [x] I have added a regression test.
- [x] I've used a conventional commit type for the PR title (`fix:`).
- [x] I have added a release note file.
- [x] Ran the repository's format check on the changed files.

This PR was fully generated with an AI assistant. The validation above was run locally with the repository's Hatch environment; no human review is claimed.
