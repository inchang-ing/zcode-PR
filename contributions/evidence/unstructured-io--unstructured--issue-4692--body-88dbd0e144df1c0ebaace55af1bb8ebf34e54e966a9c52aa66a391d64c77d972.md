Thanks for the detailed review — I worked through all four points and pushed a follow-up commit to this branch.

1. **Stale `vmerge_origins` across a column gap** — confirmed and fixed. I reproduced the case you described (merged `OLD`, a row with `gridBefore=1`, then an orphan `continue` carrying `CURRENT`); the HTML did emit `OLD` again and dropped `CURRENT`. The origin map is now pruned after each row to only the columns that row actually covered, so an orphan `continue` no longer resolves to an origin several rows up. Added a leading-gap regression test.

2. **Nonpositive cell spans bypassing the budget** — confirmed and fixed. `_row_grid_width()` charged `max(gridSpan, 0)` while the iterator expanded `max(gridSpan, 1)`, so a `gridSpan=0`/negative cell produced one grid position while consuming none of `DOCX_TABLE_MAX_CELLS`. Both now normalize cell spans to `>=1` (leading/trailing omissions still use `max(count, 0)`). Added boundary tests for `gridSpan=0` and a negative span.

3. **Orphan-continuation recovery contract** — decided to keep this consistent with the plain-text and emphasis walkers, which skip every `vMerge="continue"` tc. An orphan `continue` (no origin in the row immediately above) now emits an empty grid position rather than its own text, so its text does not appear in `text_as_html` while being absent from plain text. The gap regression test asserts this explicitly (the orphan cell is empty, and the stale origin is gone).

4. **Long-merge assertion** — strengthened. The test now extracts the ordered `<td>` values and compares the full list against `side-0..side-1499`, so `side-1` can no longer be satisfied by `side-10`.

Verification: the two new regression tests fail on the previous head (2 failed) and pass after the fix (2 passed); full `test_docx.py` is 221 passed; ruff 0.15.10 `format --check` and `check` are clean. The commit is DCO signed-off and AI assistance is disclosed in its message.
