Closes #6309

## Problem

The top-level help — branded from the harness `HELP` text — advertises `browser-use doctor --json [--require-existing-daemon]`, but `_run_browser_harness()`'s allowlist only let bare `--fix-snap` through:

    usage: browser-use doctor [--fix-snap]        (stderr, exit 2)

Both advertised forms died in argument validation before the health check ever ran. The harness's own `doctor --json --require-existing-daemon` works in the same environment (isolated dirs, no browser started): valid JSON, exit 1 for the legitimately-unhealthy case.

## Fix

`_run_browser_harness()` now forwards the harness-supported doctor flags:

- `--json` and `--require-existing-daemon` are accepted in any combination and passed through to the harness;
- unknown flags still exit 2, with the branded usage line;
- the usage line now prints the real flag set (`[--fix-snap] [--json] [--require-existing-daemon]`) instead of the restricted one.

## Verification

- Issue's exact scenario, fresh venv (editable main + harness 0.1.13), isolated `BH_HOME`/`BH_RUNTIME_DIR`, telemetry off:
  - pre-fix: `doctor --json --require-existing-daemon` → stderr `usage: browser-use doctor [--fix-snap]`, exit 2 (verbatim as reported);
  - post-fix: JSON report (`healthy: false`, `require_existing_daemon: true`, `daemon.alive: false`), exit 1 — no browser or daemon started.
- `tests/ci/test_browser_use_cli.py`: two new subprocess-level regression tests (`doctor --json --require-existing-daemon` reaches the JSON reporter and returns 1; `doctor --bogus` still exits 2 with the branded usage) plus the updated `--help` expectation. With `-o addopts=""`: **pre-fix 3 failed / post-fix 6 passed** (A/B by stashing the source change).
- Pinned lint clean on both touched files: `ruff==0.14.14` check + format (tab indent, single quotes).

## Not run / limitations

- No browser/daemon interaction was exercised beyond the require-existing-daemon path, which by design starts nothing; the fix is argument plumbing only.
- Verified on Windows (CPython 3.12) against the same byte-identical `cli.py` as the published wheel and default branch; CI covers the rest of the matrix.

---

Prepared with the assistance of an AI coding agent (an automated pipeline working on behalf of the account owner); the account owner submits and stands behind this PR.
