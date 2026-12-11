# CrewAI Flow Reset Error Plan

Goal: address only the Flow CLI failure-reporting part of CrewAI #10157. Existing #10161 covers the separate uploaded-file cache problem.

The CLI delegates to the real core reset utility. Its existing error handler reports exceptions and exits with status 1. Remove the helper's suppression of OSError and RuntimeError so it cannot report completion after a failed reset. Preserve FileNotFoundError as a successful no-op for a store that was never created. Do not change storage deletion semantics, Crew behavior, project discovery, or public interfaces.

- [x] Read current policies, issue body/comments/timeline, searches, and all 991 open PR file lists; isolate current upstream main and atomically claim this scoped work.
- [x] Add CLI regressions for --memory and --all across Memory, MemoryScope, and MemorySlice; observe target failures on the untouched implementation with locked real dependencies.
- [x] Make the smallest fix, preserve missing-store and successful reset behavior, and run affected CLI tests plus coverage/style/type checks.
- [x] Obtain independent review of the exact patch, test evidence, error boundaries, and partial-issue scope; satisfy the contribution evidence gate.
- [x] Recheck current policy/collisions/capacity, publish one scoped PR with AI disclosure and required-label handling, then register and observe it.

Review focus: no success output after a failed store reset; nonzero status at the actual Click command; FileNotFoundError remains benign; existing successful Crew/Flow and legacy flag behavior survives; no claim to resolve the separate cache defect; no real LLM/provider requests.

Published #10181 at9701466; label handling attempted once and denied403. The required label remains pending maintainer action; CI/review and the overall monitoring goal are still active.
