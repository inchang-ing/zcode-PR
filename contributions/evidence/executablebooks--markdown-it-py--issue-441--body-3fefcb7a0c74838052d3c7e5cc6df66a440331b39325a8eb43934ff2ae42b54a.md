Fixes #441.

A plugin rule that reports a match without advancing `state.line` or `state.pos` can leave parsing stuck. This change raises `RuntimeError` in block parsing, inline tokenization, and inline `skipToken` when such a rule leaves the position unchanged.

The four tests cover those three guards and a normal rendering example. Rechecked at `725add3817a6a7cb36a06413191889ad6a4cb05a` on Windows with Python 3.13.14 and pytest 9.1.1: **4 passed**. Against the parent revision with the same tests, the block and inline parsing cases timed out after 10 seconds, and the `skipToken` case failed because no exception was raised.

This recheck covers the focused tests only; the full suite, lint, type checks, and coverage were not rerun. The environment lacks pytest-timeout, so each test ran in a child process with an external 10-second limit; pytest reported the unknown `timeout` configuration warning.

AI assistance: the original change was prepared with WorkBuddy. Codex corrected this PR description and reran the focused verification; this update changes no code.
