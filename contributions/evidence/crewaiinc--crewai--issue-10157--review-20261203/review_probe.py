"""Independent review probe; production sources stay unchanged."""

import ast
import hashlib
import importlib
import json
from pathlib import Path
import traceback

import click
from click.testing import CliRunner
import pytest


CHECKOUT = Path(r"E:\zcode-PR\work\mail-pr-20261203-b\crewai10157\checkout")
TEST = CHECKOUT / "lib/crewai/tests/cli/test_cli.py"
SOURCE = TEST.read_text(encoding="utf-8")
TREE = ast.parse(SOURCE, filename=str(TEST))
NODES = [
    node
    for node in TREE.body
    if isinstance(node, (ast.Import, ast.ImportFrom))
    or isinstance(node, ast.FunctionDef)
    and node.name == "test_reset_multiple_flows_stops_at_first_error"
]
NAMESPACE = {"__name__": "independent_contract_extract"}
exec(compile(ast.Module(body=NODES, type_ignores=[]), str(TEST), "exec"), NAMESPACE)
CONTRACT = NAMESPACE["test_reset_multiple_flows_stops_at_first_error"]
MODULE = importlib.import_module("crewai.utilities.reset_memories")
ORIGINAL_COMMAND = MODULE.reset_memories_command
ORIGINAL_RESET = MODULE._reset_flow_memory


@pytest.mark.parametrize("flag", ["--memory", "--all"])
@pytest.mark.parametrize(
    "variant,accepted",
    [
        ("baseline", True),
        ("skip_first_reset", False),
        ("swallow_error", False),
        ("continue_after_error", False),
        ("rollback_first", False),
        ("second_error_before_first_reset", False),
    ],
)
def test_extracted_contract(flag, variant, accepted, tmp_path, monkeypatch):
    calls = []

    def observed_reset(flow):
        calls.append(flow.name)
        if variant == "skip_first_reset" and flow.name == "FirstFlow":
            return
        try:
            return ORIGINAL_RESET(flow)
        except OSError:
            if variant == "swallow_error":
                return
            raise

    def print_success(flow, all):
        text = (
            "Reset memories command has been completed."
            if all
            else "Memory has been reset."
        )
        click.echo(f"[Flow ({flow.name})] {text}")

    def continue_command(memory, knowledge, agent_knowledge, kickoff_outputs, all):
        error = None
        for flow in MODULE.get_flows():
            try:
                MODULE._reset_flow_memory(flow)
                print_success(flow, all)
            except OSError as exc:
                error = exc
        if error is not None:
            click.echo(f"An unexpected error occurred: {error}", err=True)
            raise SystemExit(1)

    def rollback_command(*args):
        try:
            return ORIGINAL_COMMAND(*args)
        except SystemExit:
            first = MODULE.get_flows()[0].memory
            first._storage.save(
                [NAMESPACE["MemoryRecord"](content="FirstFlow", embedding=[1.0, 0.0])]
            )
            raise

    def reordered_command(memory, knowledge, agent_knowledge, kickoff_outputs, all):
        # A temporal counterexample: identical output/state, but the first
        # successful reset happens after the second flow has already failed.
        first, second, _ = MODULE.get_flows()
        try:
            MODULE._reset_flow_memory(second)
        except OSError as exc:
            MODULE._reset_flow_memory(first)
            print_success(first, all)
            click.echo(f"An unexpected error occurred: {exc}", err=True)
            raise SystemExit(1)

    monkeypatch.setattr(MODULE, "_reset_flow_memory", observed_reset)
    command = {
        "continue_after_error": continue_command,
        "rollback_first": rollback_command,
        "second_error_before_first_reset": reordered_command,
    }.get(variant, ORIGINAL_COMMAND)
    monkeypatch.setattr(MODULE, "reset_memories_command", command)
    failure = None
    try:
        CONTRACT(flag, CliRunner(), tmp_path, monkeypatch)
    except AssertionError as exc:
        failure = traceback.extract_tb(exc.__traceback__)[-1].line
    actual_accepted = failure is None
    assert all(flow.memory._save_pool._shutdown for flow in MODULE.get_flows())
    print(
        json.dumps(
            {
                "variant": variant,
                "flag": flag,
                "contract_accepted": actual_accepted,
                "calls": calls,
                "failed_assertion": failure,
                "test_sha256": hashlib.sha256(SOURCE.encode()).hexdigest(),
                "scope": "isolated extracted-test probe, not full project verification",
            }
        ),
        flush=True,
    )
    assert actual_accepted is accepted
    if variant == "baseline":
        assert calls == ["FirstFlow", "FailingFlow"]
