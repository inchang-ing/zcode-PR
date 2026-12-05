Closes #5944

## Problem

litellm added new exception types (`CallerCredentialAuthenticationError` among them), and every aider invocation now dies at startup with:

    ValueError: CallerCredentialAuthenticationError is in litellm but not in aider's exceptions list

`LiteLLMExceptions._load` already takes a `strict` parameter, but never reads it — the completeness check raises unconditionally, on the user-facing startup path (`aider/coders/base_coder.py`, `aider/models.py`), for every user, the moment litellm ships an exception that is not in aider's list.

## Fix

- Honor the existing `strict` parameter: `strict=True` keeps the loud `ValueError` as the development/CI drift check; the default lenient path now emits a `UserWarning` and moves on.
- Deliberately **not** registering unknown errors into `exceptions`: `dir(litellm)` also surfaces re-exported third-party errors (with litellm 1.108.0 that includes pydantic's `ValidationError` and `zoneinfo`'s `ZoneInfoNotFoundError`), and widening `exceptions_tuple()` would start catching those inside the send loops and mask unrelated bugs. Unmapped litellm errors keep flowing through the existing unmapped path in `get_ex_info` (`ExInfo(None, None, None)`).
- Mapping the 8 currently-unmapped litellm errors (retry semantics per name) is a maintainer classification call, so I left the `EXCEPTIONS` list untouched — this PR is the mechanism fix.

## Verification

- Pre-fix with litellm 1.108.0, constructing `LiteLLMExceptions()` reproduces exactly the issue's failure: `ValueError: CallerCredentialAuthenticationError is in litellm but not in aider's exceptions list`.
- Post-fix the same construction succeeds (warns once per unmapped name) and `tests/basic/test_exceptions.py` passes 9/9, including two new tests:
  - `test_new_litellm_error_does_not_break_startup` — a monkeypatched brand-new litellm error warns but does not crash construction and stays out of the catch tuple. Verified to fail on the unpatched code by stashing the fix and re-running.
  - `test_strict_load_still_enforces_mapping` — `strict=True` still raises `ValueError` for unmapped names.
- `black 23.3.0 --line-length 100 --preview`, `flake8 7.1.0` and `isort 5.12.0` (the repo's pre-commit pins) are all clean on the two touched files.

---

Prepared with the assistance of an AI coding agent (an automated pipeline working on behalf of the account owner); the account owner submits and stands behind this PR.
