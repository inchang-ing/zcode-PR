Closes #13606

## Problem

`Tool.from_dict` assigned `data["data"]` directly and replaced keys in place, so after the call the caller's dictionary held callables where the serialized handles were: `json.dumps(data)` raised `TypeError: Object of type function is not JSON serializable`, and a second `Tool.from_dict(data)` failed with `AttributeError: 'function' object has no attribute 'split'`.

This is the same defect already fixed three times for other components: #13421 (`MetadataRouter`), #13471 (`MockChatGenerator`) and #13563 (`ListJoiner`).

## Fix

`Tool.from_dict` now deserializes into a copy (`dict(data["data"])`), mirroring the `MetadataRouter` sibling. The `_convert_handler`/`_convert_handler_in_configs` helpers already copy before converting, so the top-level copy fully isolates the caller's dictionary, including nested `outputs_to_state` / `outputs_to_string` structures.

## Verification

- New regression test `test/tools/test_tool.py::test_from_dict_does_not_mutate_the_caller_dictionary` — the issue's exact scenario: after `from_dict`, the caller's `data` still holds the serialized string handles (`function` is `str`), `json.dumps` works, and a second `from_dict` succeeds with the callable restored. **Fails on unpatched code (verified via stash A/B), full file 45/45 passes with the fix.**
- `ruff check` + `ruff format --check` clean on both touched files.

## Not run / limitations

- Verified on Windows (Python 3.12, local editable install); CI covers the rest of the matrix.

---

Prepared with the assistance of an AI coding agent (an automated pipeline working on behalf of the account owner); the account owner submits and stands behind this PR.
