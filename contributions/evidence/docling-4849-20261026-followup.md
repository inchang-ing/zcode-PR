# Docling PR 4849 follow-up

Checked at: 2026-10-26T09:43:52.709637+00:00
Reviewed head: `f5ceec5c8b70447d2630d533ffd39408f169f8c3`

Latest maintainer requirements are implemented. No new maintainer feedback followed the author reply on 2026-10-22.

Targeted tests: **76 passed in 4.00s** (exit 0).
The command imports the real package from the recorded checkout and uses the existing Docling environment.
A fresh workspace basetemp avoids the default Windows Temp ACL error. Plugin autoload and bytecode writes are disabled.

```text
E:\zcode-PR\workspaces\docling-venv\Scripts\python.exe -m pytest tests/test_text_decoding.py tests/test_backend_boxnote.py tests/test_backend_text_encoding.py -q -p no:cacheprovider --basetemp=E:/zcode-PR/work/docling4849-evidence-20261026-61c083 --tb=short
```

Environment: Python 3.13.14 (main, Jun 11 2026, 04:04:46) [MSC v.1944 64 bit (AMD64)]; versions {"pytest": "9.1.1", "docling-core": "2.101.1", "langcodes": "3.5.1", "ruff": "0.17.0"}.

Raw test log: `contributions/evidence/docling-4849-20261026-targeted.log`; SHA256 `7055bcd114c9ed2f32eb57635631b423a9ebbbcfa97998b45628398eff273285`.

CI: 9 successful check runs, 2 skipped, 0 failed. The full Run CI and Run Docs CI workflows are action_required and await maintainer approval.

No new code, push, comment, or submission gate was prepared. Full make check and the original fail-to-pass comparison were not rerun.
