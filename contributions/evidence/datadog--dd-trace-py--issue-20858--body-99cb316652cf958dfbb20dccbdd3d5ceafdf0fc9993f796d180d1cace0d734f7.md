Fixes #20858.

Root cause: `context_with_data("asgi.request", ...)` in `contrib/internal/asgi/middleware.py` took no explicit parent, so it used `_CURRENT_CONTEXT.get()`. On a keep-alive connection that can still be the previous request's already-exited context (asyncio re-registers the socket reader with `copy_context()` of the request task). `ExecutionContext._parent` is a strong reference that is never cleared, so the chain never broke and every earlier request's span, scope and headers stayed reachable for the life of the connection.

Change: added `core.nearest_active_context()`, which walks past contexts that have already exited (`_token is None`) to the closest live ancestor, and pass it as the parent for top-level `asgi.request` contexts. A live parent is returned unchanged, so sub-app/mounted requests keep their current behavior.

Regression test `test_asgi_request_does_not_chain_to_previous_request_context` runs 5 requests in contexts copied inside the previous request. Chain depth goes from `[1, 2, 3, 4, 5]` to `[1, 1, 1, 1, 1]`, and earlier requests' payloads become collectable.

## Signing and validation

The three commits were signed for MergeGate. The signed head `89210c34e95c` has the same Git tree as `65b5d0dacc38`. Each commit keeps its author, message, and file contents.

The Linux validation run used the official ASGI suite with Python 3.12 and asgiref 3.9.1. With the same regression test applied to the original base, request-context depths were `[1, 2, 3, 4, 5]` and the test failed at the expected assertion. The signed candidate passed the request-context regression in the same locked environment. The ASGI suite command exited 0. Its JUnit report contains 270 distinct cases, including two snapshot mismatches that the runner marked xfail. [Run details](https://github.com/inchang-ing/dd-trace-py/actions/runs/46893000274)

A follow-up used strict snapshot validation (`SNAPSHOT_CI=1`) with separate clean test-agent containers for the baseline and signed head. Both revisions reproduced the same two snapshot mismatches in focused and full ASGI runs. The test agent received eight request traces for each one-trace reference. The only changed outcome among the 270 full-suite JUnit cases was the keep-alive regression, which failed on the baseline and passed on the signed head. [Strict comparison](https://github.com/inchang-ing/dd-trace-py/actions/runs/46902705827)

The first fork run used local snapshot mode. Its workflow reported failure because the result checker expected the bare test name, while pytest appended the Python version. The runs cover one locked Linux ASGI environment with Python 3.12. Datadog’s internal GitLab workflow and other dependency combinations require separate validation. OpenAI Codex prepared the signing update and validation.
