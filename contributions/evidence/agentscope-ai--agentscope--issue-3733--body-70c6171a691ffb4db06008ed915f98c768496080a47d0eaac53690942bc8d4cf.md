Closes #3733

## Problem

A stateful `MCPClient` never observes `notifications/tools/list_changed`:

1. `_create_sdk_client()` builds the MCP SDK client without a `message_handler`, so the notification is delivered into the SDK's own cache eviction and then dropped;
2. `get_tool()` re-resolves the tool list only while `_cached_tools is None`, and nothing ever sets it back to `None` after the first successful listing.

The SDK's response cache already evicts its matching `tools/list` entry when the notification arrives, but `_cached_tools` is a second, AgentScope-side layer on top of it. Net effect, for the whole lifetime of a stateful connection: `get_tool()` serves descriptors from the first listing — new tools raise `ValueError: Tool 'x' not found`, and schema changes keep being advertised with the old shape, so calls validated against the stale schema fail at the server. Reconnect-time invalidation (#2912/#2913) does not cover this trigger: the connection never drops.

## Fix

- `_create_sdk_client()` passes `message_handler=self._on_server_message` to the SDK client;
- `_on_server_message` drops `_cached_tools` when the message is a `ToolListChangedNotification`, so the next `get_tool()` call re-resolves against the live connection — exactly the behavior the issue asks for. Unrelated notifications leave the cache untouched.
- The two existing test fakes gain a backward-compatible `message_handler` kwarg.

## Verification

- New `tests/mcp_client_list_changed_test.py` (2 tests), using the fake-SDK-client approach the issue suggests:
  - `test_list_changed_notification_refreshes_stateful_cache` — control: before the announcement `get_tool("new_tool")` raises `ValueError` no matter how often the server is asked; after delivering `ToolListChangedNotification`, the next `get_tool("new_tool")` succeeds against the second listing. Also asserts the handler is actually wired into the SDK client. **Pre-fix both tests fail** (verified by stashing the source change), post-fix 2/2 pass.
  - `test_unrelated_notification_keeps_stateful_cache` — a `prompts/list_changed` notification does not drop the cached listing.
- `tests/mcp_client_reconnect_test.py` passes with the updated fakes (6/6 locally, though each test is slow on Windows).
- Pinned lint clean on the touched files: `black 23.3.0 --line-length=79`, `flake8 6.1.0 --extend-ignore=E203` (the repo's pre-commit pins).

## Not run / limitations

- Local run is a minimal venv: suites importing optional extras (`fakeredis`, `apscheduler`, …) are not exercised here (149 collection errors from missing optional deps on this machine, pre-existing); the real-socket `mcp_runtime_headers_test.py` suite hangs on this Windows box, so it is left to CI.
- No live MCP server was used; the fake reproduces the two-listing + notification sequence, which is the mechanism under test.

---

Prepared with the assistance of an AI coding agent (an automated pipeline working on behalf of the account owner); the account owner submits and stands behind this PR.
