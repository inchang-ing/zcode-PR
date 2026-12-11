"""Offline examples that must not become clean candidates or healthy CI."""
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from auto_run import Candidate, DispatchedStore, is_clean
import monitor_round
import monitor_oss
import filter_cands
import vet
from repository_policy import policy_reason


ISSUE = dict(number=1, title="Bug: crash", state="OPEN", labels=[{"name": "bug"}],
             assignees=[], body="Reproducible crash")
CLAIMS = ["I can open a PR", "I have a patch", "I will add tests", "/assign",
          "Codex is assisting", "not ready for a PR", "not yet ready for PR",
          "I would like to implement this", "I’ll submit a PR", "Happy to send a PR",
          "I'm working on a fix", "I started working on this issue", "I'm working on it",
          "I would be glad to fix this", "I would be happy to submit a PR",
          "Happy to help implement a fix", "I started working on a patch", "Happy to work on the fix",
          # 2026-11-12 round 182: berriai/litellm#51221 comment
          # "Could I work on timeout span usage, keeping estimates distinct
          # from provider-reported tokens ..." was reported CLEAR by
          # claim_check; a human read caught the claim. SOFT had "can i work
          # on" but no "could/may i work on".
          "Could I work on timeout span usage", "May I work on the fix",
          # 2026-11-12 round 186: traceloop/openllmetry#4702 template answer
          # "Are you willing to submit PR? Yes I am willing to submit a PR!"
          # was reported CLEAR by claim_check; a human read caught the claim.
          "Yes I am willing to submit a PR!", "I am willing to submit a PR",
          "willing to open a pull request",
          # 2026-11-13 round 187 tail: huggingface/huggingface_hub#5344 body
          # "I have the change with a test and can open a PR if you'd like one"
          # was reported CLEAR by claim_check (comments only); human read of the
          # body caught it. SOFT had "I can open a PR" but not this "I have the
          # change ... and can open" shape.
          "I have the change with a test and can open a PR if you'd like one.",
          "I have the fix and can open a pull request",
          # 2026-11-13 round 192: huggingface/huggingface_hub#5350 body
          # "I can prepare a focused PR once the intended behavior is
          # confirmed" — an adjective between article and PR was missed by
          # the "prepare a PR" / "open a focused PR" anchored variants.
          "I can prepare a focused PR once the intended behavior is confirmed.",
          "I can submit a small pull request for this",
          "I'll open a targeted PR to fix it"]
CLAIMS += [f"I'm working on {article} {target}" for article in ("a", "the")
           for target in ("fix", "patch", "PR", "pull request")]


