Fixes #1712.

## Problem

`QdrantClient(url="qdrant:6333")` raised `ValueError: Unknown scheme: qdrant`. A hostname with no dot followed by a port is the usual Docker Compose service address, and urllib3 parses it as scheme `qdrant` with path `6333`. Only the literal `localhost` was special-cased (by prefixing `//`); every other bare host hit the unknown-scheme check. `AsyncQdrantClient` had the same gap.

## Fix

Both `QdrantRemote` and `AsyncQdrantRemote` now prefix `//` whenever `url` has no `://` and does not already start with `/`. That makes any bare `host[:port]` parse as the authority, while leaving explicit `http://` / `https://` URLs and path-style values untouched.

## Verification

- Reproduced before the change: `localhost:6333` and `qdrant.internal:6333` resolved, `qdrant:6333` raised `ValueError: Unknown scheme: qdrant` (sync and async).
- After the change all three resolve to the expected `http://...` URIs in both clients; `http://` and `https://` URLs, dotted hosts and `127.0.0.1` are unchanged, and `host="http://..."` is still rejected.
- Added regression tests for both clients. Withdrawal check: reverting the two source edits makes both new tests fail (`Unknown scheme: qdrant`); restoring them makes both pass (2 failed -> 2 passed).
- `ruff` (repo pin 0.4.3) reports no new findings in the changed lines; AST parse is clean on all four files.
- Environment note: the full `tests/test_qdrant_client.py` run has pre-existing Windows-local failures (sandbox sqlite `.lock` and tests needing a live Qdrant/gRPC server); a representative failing case also fails on the unmodified base, so those are unrelated to this change.

## Checklist

- [x] Branch created from `dev`, as the PR template requires.
- [x] Regression tests added for both sync and async clients.
- [x] Tests run locally; withdrawal/recovery evidence recorded above.
