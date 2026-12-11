This PR is being withdrawn in favor of the earlier, still-open #5159, submitted on 21 May 2026. It addresses the same legacy-console encoding failure and Rich failed-buffer replay in `aider/io.py`; this PR was submitted later, on 5 November.

Follow-up validation also found a defect in this PR's current implementation (`db36771`): retrying `console.print` with ASCII text still replays Rich's unencodable buffered segments. The original mocked-print tests did not exercise that behavior. On an actual hidden Windows console using strict cp1252 output and Rich 14.3.3's legacy renderer, all five tested unencodable output paths still failed on this PR's current head.

A corrected write-boundary candidate has been retained locally with its complete source, patch, real-encoder tests and native-console measurements. It has not been pushed into this PR. The original branch is retained as well. This is a duplicate withdrawal, not a claim that this PR was merged or that the earlier PR's tests were independently verified.

AI assistance: the original contribution was prepared by an automated coding-agent pipeline; this follow-up investigation and local candidate used OpenAI Codex.