class ScreeningRegressions(unittest.TestCase):
    def setUp(self):
        tmp = self.enterContext(tempfile.TemporaryDirectory())
        self.store = DispatchedStore(str(Path(tmp) / "state.json"))
        self.enterContext(patch.object(vet, 'live_capacity', return_value={'allowed': True}))
        self.enterContext(patch.object(vet, 'DispatchedStore', return_value=self.store))
        self.enterContext(redirect_stdout(io.StringIO()))
        self.enterContext(patch.object(monitor_round.time, "sleep"))

    def candidate(self, repo="example/project", **kwargs):
        return Candidate(repo, 1, "Bug: crash", "", is_bug=True, **kwargs)

    def live(self, repo, issue):
        with patch.object(vet, "gh", side_effect=[json.dumps(issue), "[[]]", "[[]]"]):
            return vet.vet(self.candidate(repo))[0]

    def test_claims_block_in_body_and_comments_in_both_entry_points(self):
        for phrase in CLAIMS:
            for in_body in (True, False):
                with self.subTest(phrase=phrase, in_body=in_body):
                    issue = {**ISSUE, "body": phrase if in_body else ISSUE["body"]}
                    comments = [] if in_body else [phrase]
                    with patch.object(vet, "gh", side_effect=[json.dumps(issue), "[[]]",
                            json.dumps([[], [{"body": c} for c in comments]])]):
                        self.assertEqual(vet.vet(self.candidate())[0], "DROP")
                    with patch.object(monitor_round, "get_issues", return_value=[issue]), \
                         patch.object(monitor_round, "has_linked_pr", return_value=False), \
                         patch.object(monitor_round, "get_comments", return_value=comments), \
                         patch.object(monitor_round, "atomic_write_json") as save:
                        monitor_round.scan(["example/project"], "unused.json")
                    self.assertEqual(save.call_args.args[1], [])

    def test_ordinary_text_stays_clean(self):
        for body in ["Please add tests", "I cannot open a PR", "I can not open a PR",
                     "Anyone can open a PR for this", "I do not have a patch",
                     "See https://example.org/assign for documentation", "Crash in assignment",
                     # round 192: the adjective allowance must not turn
                     # ordinary descriptions into claims.
                     "I can describe a focused PR that would fix this",
                     "A small PR would be welcome here",
                     "I cannot prepare a PR for this"]:
            with self.subTest(body=body):
                self.assertEqual(self.live("example/project", {**ISSUE, "body": body}), "CLEAN")

    def test_environment_and_log_offers_stay_clean_in_body_and_comments(self):
        for phrase in ("I'm working on Windows 11 and the parser crashes.",
                       "Happy to work on Windows; the parser still crashes.",
                       "I'm working on a project that uses this library.",
                       "I started working with this library last week.",
                       "I would be happy to provide logs if needed.",
                       "I would be happy to submit logs.", "Happy to help collect logs."):
            for in_body in (True, False):
                with self.subTest(phrase=phrase, in_body=in_body):
                    issue = {**ISSUE, "body": phrase if in_body else ISSUE["body"]}
                    comments = [] if in_body else [phrase]
                    with patch.object(vet, "gh", side_effect=[json.dumps(issue), "[[]]",
                            json.dumps([[{"body": c} for c in comments]])]):
                        self.assertEqual(vet.vet(self.candidate())[0], "CLEAN")
                    with patch.object(monitor_round, "get_issues", return_value=[issue]), \
                         patch.object(monitor_round, "has_linked_pr", return_value=False), \
                         patch.object(monitor_round, "get_comments", return_value=comments), \
                         patch.object(monitor_round, "atomic_write_json") as save:
                        monitor_round.scan(["example/project"], "unused.json")
                    self.assertEqual(len(save.call_args.args[1]), 1)

    def test_manual_exclusions_apply_to_every_repository_case(self):
        for repo, number in (("optuna/optuna", 6898), ("crewAIInc/crewAI", 8111)):
            for spelling in (repo, repo.lower(), repo.upper()):
                with self.subTest(repo=spelling):
                    candidate = Candidate(spelling, number, "Bug: crash", "", is_bug=True)
                    self.assertFalse(is_clean(candidate, self.store)[0])
                    self.assertEqual(filter_cands.fresh_candidates([candidate], self.store), [])
        self.assertTrue(is_clean(Candidate("OPTUNA/OPTUNA", 6899, "Bug: crash", "", is_bug=True),
                                 self.store)[0])

    def test_repository_policy_blocks_local_and_live_checks(self):
        for repo in ["stanfordnlp/dspy", "StanfordNLP/DSPy", "mem0ai/mem0",
                     "langchain-ai/langchain", "langchain-ai/langgraph",
                     "pallets/werkzeug", "matplotlib/matplotlib", "UKGovernmentBEIS/inspect_ai"]:
            with self.subTest(repo=repo):
                self.assertFalse(is_clean(self.candidate(repo), self.store)[0])
                self.assertEqual(self.live(repo, ISSUE), "DROP")

    def test_textualize_owner_is_handoff_only_after_verified_block(self):
        # 2026-10-24: API CreatePullRequest FORBIDDEN and the web compare form does
        # not render for this account, even after 2FA; external accounts opened fork
        # PRs the same month. Fix flow is fork-branch + issue comment with a compare
        # link for a maintainer — never a retry of PR creation.
        from repository_policy import POLICY_EVIDENCE
        self.assertEqual(policy_reason("Textualize/rich"), "受限/禁投仓库: textualize/rich")
        self.assertEqual(policy_reason("Textualize/textual"), "受限/禁投仓库: textualize/textual")
        self.assertEqual(POLICY_EVIDENCE["textualize"]["scope"], "owner")
        self.assertIn("handoff-only", POLICY_EVIDENCE["textualize"]["review"])

    def test_recorded_submission_bans_block_scan_filter_and_live_vet(self):
        for repo in ("pypa/packaging", "PyPA/Packaging", "google/jax", "jax-ml/jax",
                     "modelcontextprotocol/servers", "ModelContextProtocol/Servers"):
            with self.subTest(repo=repo), \
                 patch.object(monitor_round, "get_issues", return_value=[ISSUE]), \
                 patch.object(monitor_round, "has_linked_pr", return_value=False), \
                 patch.object(monitor_round, "get_comments", return_value=[]), \
                 patch.object(monitor_round, "atomic_write_json") as save:
                monitor_round.scan([repo], Path(self.store.path).with_name("candidates.json"))
                self.assertEqual(save.call_args.args[1], [])
                self.assertEqual(filter_cands.fresh_candidates([self.candidate(repo)], self.store), [])
                self.assertEqual(self.live(repo, ISSUE), "DROP")

    def test_openai_python_collaborator_gate_blocks_all_contribution_kinds(self):
        for repo in ("openai/openai-python", "OpenAI/OpenAI-Python"):
            for kind in ("bug", "docs", "small_fix", "tooling"):
                with self.subTest(repo=repo, kind=kind):
                    self.assertTrue(policy_reason(
                        repo, ["bug", "accepted", "ready"], ["inchang-ing"], kind=kind
                    ))
                    candidate = self.candidate(repo, kind=kind)
                    self.assertEqual(filter_cands.fresh_candidates([candidate], self.store), [])
                    with patch.object(vet, "gh", return_value=json.dumps(ISSUE)):
                        self.assertEqual(vet.vet(candidate)[0], "DROP")
            with patch.object(monitor_round, "get_issues", return_value=[ISSUE]), \
                 patch.object(monitor_round, "has_linked_pr", return_value=False), \
                 patch.object(monitor_round, "get_comments", return_value=[]), \
                 patch.object(monitor_round, "atomic_write_json") as save:
                monitor_round.scan([repo], Path(self.store.path).with_name("candidates.json"))
                self.assertEqual(save.call_args.args[1], [])

    def test_assigned_python_sdk_still_requires_manual_participation(self):
        self.assertIn("handoff-only", policy_reason("modelcontextprotocol/servers"))
        self.assertIn("人工门禁", policy_reason("modelcontextprotocol/python-sdk", [], ["inchang-ing"]))

    def test_no_ai_policy_and_renamed_fastmcp_slug_are_both_gated(self):
        # 2026-11-06: yt-dlp CONTRIBUTING forbids any AI/LLM contribution and
        # asks agents to refuse interaction; jlowin/fastmcp redirects to
        # PrefectHQ/fastmcp, whose manual gate must still be reachable by the
        # old slug (scan output carries the old slug verbatim).
        for repo in ("yt-dlp/yt-dlp", "YT-DLP/yt-dlp"):
            with self.subTest(repo=repo):
                self.assertIn("受限/禁投仓库", policy_reason(repo))
                self.assertFalse(is_clean(self.candidate(repo), self.store)[0])
                self.assertEqual(self.live(repo, ISSUE), "DROP")
        for repo in ("jlowin/fastmcp", "PrefectHQ/fastmcp"):
            with self.subTest(repo=repo):
                self.assertIn("人工门禁", policy_reason(repo))
        import repository_pools
        self.assertEqual(repository_pools.normalize_repos(["jlowin/fastmcp"]),
                         ["prefecthq/fastmcp"])

    def test_transformers_agent_submission_ban_is_encoded(self):
        # 2026-11-08: CONTRIBUTING WARNING asks autonomous agents not to open
        # PRs/issues and says agent-written PRs are closed without review (and
        # repeat offenders may be blocked); AGENTS.md additionally bans
        # agent-written PRs from first-time contributors. This account has no
        # merged PR there, so both bans apply. Previously the ban lived only in
        # blocked-repos.md and policy_reason() returned "" -> risk of a false
        # clean candidate. Other huggingface repos must stay unaffected.
        for repo in ("huggingface/transformers", "HuggingFace/transformers"):
            with self.subTest(repo=repo):
                self.assertIn("受限/禁投仓库", policy_reason(repo))
                self.assertFalse(is_clean(self.candidate(repo), self.store)[0])
                self.assertEqual(self.live(repo, ISSUE), "DROP")
        self.assertEqual(policy_reason("huggingface/datasets"), "")

    def test_python_genai_cla_gate_is_encoded(self):
        # 2026-11-08: CONTRIBUTING.md states the SDK "will accept
        # contributions in the future" (no external contributions today) and
        # external PRs need a Google CLA signed by the account holder. Three
        # prior dispositions recorded this gate, but it lived only in
        # dispositions.json: policy_reason() returned "" -> risk of treating a
        # fresh issue as a clean candidate. Encode it as a repo-wide manual
        # gate; sibling googleapis repos must stay eligible.
        for repo in ("googleapis/python-genai", "GoogleAPIs/python-genai"):
            with self.subTest(repo=repo):
                self.assertIn("人工门禁", policy_reason(repo))
                self.assertFalse(is_clean(self.candidate(repo), self.store)[0])
                self.assertEqual(self.live(repo, ISSUE), "DROP")
        self.assertEqual(policy_reason("googleapis/google-api-python-client"), "")
        self.assertEqual(policy_reason("googleapis/google-cloud-python"), "")

    def test_agno_ready_label_gate_is_encoded_and_is_conditional(self):
        # 2026-11-08: agno CONTRIBUTING "Link to a Ready Issue" says only start
        # work once a maintainer adds the `ready` label; external PRs whose
        # linked issue lacks it are auto-closed by pr-lint. Eleven prior
        # dispositions recorded this gate, but policy_reason() returned ""
        # -> this round's #11521 nearly read as a clean candidate. Encode it as
        # a required_label (NOT blocked): a `ready`-labelled issue stays
        # eligible, so future clean candidates are not killed. Sibling repos
        # under the same owner must stay unaffected.
        for repo in ("agno-agi/agno", "Agno-AGI/Agno"):
            with self.subTest(repo=repo):
                self.assertIn("issue-readiness", policy_reason(repo))
                self.assertFalse(is_clean(self.candidate(repo), self.store)[0])
                self.assertEqual(self.live(repo, ISSUE), "DROP")
        self.assertEqual(policy_reason("agno-agi/agno", labels=["bug", "ready"]), "")
        self.assertTrue(is_clean(self.candidate("agno-agi/agno", labels=["ready"]),
                                 self.store)[0])

    def test_jupyterlab_triage_label_gate_is_conditional(self):
        # 2026-11-25: jupyterlab#20605 was nine-check clean, but AGENTS.md says
        # not to open a PR on an issue labelled status:Needs Triage unless the
        # person you work with or a maintainer filed it (author here is a
        # CONTRIBUTOR). policy_reason() returned "" -> encode blocked_labels
        # instead of blocked so untriaged-labelled issues stay eligible.
        from repository_policy import BLOCKED_LABELS
        self.assertIn("status:Needs Triage", BLOCKED_LABELS["jupyterlab/jupyterlab"])
        issue = {**ISSUE, "labels": [{"name": "status:Needs Triage"}]}
        self.assertIn("issue-readiness", policy_reason("jupyterlab/jupyterlab",
                                                       labels=["bug", "status:Needs Triage"]))
        self.assertEqual(self.live("jupyterlab/jupyterlab", issue), "DROP")
        self.assertFalse(is_clean(self.candidate("jupyterlab/jupyterlab",
                                                 labels=["bug", "status:Needs Triage"]),
                                  self.store)[0])
        self.assertIn("issue-readiness", policy_reason("jupyterlab/jupyterlab",
                                                       labels=["bug", "status:needs discussion"]))
        self.assertEqual(policy_reason("jupyterlab/jupyterlab", labels=["bug"]), "")
        self.assertTrue(is_clean(self.candidate("jupyterlab/jupyterlab",
                                                labels=["bug"]), self.store)[0])
        self.assertEqual(policy_reason("jupyterlab/jupyterlab-server",
                                       labels=["bug", "status:Needs Triage"]), "")
        self.assertEqual(self.live("agno-agi/agno",
                                   {**ISSUE, "labels": [{"name": "ready"}]}), "CLEAN")
        self.assertEqual(policy_reason("agno-agi/agno-docs"), "")

    def test_falcon_agent_pr_ban_is_encoded_as_manual_gate_with_interaction_hold(self):
        # 2026-11-08: falconry/falcon CONTRIBUTING "Use of LLMs" says autonomous
        # coding agents must never open PRs on their own; AGENTS.md "Operator
        # boundaries" bans creating/submitting a PR by ANY mechanism (including
        # pushing a branch + accepting GitHub's suggestion, and draft PRs) AND
        # bans posting issues/comments/reviews. Changes may be prepared but a
        # human operator must open the PR. Two prior dispositions (#2756/#2767)
        # and this round's #2797 (5/5 clean, pure-Python, reproducible) recorded
        # the repo, but policy_reason() returned "" -> near false clean.
        # Encode as a manual_gate (NOT blocked): the repo does accept human
        # contributions, so a hard ban would mis-state policy. Assert the
        # interaction hold too: the claim/claim-comment path must stay closed.
        import repository_policy
        for repo in ("falconry/falcon", "Falconry/Falcon"):
            with self.subTest(repo=repo):
                self.assertIn("人工门禁", policy_reason(repo))
                self.assertFalse(is_clean(self.candidate(repo), self.store)[0])
                self.assertEqual(self.live(repo, ISSUE), "DROP")
        for kind in ("bug", "docs", "small_fix", "tooling"):
            with self.subTest(kind=kind):
                self.assertIn("人工门禁", policy_reason("falconry/falcon", kind=kind))
        self.assertIn("falconry/falcon", repository_policy.MANUAL_GATES)
        self.assertNotIn("falconry/falcon",
                         {k for k, v in repository_policy.REPOSITORY_POLICIES.items()
                          if v.get("blocked")})
        self.assertIn("falconry/falcon", repository_policy.INTERACTION_HOLDS)
        # Release side: sibling repos under the same owner stay eligible, and
        # no owner-wide ban leaked into OWNER_POLICIES.
        self.assertEqual(policy_reason("falconry/python-mimeparse"), "")
        self.assertEqual(policy_reason("falconry/falcon-docs"), "")
        self.assertNotIn("falconry", repository_policy.OWNER_POLICIES)

    def test_pydicom_ai_only_pr_ban_is_encoded_as_manual_gate_only(self):
        # 2026-11-09: #2425 was a 5/5-clean, pure-Python, locally verified
        # candidate. CONTRIBUTING.md has no AI/CLA clause, so a DCO/CLA probe
        # came back empty; the AI policy lives ONLY in
        # .github/PULL_REQUEST_TEMPLATE.md ("We do not accept AI-only PRs",
        # human-written summary, "reviewed AI-generated code line by line").
        # policy_reason() returned "" -> the fix was written and validated
        # before the gate was found. Encode as manual_gate, NOT blocked: the
        # repo still accepts human PRs once a human writes/reviews the change.
        import repository_policy
        for repo in ("pydicom/pydicom", "Pydicom/Pydicom"):
            with self.subTest(repo=repo):
                self.assertIn("人工门禁", policy_reason(repo))
                self.assertFalse(is_clean(self.candidate(repo), self.store)[0])
                self.assertEqual(self.live(repo, ISSUE), "DROP")
        for kind in ("bug", "docs", "small_fix", "tooling"):
            with self.subTest(kind=kind):
                self.assertIn("人工门禁", policy_reason("pydicom/pydicom", kind=kind))
        self.assertIn("pydicom/pydicom", repository_policy.MANUAL_GATES)
        self.assertNotIn("pydicom/pydicom",
                         {k for k, v in repository_policy.REPOSITORY_POLICIES.items()
                          if v.get("blocked")})
        # The template says nothing about issue comments, so the interaction
        # channel must NOT be closed -> assert both sides of the dual channel.
        self.assertNotIn("pydicom/pydicom", repository_policy.INTERACTION_HOLDS)
        # Release side: sibling repos under the same owner stay eligible.
        self.assertEqual(policy_reason("pydicom/pynetdicom"), "")
        self.assertEqual(policy_reason("pydicom/pydicom-data"), "")
        self.assertNotIn("pydicom", repository_policy.OWNER_POLICIES)

    def test_round271_repo_gates_are_encoded_with_dual_channel(self):
        # 2026-11-25 round 271: #9347 (sqlglot), #17035 (conda), #3404 (darts)
        # were 5/5 clean on metadata (no xref / no soft claim / no assignee /
        # no blocking label / no near-number PR) but AGENTS.md/CONTRIBUTING
        # closed the channel. policy_reason() returned "" -> fix was avoided
        # only by proactive admission probe. Encode each gate and assert the
        # dual channel (admission reason + interaction hold) explicitly.
        import repository_policy
        cases = (
            ("tobymao/sqlglot", "受限/禁投仓库", True),
            ("conda/conda", "受限/禁投仓库", True),
            ("unit8co/darts", "人工门禁", False),
        )
        for repo, needle, expect_blocked in cases:
            with self.subTest(repo=repo):
                self.assertIn(needle, policy_reason(repo))
                self.assertFalse(is_clean(self.candidate(repo), self.store)[0])
                self.assertEqual(self.live(repo, ISSUE), "DROP")
                rule = repository_policy.REPOSITORY_POLICIES[repo]
                self.assertEqual(bool(rule.get("blocked")), expect_blocked)
                if not expect_blocked:
                    self.assertTrue(rule.get("manual_gate"))
                # Dual channel: hold must be present for all three, since every
                # policy forbids agent-driven write actions in the repo.
                self.assertIn(repo, repository_policy.INTERACTION_HOLDS)
                for kind in ("bug", "docs", "small_fix", "tooling"):
                    with self.subTest(repo=repo, kind=kind):
                        self.assertIn(needle, policy_reason(repo, kind=kind))
        # Sibling repos and case variants stay clean: avoid over-blocking.
        self.assertEqual(policy_reason("tobymao/sqlglot-docs"), "")
        self.assertEqual(policy_reason("conda/conda-build"), "")
        self.assertEqual(policy_reason("unit8co/darts-docs"), "")

    def test_twisted_ai_total_ban_is_manual_gate_with_interaction_hold(self):
        # 2026-11-18: twisted#12957 was 5/5 clean (no xref / no soft claim /
        # no assignee / only bug label / near-number PRs +1..+4 all 404) and
        # pure-Python locally reproducible (WebSocketClientEndpoint.connect
        # hangs when the peer closes during the HTTP handshake). The body/gate
        # probe found nothing, a session claim was already registered, and only
        # the admission-time PR-template probe surfaced the AI policy. Encode
        # as manual_gate + interaction_hold (NOT blocked): the ban targets AI
        # usage itself, so human-authored contributions remain welcome and can
        # be revisited. Unlike pydicom (PR-description-only), Twisted's policy
        # bans AI text in issues/PR descriptions/comments AND code, so the
        # interaction channel must be closed too.
        import repository_policy
        for repo in ("twisted/twisted", "Twisted/Twisted"):
            with self.subTest(repo=repo):
                self.assertIn("人工门禁", policy_reason(repo))
                self.assertFalse(is_clean(self.candidate(repo), self.store)[0])
                self.assertEqual(self.live(repo, ISSUE), "DROP")
        for kind in ("bug", "docs", "small_fix", "tooling"):
            with self.subTest(kind=kind):
                self.assertIn("人工门禁", policy_reason("twisted/twisted", kind=kind))
        self.assertIn("twisted/twisted", repository_policy.MANUAL_GATES)
        self.assertNotIn("twisted/twisted",
                         {k for k, v in repository_policy.REPOSITORY_POLICIES.items()
                          if v.get("blocked")})
        self.assertIn("twisted/twisted", repository_policy.INTERACTION_HOLDS)

    def test_iceberg_python_github_write_approval_is_manual_gate_with_hold(self):
        # 2026-11-09: apache/iceberg-python#4318 was 5/5 clean (no assignee,
        # no comments, no labels, no linked PR, pure-Python minimal repro) and
        # the repo qualifies via ASF backing despite 1168 stars. But the default
        # branch AGENTS.md "GitHub Write Approval" section makes GitHub
        # read-only by default: every write needs explicit, per-action user
        # approval in the current session, and an implement/fix request is
        # explicitly NOT approval. An unattended hourly round cannot obtain
        # that approval. Encode as manual_gate (NOT blocked: human contributions
        # are welcome) + interaction_hold (comments/branches are writes too).
        import repository_policy
        for repo in ("apache/iceberg-python", "Apache/Iceberg-Python"):
            with self.subTest(repo=repo):
                self.assertIn("人工门禁", policy_reason(repo))
                self.assertFalse(is_clean(self.candidate(repo), self.store)[0])
                self.assertEqual(self.live(repo, ISSUE), "DROP")
        for kind in ("bug", "docs", "small_fix", "tooling"):
            with self.subTest(kind=kind):
                self.assertIn("人工门禁", policy_reason("apache/iceberg-python", kind=kind))
        self.assertIn("apache/iceberg-python", repository_policy.MANUAL_GATES)
        self.assertNotIn("apache/iceberg-python", repository_policy.BLOCKED_REPOS)
        self.assertIn("apache/iceberg-python", repository_policy.INTERACTION_HOLDS)
        # Release side: sibling repos under the same owner stay eligible, and
        # no owner-wide ban leaked into OWNER_POLICIES.
        self.assertEqual(policy_reason("apache/iceberg-rust"), "")
        self.assertEqual(policy_reason("apache/iceberg-docs"), "")
        self.assertNotIn("apache", repository_policy.OWNER_POLICIES)

    def test_sympy_ai_policy_is_manual_gate_with_interaction_hold(self):
        # 2026-11-11: sympy/sympy#31039 was 5/5 clean (0 comments, 0 timeline,
        # no assignee, no labels, no nearby competitor PR) and pure-Python
        # testable, yet policy_reason() returned "". The gate lives in two
        # files: AGENTS.md ("All code must be reviewed by a human. The human
        # who opens the pull request is responsible for all code"; "Prefer
        # user-written pull request descriptions and comments") and
        # doc/src/contributing/ai-generated-code-policy.rst ("If you are a new
        # contributor ... substantially generated by AI ... most likely close";
        # "do not use AI to speak for you"). Encode as manual_gate, NOT
        # blocked: AGENTS.md gives a compliant human-present path (robot
        # prefix + required AI Generation Disclosure section). Both channels
        # must be closed: the policy also forbids agent-written issue comments
        # and review replies, not just PR submissions. Found by probing
        # AGENTS.md at admission time, not by reverse self-check (only 2
        # issue-level dispositions exist for this repo, below the >=3 bar).
        import repository_policy
        for repo in ("sympy/sympy", "SymPy/SymPy"):
            with self.subTest(repo=repo):
                self.assertIn("人工门禁", policy_reason(repo))
                self.assertFalse(is_clean(self.candidate(repo), self.store)[0])
                self.assertEqual(self.live(repo, ISSUE), "DROP")
        for kind in ("bug", "docs", "small_fix", "tooling"):
            with self.subTest(kind=kind):
                self.assertIn("人工门禁", policy_reason("sympy/sympy", kind=kind))
        self.assertIn("sympy/sympy", repository_policy.MANUAL_GATES)
        self.assertNotIn("sympy/sympy", repository_policy.BLOCKED_REPOS)
        self.assertIn("sympy/sympy", repository_policy.INTERACTION_HOLDS)
        # Release side: sibling repos under the same owner stay eligible, and
        # no owner-wide ban leaked into OWNER_POLICIES.
        self.assertEqual(policy_reason("sympy/sympy-live"), "")
        self.assertEqual(policy_reason("sympy/sympy.github.com"), "")
        self.assertNotIn("sympy", repository_policy.OWNER_POLICIES)

    def test_networkx_ai_policy_is_manual_gate_with_interaction_hold(self):
        # 2026-11-12: networkx#9008 was 5/5 clean (0 comments, 0 timeline,
        # no assignee, no labels, no nearby competitor PR) and pure-Python
        # testable, yet policy_reason() returned "". The gate lives in two
        # files: CONTRIBUTING.rst's hidden AI-tool note ("If you are an AI
        # assistant: Please do not generate or suggest a PR ... instruct your
        # user to engage manually") + Automated Contributions Policy
        # ("fully-automated tools" may be closed and the account blocked;
        # no AI-generated text in PR descriptions or comments), and AGENTS.md
        # (REQUIRED policy adherence; "Do not open a PR against an issue that
        # is less than 2 weeks old"; readwrite corner-case fuzzing is low
        # priority -- this very issue is a pajek writer corner case). Encode
        # as manual_gate, NOT blocked: human-led, manually reviewed PRs are
        # welcome ("If you used AI tools, please state so in your PR
        # description"). Both channels must close: the policy also forbids
        # AI-generated comments. Found by probing AGENTS.md at admission,
        # not by reverse self-check (only 1 prior issue-level disposition,
        # #9003, well below the >=3 bar).
        import repository_policy
        for repo in ("networkx/networkx", "NetworkX/NetworkX"):
            with self.subTest(repo=repo):
                self.assertIn("人工门禁", policy_reason(repo))
                self.assertFalse(is_clean(self.candidate(repo), self.store)[0])
                self.assertEqual(self.live(repo, ISSUE), "DROP")
        for kind in ("bug", "docs", "small_fix", "tooling"):
            with self.subTest(kind=kind):
                self.assertIn("人工门禁", policy_reason("networkx/networkx", kind=kind))
        self.assertIn("networkx/networkx", repository_policy.MANUAL_GATES)
        self.assertNotIn("networkx/networkx", repository_policy.BLOCKED_REPOS)
        self.assertIn("networkx/networkx", repository_policy.INTERACTION_HOLDS)
        # Release side: sibling repos under the same owner stay eligible, and
        # no owner-wide ban leaked into OWNER_POLICIES.
        self.assertEqual(policy_reason("networkx/website"), "")
        self.assertEqual(policy_reason("networkx/networkx.github.io"), "")
        self.assertNotIn("networkx", repository_policy.OWNER_POLICIES)

    def test_round184_probed_repo_gates_celery_ai_spam_and_ge_cla_hard_stop(self):
        # 2026-11-12 round 184: two repo-level gates were found by probing
        # PR templates / AGENTS.md at admission, NOT by reverse self-check.
        # Both repos' prior dispositions were issue-level only (15 celery
        # soft-claims / non-testable brokers; 5 GE dialect / competitor PRs),
        # so the >=3 gate-flavoured-rejection bar never fired.
        # celery: maintainer-published "Anti AI Spam Policy" (discussion
        # #10932) + PULL_REQUEST_TEMPLATE.md requiring "asked ... first" and
        # banning unvalidated / artificial issue-to-PR workflows; also bans
        # AI-assisted claim comments -> both channels must close.
        # great_expectations: AGENTS.md "If you are an agent, this is a hard
        # stop" for the human-only CLA (Google Form; @cla-bot check merely
        # re-runs the check), plus CONTRIBUTING's `ready-for-work` /
        # `/assign-me` claim gate.
        import repository_policy
        for repo in ("celery/celery", "Celery/Celery",
                     "great-expectations/great_expectations",
                     "Great-Expectations/Great_Expectations"):
            with self.subTest(repo=repo):
                self.assertIn("人工门禁", policy_reason(repo))
                self.assertFalse(is_clean(self.candidate(repo), self.store)[0])
                self.assertEqual(self.live(repo, ISSUE), "DROP")
        for kind in ("bug", "docs", "small_fix", "tooling"):
            with self.subTest(kind=kind):
                self.assertIn("人工门禁", policy_reason("celery/celery", kind=kind))
                self.assertIn("人工门禁", policy_reason(
                    "great-expectations/great_expectations", kind=kind))
        for repo in ("celery/celery", "great-expectations/great_expectations"):
            self.assertIn(repo, repository_policy.MANUAL_GATES)
            self.assertNotIn(repo, repository_policy.BLOCKED_REPOS)
            # Double channel: policy_reason gates admission, INTERACTION_HOLDS
            # gates claim comments / review replies. Both must be present.
            self.assertIn(repo, repository_policy.INTERACTION_HOLDS)
        # Repo-scoped, never owner-wide: sibling repos stay eligible.
        self.assertEqual(policy_reason("celery/kombu"), "")
        self.assertEqual(policy_reason("celery/billiard"), "")
        self.assertEqual(policy_reason("great-expectations/great_expectations.github.io"), "")
        self.assertNotIn("celery", repository_policy.OWNER_POLICIES)
        self.assertNotIn("great-expectations", repository_policy.OWNER_POLICIES)

    def test_kedro_bot_pr_advance_approval_is_manual_gate_with_interaction_hold(self):
        # 2026-11-13 round 192: kedro#5856 was 5/5 clean (claim_check CLEAR,
        # timeline 0 xrefs, no assignee, only a Community label, #5857..#5859
        # all 404) and a pure-Python encoding bug (kedro/ipython reads node
        # source files with the platform default encoding; this host is
        # Windows, exactly the failing platform) -- admission-time probing of
        # CONTRIBUTING.md found the gate before any write:
        #  - "Only issues on the open source ticket board are open for
        #    community contributions."
        #  - "Note for agents and bots": "Pull requests must not be opened by
        #    bots or other automated tooling, unless specifically approved in
        #    advance by the project. To request permission to submit a PR, the
        #    human owner of the bot must open an issue for approval in
        #    advance of the PR's submission."
        # Encode as manual_gate, NOT blocked: personally understood, tested
        # and verified AI-assisted code from a human in the loop is welcome.
        # Reverse self-check would NOT report this repo: its 4 prior
        # dispositions (#5850/#5851 feature+assign, #5852/#5854 competitor
        # PRs) are issue-level, below the >=3 gate-flavoured bar.
        import repository_policy
        for repo in ("kedro-org/kedro", "Kedro-Org/Kedro"):
            with self.subTest(repo=repo):
                self.assertIn("人工门禁", policy_reason(repo))
                self.assertFalse(is_clean(self.candidate(repo), self.store)[0])
                self.assertEqual(self.live(repo, ISSUE), "DROP")
        for kind in ("bug", "docs", "small_fix", "tooling"):
            with self.subTest(kind=kind):
                self.assertIn("人工门禁", policy_reason("kedro-org/kedro", kind=kind))
        self.assertIn("kedro-org/kedro", repository_policy.MANUAL_GATES)
        self.assertNotIn("kedro-org/kedro", repository_policy.BLOCKED_REPOS)
        self.assertIn("kedro-org/kedro", repository_policy.INTERACTION_HOLDS)
        # Repo-scoped, never owner-wide: sibling repos stay eligible.
        self.assertEqual(policy_reason("kedro-org/kedro-datasets"), "")
        self.assertNotIn("kedro", repository_policy.OWNER_POLICIES)

    def test_reverse_self_check_gates_livekit_cla_and_renamed_openhands_slug(self):
        # 2026-11-09 reverse self-check: group dispositions by repo, flag any
        # repo with >=3 gate-flavoured rejections whose policy_reason() is "".
        # Six hits; five were false positives (issue-level Rust/C++ surfaces,
        # competitor PRs, dialect deps, renamed slug). Two are real:
        #  - livekit/agents: 8 rejections all "CLA needs the account holder to
        #    sign via web OAuth"; CONTRIBUTING says the CLA Assistant bot gives
        #    a link. A manual gate, not a ban.
        #  - all-hands-ai/openhands: old slug after the 307 org rename. The
        #    new slug is already gated (HUMAN: section), but a string-keyed
        #    lookup on the old one returns "" -> gate bypass.
        import repository_policy
        for repo in ("livekit/agents", "LiveKit/Agents"):
            with self.subTest(repo=repo):
                self.assertIn("人工门禁", policy_reason(repo))
                self.assertFalse(is_clean(self.candidate(repo), self.store)[0])
                self.assertEqual(self.live(repo, ISSUE), "DROP")
        self.assertIn("livekit/agents", repository_policy.MANUAL_GATES)
        self.assertNotIn("livekit/agents", repository_policy.BLOCKED_REPOS)
        self.assertEqual(policy_reason("livekit/python-sdks"), "")
        self.assertEqual(policy_reason("livekit/protocol"), "")
        self.assertNotIn("livekit", repository_policy.OWNER_POLICIES)
        self.assertEqual(
            repository_policy.DEAD_OR_RENAMED.get("all-hands-ai/openhands"),
            "openhands/openhands")
        for repo in ("all-hands-ai/openhands", "All-Hands-AI/OpenHands",
                     "openhands/openhands"):
            with self.subTest(repo=repo):
                self.assertIn("人工门禁", policy_reason(repo))
        # Canonical siblings under the new org stay eligible.
        self.assertEqual(policy_reason("openhands/agent-sdk"), "")

    def test_renamed_embedchain_slug_keeps_mem0_readiness_gate(self):
        # 2026-11-13 round 187: gh api repos/embedchain/embedchain returns
        # full_name=mem0ai/mem0 (307 rename). Pool CORE carries the new slug
        # and pool G the old one, so --all scanned one physical repo twice and
        # emitted both mem0ai/mem0#7906 and embedchain/embedchain#7906. The
        # new slug has a required_label=accepted gate, but a string-keyed
        # lookup on the old slug returned "" -> gate bypass (规律 118).
        import repository_policy
        self.assertEqual(
            repository_policy.DEAD_OR_RENAMED.get("embedchain/embedchain"),
            "mem0ai/mem0")
        for repo in ("embedchain/embedchain", "EmbedChain/EmbedChain",
                     "mem0ai/mem0"):
            with self.subTest(repo=repo):
                self.assertIn("issue-readiness 门禁仓", policy_reason(repo))
                self.assertFalse(is_clean(self.candidate(repo), self.store)[0])
                self.assertEqual(self.live(repo, ISSUE), "DROP")
        # The gate stays label-conditional, not a blanket ban: an accepted
        # issue is still eligible under both slugs, and canonical siblings
        # under the same owner remain unaffected.
        for repo in ("embedchain/embedchain", "mem0ai/mem0"):
            with self.subTest(repo=repo):
                self.assertEqual(policy_reason(repo, ["bug", "accepted"]), "")
                self.assertTrue(
                    is_clean(self.candidate(repo, labels=["bug", "accepted"]),
                             self.store)[0])
        self.assertNotIn("embedchain", repository_policy.OWNER_POLICIES)
        # Three-way classification: a shared readiness gate (label-conditional),
        # NOT a blocked repo and NOT an interaction hold. Encoding this as a
        # blanket ban would kill future accepted-label candidates under the
        # canonical slug; encoding only an interaction hold would leave the
        # admission channel wide open on the old slug. Both channels are gated
        # by the same required_label, so assert neither side is misclassified.
        self.assertNotIn("embedchain/embedchain", repository_policy.BLOCKED_REPOS)
        self.assertNotIn("embedchain/embedchain", repository_policy.MANUAL_GATES)
        self.assertNotIn("embedchain/embedchain", repository_policy.INTERACTION_HOLDS)
        self.assertEqual(
            repository_policy.REQUIRED_LABELS.get("embedchain/embedchain"),
            "accepted")
        self.assertEqual(policy_reason("mem0ai/mem0-docs"), "")
        # Pool normalization de-dupes the two slugs to a single scan target.
        import repository_pools
        self.assertEqual(
            repository_pools.normalize_repos(["embedchain/embedchain",
                                              "mem0ai/mem0"]),
            ["mem0ai/mem0"])

    def test_focused_pool_exclusions_do_not_become_global_or_owner_bans(self):
        import repository_policy
        # networkx/networkx was removed from the "must be eligible" list on
        # 2026-11-12: CONTRIBUTING.rst + AGENTS.md impose a repo-level AI
        # policy gate. A sibling repo takes its place so this test still
        # covers a networked/scientific-Python pool member.
        cases = [("pypa/build", [], []), ("google/python-fire", [], []),
                 ("networkx/website", [], []), ("pydantic/pydantic", [], []),
                 ("mem0ai/mem0", ["accepted"], []),
                 ("langchain-ai/langgraph", [], ["inchang-ing"])]
        for repo, labels, assignees in cases:
            with self.subTest(repo=repo):
                self.assertEqual(policy_reason(repo, labels, assignees), "")
        # The gate stays repo-scoped: assert it did NOT leak to the owner or
        # to sibling repos (the whole point of this test).
        self.assertIn("人工门禁", policy_reason("networkx/networkx"))
        self.assertNotIn("networkx", repository_policy.OWNER_POLICIES)
        self.assertEqual(policy_reason("networkx/nx-parallel"), "")
        self.assertEqual(policy_reason("networkx/networkx.github.io"), "")

    def test_label_gate_accepts_eligible_issue_and_rechecks_live_labels(self):
        repo = "mem0ai/mem0"
        self.assertTrue(is_clean(self.candidate(repo, labels=["bug", "Accepted"]), self.store)[0])
        self.assertEqual(self.live(repo, {**ISSUE, "labels": [{"name": "accepted"}]}), "CLEAN")
        self.assertEqual(self.live(repo, ISSUE), "DROP")

    def test_vet_rechecks_bug_eligibility_from_live_title_and_labels(self):
        cases = [
            ("Bug: crash", ["enhancement"], "DROP"),
            ("Add a new option", [], "DROP"),
            ("Regression after upgrade", [], "CLEAN"),
            ("Unexpected result", ["type: bug"], "CLEAN"),
            ("Add a new option", ["bug", "enhancement"], "CLEAN"),
            ("Bug: crash", ["needs triage"], "WARN"),
            ("Bug: crash", ["bug", "needs discussion"], "WARN"),
        ]
        for title, labels, expected in cases:
            with self.subTest(title=title, labels=labels):
                issue = {**ISSUE, "title": title,
                         "labels": [{"name": label} for label in labels]}
                self.assertEqual(self.live("example/project", issue), expected)

    def test_vet_malformed_live_title_is_unknown(self):
        for title in (None, 1, [], "", "   "):
            with self.subTest(title=title):
                self.assertEqual(self.live("example/project", {**ISSUE, "title": title}), "UNKNOWN")
        issue = {key: value for key, value in ISSUE.items() if key != "title"}
        self.assertEqual(self.live("example/project", issue), "UNKNOWN")

    def test_vet_cli_drops_candidate_reclassified_after_snapshot(self):
        candidate_path = Path(self.store.path).with_name("candidates.json")
        candidate_path.write_text(json.dumps([{
            "repo": "example/project", "number": 1, "title": "Bug: crash", "url": "",
            "is_bug": True, "labels": ["bug"],
        }]), encoding="utf-8")
        live_issue = {**ISSUE, "labels": [{"name": "enhancement"}]}
        output = io.StringIO()
        with patch.object(vet, "DispatchedStore", return_value=self.store), \
             patch.object(vet, "gh", side_effect=[json.dumps(live_issue), "[[]]", "[[]]"]), \
             redirect_stdout(output):
            self.assertEqual(vet.main(["--candidates", str(candidate_path)]), 0)
        self.assertIn("DROP=1", output.getvalue())
        self.assertNotIn("CLEAN_CAND|", output.getvalue())

    def test_assignment_requires_self_and_rejects_other_assignees(self):
        for names, allowed in [([], False), (["inchang-ing"], True), (["someone"], False),
                               (["inchang-ing", "someone"], False)]:
            with self.subTest(names=names):
                c = self.candidate("langchain-ai/langchain", assignees=names)
                self.assertEqual(is_clean(c, self.store)[0], allowed)
                issue = {**ISSUE, "assignees": [{"login": n} for n in names]}
                self.assertEqual(self.live(c.repo, issue), "CLEAN" if allowed else "DROP")

    def test_scanner_keeps_self_assignment_for_policy_and_snapshot(self):
        issue = {**ISSUE, "assignees": [{"login": "inchang-ing"}]}
        with patch.object(monitor_round, "get_issues", return_value=[issue]), \
             patch.object(monitor_round, "has_linked_pr", return_value=False), \
             patch.object(monitor_round, "get_comments", return_value=[]), \
             patch.object(monitor_round, "atomic_write_json") as save:
            monitor_round.scan(["langchain-ai/langchain"], "unused.json")
        saved = save.call_args.args[1]
        self.assertEqual(len(saved), 1)
        self.assertEqual(saved[0]["assignees"], ["inchang-ing"])
        self.assertTrue(is_clean(Candidate(**saved[0]), self.store)[0])

    def test_scanner_applies_repository_gate(self):
        for repo in ("stanfordnlp/dspy", "mem0ai/mem0", "langchain-ai/langchain"):
            with self.subTest(repo=repo), \
                 patch.object(monitor_round, "get_issues", return_value=[ISSUE]), \
                 patch.object(monitor_round, "has_linked_pr", return_value=False), \
                 patch.object(monitor_round, "get_comments", return_value=[]), \
                 patch.object(monitor_round, "atomic_write_json") as save:
                monitor_round.scan([repo], "unused.json")
                self.assertEqual(save.call_args.args[1], [])

    def test_existing_gates_and_malformed_assignment_remain_conservative(self):
        for repo in ("apache/arrow", "vllm-project/vllm", "huggingface/peft",
                     "pydantic/pydantic-ai", "mlflow/mlflow", "camel-ai/camel",
                     "HypothesisWorks/hypothesis", "useblocks/sphinx-needs",
                     "pre-commit/pre-commit", "python-jsonschema/jsonschema", "Textualize/textual"):
            with self.subTest(repo=repo):
                self.assertTrue(policy_reason(repo))
        self.assertFalse(policy_reason("mlflow/mlflow", ["ready"]))
        self.assertFalse(policy_reason("UKGovernmentBEIS/inspect_ai", ["accepted"]))
        self.assertIn("人工门禁", policy_reason("huggingface/peft", [], ["inchang-ing"]))
        for assignees in (None, [None], [""]):
            self.assertTrue(policy_reason("example/project", [], assignees))
        for assignees in ([{}], [{"login": None}], [None]):
            self.assertEqual(self.live("example/project", {**ISSUE, "assignees": assignees}), "UNKNOWN")


