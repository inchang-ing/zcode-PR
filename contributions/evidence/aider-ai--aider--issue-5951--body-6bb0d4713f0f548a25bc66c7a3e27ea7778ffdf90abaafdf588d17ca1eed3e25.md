Closes #5951
Closes #5953

## Problem

On legacy Windows consoles (cp1252 codepage), rich's legacy Windows renderer (`legacy_windows_render` → `LegacyWindowsTerm.write_text`) raises `UnicodeEncodeError` for any character the codepage cannot encode — e.g. `U+25BA` (►). `assistant_output`'s `console.print` had no guard, so one unencodable character in the model's reply killed the whole session (the traceback in the issue shows the failure escaping through `io.py:1041` and then again through `_tool_message` during handling).

`_tool_message` in the same file already guards this exact failure mode with an ASCII fallback; `assistant_output` never got the same treatment.

## Fix

Mirror the established in-file pattern from `_tool_message`: wrap the print in `try/except UnicodeEncodeError` and fall back to printing the raw message encoded with `errors="replace"` as plain `Text`. The fallback text is pure ASCII, which every charmap codec encodes, so the fallback itself cannot raise. In pretty mode the fallback degrades to unstyled text — alive but unstyled, matching the existing tool-message behavior.

## Verification

- Two new regression tests in `tests/basic/test_io.py` (`test_assistant_output_unicode_fallback` for the `Text` path, `test_assistant_output_markdown_unicode_fallback` for the `Markdown`/pretty path): they mock `console.print` to raise `UnicodeEncodeError("cp1252", ...)` on the first call exactly as the issue's traceback shows, and assert the fallback re-prints ASCII-replaced text (`"Decision: ? proceed"`). **Both fail on unpatched code (verified via stash A/B), 25/25 pass with the fix.**
- Pinned lint clean on both touched files: `black 23.3.0 --line-length 100 --preview`, `flake8 7.1.0`, `isort 5.12.0` (the repo's pre-commit pins).

## Not run / limitations

- The legacy-Windows render path itself (`legacy_windows_render` → `LegacyWindowsTerm`) only activates on a real legacy console, which CI's Linux runners (and this PR's test suite) do not exercise; the tests target the guard that survives it, and the mocked exceptions match the issues' tracebacks byte-for-byte.
- Remaining `console.print` call sites have the same theoretical exposure; the PR keeps to the two reported paths (`assistant_output`, `tool_output`) to stay atomic.

---

Prepared with the assistance of an AI coding agent (an automated pipeline working on behalf of the account owner); the account owner submits and stands behind this PR.


## Follow-up (db36771)

`--show-repo-map` hits the same exposure through `tool_output` (the repo map's U+22EE continuation marker on cp1252 consoles, issue #5953): the same fallback now guards that site too, with its own regression test.
