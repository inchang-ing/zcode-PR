Closes #5304

## Problem

`build_hf_headers(user_agent="")` returns a User-Agent value ending in `"; "`:

    unknown/None; hf_hub/2.5.0.dev0; python/3.12.4; 

httpx → httpcore → h11 rejects a header value with trailing whitespace (`httpx.LocalProtocolError: Illegal header value`), so every request of that `HfApi` session fails. `kernels` 0.17.x passed `user_agent=""` whenever `HF_HUB_DISABLE_TELEMETRY=1` was set, which is how this surfaced in transformers (`attn_implementation="kernels-community/flash-attn2"`). `kernels` fixed its side in 0.18.0, but the header builder still emits the illegal value for any other caller that passes an empty string.

An empty `user_agent` dict has the same failure mode through the same call site (`"; ".join([])` is `""`).

## Fix

Skip empty entries at the two append points in `_http_user_agent`:

- `user_agent=""` (and any blank string) is ignored;
- an empty `user_agent` dict is ignored;
- a non-blank string is `.strip()`ed before appending — h11 would reject leading/trailing whitespace anyway, and `_deduplicate_user_agent` already normalizes per-segment whitespace, so the final value is unchanged for every input that used to work.

## Verification

- Offline end-to-end on the issue's exact failure path (h11 is the validator httpcore uses at send time):
  - pre-fix: `h11.LocalProtocolError: Illegal header value b'unknown/None; hf_hub/2.5.0.dev0; python/3.12.4; '`
  - post-fix: the request builds cleanly.
- `tests/test_utils_headers.py`: three new regression tests (empty string / blank string / empty dict) — all three fail on unpatched code (verified via stash A/B), and the full file passes 21/21 with the fix.
- `ruff check` and `ruff format --check` are clean on the two touched files.

## Not run / limitations

- No live Hub request was made: the illegal value is rejected before anything reaches the wire, and the h11 send-path validation above is the same validator httpx uses.
- Hub-side hardening only; the `kernels`/`transformers` sides are already fixed upstream.

---

Prepared with the assistance of an AI coding agent (an automated pipeline working on behalf of the account owner); the account owner submits and stands behind this PR.