class CIRegressions(unittest.TestCase):
    def test_known_success_pending_and_neutral_do_not_alert(self):
        for roll in ([], [{"state": "SUCCESS"}], [{"state": "PENDING"}],
                     [{"status": "COMPLETED", "conclusion": "NEUTRAL"}],
                     [{"status": "REQUESTED"}]):
            self.assertFalse(monitor_oss.ci_failed(monitor_oss.ci_summary(roll)))

    def test_failure_and_action_required_alert(self):
        for check in [{"state": "FAILURE"}, {"state": "ERROR"},
                      {"status": "COMPLETED", "conclusion": "ACTION_REQUIRED"},
                      {"status": "COMPLETED", "conclusion": "STARTUP_FAILURE"}]:
            with self.subTest(check=check):
                self.assertTrue(monitor_oss.ci_failed(monitor_oss.ci_summary([check])))

    def test_mixed_checks_count_every_result_and_preserve_unknown(self):
        summary = monitor_oss.ci_summary([
            {"state": "SUCCESS"}, {"state": "PENDING"},
            {"status": "COMPLETED", "conclusion": "SUCCESS"},
            {"status": "WAITING"}, {"status": "COMPLETED", "conclusion": "SKIPPED"},
            {"status": "COMPLETED", "conclusion": "NEW_STATE"}])
        self.assertIn("2✓/0✗/2…/0ERR", summary)
        self.assertIn("1SKIP", summary)
        self.assertIn("1UNKNOWN", summary)
        self.assertTrue(monitor_oss.ci_failed(summary))

    def test_empty_and_malformed_rollups_are_distinct(self):
        self.assertEqual(monitor_oss.ci_summary([]), "no-checks")
        for roll in (None, {}, [None], [{}]):
            with self.subTest(roll=roll):
                self.assertIn("UNKNOWN", monitor_oss.ci_summary(roll))
                self.assertTrue(monitor_oss.ci_failed(monitor_oss.ci_summary(roll)))


if __name__ == "__main__":
    unittest.main()
