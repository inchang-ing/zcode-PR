## The change

`IndexedSet` subclasses `collections.abc.MutableSet`, whose no-argument `pop()` raises `KeyError` on an empty set. `IndexedSet` instead leaked the internal `list.pop()` `IndexError`, so callers catching `KeyError` broke:

```python
set().pop()          # KeyError: 'pop from an empty set'
IndexedSet().pop()   # IndexError: pop from empty list   <- before
IndexedSet().pop()   # KeyError: 'pop from an empty IndexedSet'  <- after
```

The fix raises `KeyError` only for the no-argument call on an empty set. The explicit-index path (`pop(0)`, `pop(-1)`, `pop(n)`) keeps its existing list-like `IndexError` behavior, as do all non-empty calls. Fixes #800.

## The backstory

This was prepared as an AI-assisted contribution. There is no personal backstory to claim here; the change came directly from the reproduction and narrow scope described in the issue, which I verified against the current default branch before touching the code.

## AI assistance

- Harness/tooling (Claude Code, Cursor, Codex, etc.): WorkBuddy coding agent
- Model(s): Tencent Hunyuan Hy
- Original prompt(s), as close to verbatim as you can manage:

  "开源贡献流水线（每小时一轮，先消费快车道收件箱，再抢认领窗口，然后维护与写码）。... 写码：只在干净候选上做。内容可以是文档修正、docstring 与实现不符、误导性错误消息、测试或 CI 自身缺陷、明确的边界遗漏... 必须实际跑验证并留证：改前失败、改后通过... 提交：分支从仓库实际默认分支起；bug 修复带回归测试；AI 参与如实披露。"

## Verification

- Reproduced on unmodified default branch `d31d821`: `IndexedSet().pop()` -> `IndexError`, while `set().pop()` -> `KeyError`.
- Added regression test `test_indexed_set_pop_empty_raises_keyerror`. On the unmodified code it fails (`1 failed, 28 passed`); after the fix it passes (`29 passed`).
- Full suite on the fix: `620 passed, 1 skipped, 22 subtests passed, 1 failed`. The single failure is `test_jsonutils.py::test_reverse_iter_lines`, a pre-existing Windows CRLF-vs-LF environment issue (confirmed failing identically on the untouched baseline via `git stash`). My change introduces no new failures.
- `ast.parse` clean on both modified files; both files remain LF-only (no CRLF churn).
