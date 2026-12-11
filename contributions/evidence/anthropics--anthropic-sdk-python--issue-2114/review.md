# Independent review: Bedrock client beta headers

What this change does: Bedrock now derives `anthropic_beta` from client default headers as well as request headers. The shared preparation function preserves request overrides, case-insensitive names, omission, empty-header suppression, and explicit body values.

Reviewed base `1922395ad21c10fe0a259479411901e3a1be1a95` through final HEAD `3bcc8346f54698f4dad58383306c46079e30eeb9`. The test-only baseline is `25994853f514cd458407c2c3138c8f03d4cb317e`. Review was read-only on the checkout; this report is outside it.

## Strengths

- `src/anthropic/lib/bedrock/_client.py:47` reuses the existing `build_headers` implementation instead of adding another header merge. Its layers match the relevant precedence in `_base_client.py:553`: client custom headers first, request headers last. The header mapping is not mutated.
- `_client.py:51` retains `setdefault` and the original comma splitting. Explicit body fields, including an empty list or null, remain authoritative. Empty or omitted request headers prevent the client default from returning.
- The sync and async clients both call `_prepare_bedrock_options` (`_client.py:247`, `:429`). Stable and beta create, parse, stream, raw-response wrappers, and tool-runner requests reach that shared path. Control-plane requests bypass the changed function at `_client.py:134`; their body, endpoint, headers, query encoding, and SSE decoding remain separate.
- Signing occurs after request JSON construction, so the lifted body is included in the signed payload. The unchanged code continues to preserve user-profile movement, binary-body signing, streaming route selection, helper headers, and unsupported-operation errors.
- `tests/lib/test_bedrock.py:976`, `:1023`, and `:1065` exercise public clients and inspect serialized HTTP requests through respx. The 34 cases cover constructor, copied, environment, and unset defaults across sync/async and stable/beta, plus request-header override, case variants, empty and omitted headers, explicit body, and beta-parameter override. This matrix is proportional to the behavior and contains useful negative controls.
- The final three casts (`test_bedrock.py:1005`, `:1058`, `:1088`) reuse the existing `MockRequestCall` protocol and resolve the newly introduced unknown types without suppressions or runtime changes.

## Findings by severity

Critical / must fix: none.

Important / should fix: none.

Minor / nice to have: none.

No concrete runtime counterexample, security regression, API change, or unnecessary abstraction was found. The extra header fold is bounded by the number of configured headers; at the expected network-bound SDK workload it does not justify a performance finding. No additional test expansion is requested.

## Verification status

Inspected the complete two-file diff, cast-only delta, repository `CLAUDE.md`, the implementation plan, connected resource methods, header builders, environment/copy helpers, request preparation and signing order, and nearby Bedrock regression tests. Also verified that `8fe4286c2bc1b7c608c298a0a435081a4ba8f4e4..3bcc8346f54698f4dad58383306c46079e30eeb9` only wraps the header lookup over three lines, with no semantic change or additional file. Confirmed HEAD is the final SHA above and `git diff --check` passes for the complete range.

No tests or lint were run by this reviewer, to avoid duplicating the coordinator's active runs. The supplied RED result is 12 expected missing-body failures and 22 passing controls. For preceding revision `8fe4286c`, root reports the exact 34 cases green under both Pydantic versions, four full-file failures identical to baseline, 132 Pyright diagnostics identical to baseline, and both beta branch outcomes covered. Root's exact checks on final revision `3bcc8346` remain pending at report time; this report makes no final pass claim for them.

## Declined to judge

- Changing whitespace trimming or filtering empty comma-separated beta tokens: explicitly excluded by this plan; the existing `split(",")` behavior is preserved.
- Extending body lifting to Bedrock Mantle or other platform clients: those use separate request paths and APIs; this issue and diff concern the Bedrock runtime client.

Verdict: Ship from code review. Final merge readiness awaits root's final verification and accurate accounting of any baseline failures.

Not checked: live AWS acceptance or real credentials, and execution on Python versions outside root's reported validation environment.
