## Problem

`QdrantClient(verify=...)` (custom CA path or `verify=False`) is honored by the regular database requests, but the background client-server compatibility check does not inherit it. `get_server_version()` in `qdrant_client/common/version_check.py` calls `httpx.get()` without a `verify` argument, so the version probe falls back to the default trust store, fails the TLS handshake against a private CA / self-signed server, and the swallowed `httpx.ConnectError` surfaces as a misleading `UserWarning: Failed to obtain server version. Unable to check client-server compatibility.` even though the connection itself is valid (reported in #1693).

## Fix

Thread the `verify` value from the constructor's httpx kwargs down to the version probe, as proposed in the issue:

- `get_server_version()` now accepts `verify` and forwards it to `httpx.get()` (default `True`, matching httpx behavior).
- `QdrantRemote._check_compatibility()` and `AsyncQdrantRemote._check_compatibility()` accept `verify` and pass it through.
- Both constructors now hand `self._rest_args.get("verify", True)` to the compatibility-check thread, so the version probe uses the same TLS settings as the rest of the client.

## Verification

- `python -m pytest tests/test_common.py -q`: 7 new regression tests fail on the base commit (`7 failed, 23 passed`, exit 1) and all 30 tests pass on the final commit (`30 passed`, exit 0). The new tests cover verify forwarding at the `get_server_version` level (custom CA path, `False`, `True`, default), both `_check_compatibility` implementations, and the constructor-to-version-check wiring.
- `mypy` (repository `mypy.ini`) reports no issues in the three changed source files; `ruff format --line-length=99 --check` passes on all four changed files.

Limitation: only the `verify` setting is forwarded to the version probe (per the issue's proposed solution); other httpx TLS options such as `cert` are still not passed. The TLS handshake against a live private-CA server was not reproduced locally; verification is unit-level on Windows and the upstream CI matrix covers the full suite.

AI disclosure: this patch was drafted and tested with AI assistance (WorkBuddy agent); tests were executed as reported above and no human review is claimed.

Fixes #1693
