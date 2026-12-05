Closes run-llama/llama_index#23971

## Problem

A multi-parameter fan-in step (`join(first: LeftDone, second: RightDone)`) that is only reachable through a `@catch_error` handler is rejected by validation:

    WorkflowValidationError: Step 'join' joins event parameters that are never produced at a common stream level: 'first' (LeftDone) is produced at no level; ...

while the identical workflow runs correctly with `disable_validation=True` — so the validation is wrong, not the workflow.

`_validate_multi_slot_levels` seeds the top level with `StartEvent` plus accepted `HumanResponseEvent` subclasses only. It never counts `StepFailedEvent`, which the runtime delivers to `@catch_error` handlers without any step producing it (and which `_validate_event_connectivity` in the same file already treats as a boundary input, alongside `InputRequiredEvent`/`HumanResponseEvent`/`StopEvent`). Everything a handler produces — and everything downstream of it — is therefore "produced at no level".

## Fix

Count accepted `StepFailedEvent` subclasses among the top-level external seeds in `_validate_multi_slot_levels`, mirroring the `HumanResponseEvent` handling:

```python
if isinstance(event_type, type)
and (
    issubclass(event_type, HumanResponseEvent)
    or issubclass(event_type, StepFailedEvent)
)
```

## Verification

- The issue's exact scenario (begin raises → `@catch_error` handler fans out → two workers → multi-slot join): before the fix, validation raises `WorkflowValidationError` with the issue's message verbatim while `disable_validation=True` returns the right result; after the fix, all four combinations (Direct/Recovered × validation on/off) run and return `3`.
- Two regression tests in `tests/test_collect_algebra.py` (validation accepts the shape; the workflow actually runs end to end): **both fail on unpatched code (verified via `git checkout origin/main --` A/B), full file 31/31 passes with the fix.**
- `ruff check` + `ruff format --check` clean on both touched files.

## Not run / limitations

- Verified with a local editable install of `llama-index-workflows` (Python 3.12, Windows); the package's full matrix runs in CI.

---

Prepared with the assistance of an AI coding agent (an automated pipeline working on behalf of the account owner); the account owner submits and stands behind this PR.
