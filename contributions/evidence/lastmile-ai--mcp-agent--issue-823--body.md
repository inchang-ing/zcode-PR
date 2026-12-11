## Problem

`TokenCounter.watch()` detects async callbacks with `asyncio.iscoroutinefunction(callback)`. That check is false for an observer object implementing `async def __call__`, so the object is routed through the synchronous executor and its returned coroutine is never awaited. The observer never runs and CPython reports "coroutine was never awaited". Registering the bound `observer.__call__` works, which makes the failure easy to miss.

## Fix

Treat a callable object whose `__call__` is a coroutine function as an async callback in `watch()`, so it is scheduled on the running event loop just like a coroutine function. Sync callbacks and bound async methods keep their existing paths.

## Verification

- Added `test_watch_async_callable_object` to `tests/tracing/test_token_counter.py`, parametrized over the bound method and the callable object.
- With the fix reverted: 1 failed / 1 passed — the object case times out and emits the unawaited-coroutine warning.
- With the fix: 2 passed. `tests/tracing` plus the token manager and verifier suites: 70 passed, 1 unrelated pre-existing failure (`_DummyLLM` missing the abstract `generate_stream`, reproduced on unmodified main).
- `ruff check` on both touched files reports no new findings versus the unmodified baseline.

Fixes #823

AI-assisted implementation and verification.
