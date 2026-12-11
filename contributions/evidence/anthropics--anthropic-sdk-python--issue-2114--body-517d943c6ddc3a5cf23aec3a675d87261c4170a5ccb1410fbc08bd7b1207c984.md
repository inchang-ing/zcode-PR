Fixes #2114.

Bedrock expects beta flags in the JSON `anthropic_beta` field. Previously, `default_headers={"anthropic-beta": "first-beta,second-beta"}` sent the HTTP header but omitted that JSON field, while the same value in per-request `extra_headers` worked.

Build the effective beta header from client defaults followed by request headers using the existing case-insensitive `build_headers` helper. This covers constructor defaults, `with_options(default_headers=...)`, and `ANTHROPIC_CUSTOM_HEADERS` for synchronous/asynchronous and stable/beta message creation. Request overrides, empty or omitted headers, explicit JSON body values, and the existing comma-splitting behavior retain their precedence. Control-plane requests use their existing separate path. The change is confined to the Python Bedrock runtime client.

Validation on Windows with Python 3.12.4 and the repository lockfile:

- Before the fix: the 34 public-client wire cases produced 12 missing-`anthropic_beta` failures and 22 passing controls.
- After the fix: all 34 regression cases passed under Pydantic v2 and all 34 passed under Pydantic v1. The official test script's additional MCP v2 run passed 39 tests.
- The full Bedrock test file produced 230 passes and 4 failures. An unmodified upstream checkout at `1922395a` produced 196 passes and the same 4 AWS-profile configuration test failures on the same platform; those failures remain unresolved here.
- The official lint script passed Ruff and dependency-cap checks, then stopped at 132 Pyright diagnostics. The unmodified upstream checkout with the same locked extras produced exactly the same 132 diagnostics. Full lint is therefore not green.
- Coverage recorded all three changed production lines and both outcomes of the beta-header branch. No live AWS call was made; HTTP requests were intercepted with the real SDK using respx. Other Python versions and platforms were not tested.

Release note: Bedrock message requests now honor beta headers configured on the client as well as per request.

AI assistance: OpenAI Codex implemented the change, ran the validation, and performed a separate agent code review. No personal human-review attestation is claimed.
