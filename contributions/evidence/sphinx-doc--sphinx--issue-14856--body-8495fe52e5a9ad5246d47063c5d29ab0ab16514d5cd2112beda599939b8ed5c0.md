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

## AI participation
This change was authored with AI assistance. Verification commands and their
outcomes are reported above; no human review is claimed.
