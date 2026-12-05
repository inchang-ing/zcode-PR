Fix `Callable[..., T]` rendered as `Callable[[...], T]`

`stringify_annotation()` and `restify()` always formatted a Callable parameter
list inside an extra pair of brackets. For the ellipsis form the parameter list
is a bare `Ellipsis`, so `Callable[..., int]` was rendered as
`Callable[[...], int]` - a callable taking a single `Ellipsis`-typed argument,
which is not valid Python. The concrete and empty forms are unaffected.

## Changes
- In both `sphinx.util.typing.stringify_annotation()` and `restify()`, detect
  the two-argument shape whose first argument is `Ellipsis` and emit the bare
  ellipsis form: `Callable[..., T]`.
- Updated the two existing Callable tests to expect the correct output for
  both `typing.Callable` and `collections.abc.Callable` across all four
  stringify modes and restification.
- Added a `CHANGES.rst` bullet under 9.3.0 "Bugs fixed".

## Verification
- Regression red/green on the exact tests: with the old code and the corrected
  assertions, `test_stringify_type_hints_Callable` and
  `test_restify_type_hints_Callable` fail (`2 failed, 32 passed`); after the
  fix the whole module passes (`34 passed`).
- `tests/test_util/` full directory: `229 passed, 1 skipped, 1 xfailed`.
- Repro from the issue now returns `~collections.abc.Callable[..., int]` and
  `~typing.Callable[..., int]`; concrete (`Callable[[int], str]`) and empty
  (`Callable[[], int]`) forms render unchanged.

Closes #14856.

## Current CI evidence

For unchanged head `e1cb0059`, Windows, macOS, style and type checks pass; 19 jobs remain red. The logs show 15 jobs with Graphviz's `neato` engine unavailable, three Python 3.16 setup failures before tests, and a missing OpenSSL symbol in the LaTeX container. One Graphviz job also has a link-check timeout.

A separate [Linux diagnostic run](https://github.com/inchang-ing/sphinx/actions/runs/46893596345) compared the original CI merge `46e01cf5` with its exact base `035a07c3` in one shared environment: both passed the 34 typing tests and failed the same Graphviz test. That 35-case comparison does not verify the full matrix, Python setup, LaTeX or link checks; CI is still not green.

## AI participation
This change was authored with AI assistance. Verification commands and their
outcomes are reported above; no human review is claimed.
CI evidence audit and description update: OpenAI Codex.
