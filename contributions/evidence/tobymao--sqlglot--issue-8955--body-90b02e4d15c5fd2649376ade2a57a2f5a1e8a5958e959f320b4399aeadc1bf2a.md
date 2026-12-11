Fixes #8955.

Nested `INITCAP` (for example `INITCAP(INITCAP(x))`) raises `ParseError` when generating DuckDB SQL, from any source dialect. Single-layer `INITCAP(x)`, `INITCAP(LOWER(x))` and `UPPER(INITCAP(x))` all work.

`_build_capitalization_sql` builds its `CASE` expression through `exp.case().when(...).else_(...)`. Those builders pass the string arguments to `maybe_parse`, which re-parses them with the default dialect. For a nested call, `value_to_split` is already the DuckDB SQL generated for the inner call: it contains a `LAMBDA seg, idx : ...` expression and escaped delimiter literals that the default parser cannot read, so generation aborts at `Expecting )`.

The fix parses those fragments with `dialect="duckdb"` (the dialect being generated) and spells the concat and lambda fragments in the form DuckDB already emits. Single-layer output is byte-for-byte unchanged in both normal and pretty mode; nested output is now valid DuckDB SQL that can be parsed back.

Verification (Windows, Python 3.13.14, pure-Python checkout):

- The new nested-INITCAP regression test passes for all 9 subtests (default, postgres, snowflake, bigquery, duckdb, plus deeper nesting shapes); before the source change all 9 errored with `ParseError`.
- `tests.dialects.test_dialect` and `tests.dialects.test_duckdb` pass (177 tests).
- The full unit suite (`SKIP_INTEGRATION=1 python -m unittest`) passes: 1599 tests, 60 skipped.
- Ruff check and format (repo config) are clean on both touched files.

The regression test also asserts that the single-layer rewrite is embedded verbatim in the nested rewrite, and that each generated result re-parses under the `duckdb` dialect.

Limitations: Verification is by generation + re-parsing the emitted SQL with the DuckDB dialect; no live DuckDB engine was used to execute the query. Integration tests (which require external services) were not run locally.

This PR was produced with AI assistance (WorkBuddy / Tencent Hunyuan Hy).
