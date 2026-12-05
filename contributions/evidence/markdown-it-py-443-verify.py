"""Run the existing regression tests through pytest in bounded child processes."""
import argparse
from datetime import datetime, timezone
import importlib.metadata
import json
from pathlib import Path
import subprocess
import sys

parser = argparse.ArgumentParser()
parser.add_argument("checkout", type=Path)
parser.add_argument("log", type=Path)
parser.add_argument("result", type=Path)
args = parser.parse_args()
tests = [
    "test_block_rule_guard_raises",
    "test_inline_tokenize_guard_raises",
    "test_inline_skip_token_guard_raises",
    "test_builtin_rules_still_advance",
]
started = datetime.now(timezone.utc).isoformat()
head = subprocess.check_output(["git", "-C", str(args.checkout), "rev-parse", "HEAD"], text=True).strip()
environment = {
    "python": sys.version,
    "executable": sys.executable,
    "platform": sys.platform,
    "dependencies": {name: importlib.metadata.version(name) for name in ("pytest", "mdurl")},
}
probe = subprocess.run([sys.executable, "-c", "import markdown_it; print(markdown_it.__file__)"],
                       cwd=args.checkout, capture_output=True, text=True, check=True)
assert str(args.checkout.resolve()).lower() in probe.stdout.lower(), probe.stdout
lines = [f"started_at={started}", f"commit={head}", f"checkout={args.checkout}",
         "environment=" + json.dumps(environment), "import=" + probe.stdout.strip(),
         "The existing test file is unchanged. Each pytest child has a 10 second external timeout."]
results = []
for test in tests:
    command = [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-q", "tests/test_rule_guard.py::" + test]
    lines.append("\ncommand=" + subprocess.list2cmdline(command))
    try:
        child = subprocess.run(command, cwd=args.checkout, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=10)
        result = {"test": test, "exit_code": child.returncode, "timed_out": False}
        lines.extend([child.stdout, child.stderr, f"exit_code={child.returncode}"])
    except subprocess.TimeoutExpired as error:
        result = {"test": test, "exit_code": 124, "timed_out": True}
        for output in (error.stdout, error.stderr):
            if output:
                lines.append(output.decode("utf-8", errors="replace") if isinstance(output, bytes) else output)
        lines.append("TIMEOUT: pytest child was killed after 10 seconds while exercising the real parser entry point.")
    results.append(result)
exit_code = int(any(result["exit_code"] != 0 for result in results))
lines.append("\nresults=" + json.dumps(results))
lines.append(f"aggregate_exit_code={exit_code}")
args.log.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
args.result.write_bytes((json.dumps({"ran_at": started, "commit": head, "environment": environment,
                                   "results": results, "exit_code": exit_code}, indent=2) + "\n").encode("utf-8"))
print(json.dumps({"commit": head, "results": results, "exit_code": exit_code}))
sys.exit(exit_code)
