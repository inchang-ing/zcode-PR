# Aider console encoding recovery implementation plan

> **For agentic workers:** Use executing-plans to implement this single task inline. Request an independent review after verification.

**Goal:** Keep InputOutput usable after a genuine terminal encoding failure, including Rich's legacy Windows renderer.

**Architecture:** Catch UnicodeEncodeError at the character stream write boundary, before it propagates into Rich and leaves failed segments buffered. Resolve the current stdout dynamically, preserving redirection and unwrapping Rich's stdout proxy. Replace only the failed write with ASCII-safe text; retain original messages and history.

**Tech Stack:** Python 3.12.4, pinned Rich 14.3.3, existing Aider dependencies; no added dependency.

**Spec:** Existing #5951/#5953 reports, plus the actual failed native-console measurements under work/mail-pr-20261203-t/aider5952/native-results-v2. Current public head db36771be8d7df48df5c4cf915d78a23b63198a6 still fails: its second console.print replays Rich's failed segments.

## Global constraints

- Modify only aider/io.py and tests/basic/test_io.py for the upstream PR.
- Preserve public signatures, original message/history content, successful Unicode output and ordinary stdout redirection.
- Do not clear or mutate Rich's private segment buffer, change process encodings, or mask non-encoding exceptions.
- Cover owned InputOutput consoles; the separate streaming Markdown renderer is outside the reported path.
- Publish incrementally to the existing verified branch without force push, after the contribution evidence gate.

## Review focus

- A second normal print after replacement must not replay the rejected message.
- Encodable accents and UTF-8 output must remain intact.
- Rich FileProxy/Live stdout redirection must not bypass the writer or recurse.
- An OSError from the stream must still propagate.
- A failed terminal write must not replace Unicode in chat history.

## Task 1: Fix output recovery at the real write boundary

**Files:** aider/io.py owns console construction and the three output paths; tests/basic/test_io.py owns real-encoder regressions. Local harnesses and evidence stay in the coordinator workspace.

**Interface:** Private writer exposing write, flush, fileno, isatty and encoding to Rich. The owned Console instances receive it as file; their output methods stop retrying whole console prints.

- [ ] Replace mocked Unicode failure tests with real strict cp1252/UTF-8 encoder cases through the public output methods. Include repeated output, Markdown and error/warning paths.
- [ ] Run those tests against unchanged public head and save actual UnicodeEncodeError failures. Preserve the native baseline/current-head RED receipts.
- [ ] Implement the private dynamic stdout writer, wire every owned InputOutput console initialization, and remove whole-render retry blocks.
- [ ] Run the complete affected IO file, relevant output callers, normal/history/proxy/error checks, formatting and branch coverage.
- [ ] Run the same actual hidden Win32 console fixture against baseline, current public head and fixed source, preserving the production console file adapter. Verify fd1, character device, cp1252 strict encoder, disabled VT and actual legacy renderer calls.
- [ ] Obtain independent code review and address actionable issues.
- [ ] Commit only the two upstream files. Bind exact commit, environment, before/after logs and body to the existing issue-5951 contribution record; run quality_check.py.
- [ ] Recheck current remote head and collision/feedback state; publish the incremental fix and accurate PR description through the authorized available channel. Verify remote state before declaring success.
