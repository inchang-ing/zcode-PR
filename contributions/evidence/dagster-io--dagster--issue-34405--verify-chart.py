import argparse
import importlib.metadata
import json
import platform
import subprocess
from pathlib import Path

import yaml
import yamlrocks


ROOT = Path(__file__).resolve().parent
TEMPLATES = (
    ("daemon", "templates/deployment-daemon.yaml", ()),
    ("webserver", "templates/deployment-webserver.yaml", ()),
    ("read-only-enabled", "templates/deployment-webserver.yaml",
     ("--set", "dagsterWebserver.enableReadOnly=true")),
)


def commands(documents):
    return {
        document["metadata"]["name"]: containers[0]["command"]
        for document in documents if document["kind"] == "Deployment"
        for containers in [document["spec"]["template"]["spec"]["containers"]]
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("revision", choices=("baseline", "head"))
    args = parser.parse_args()
    chart = ROOT / args.revision / "helm/dagster"
    helm = ROOT / "helm.exe"
    version = subprocess.check_output([str(helm), "version", "--short"], text=True).strip()
    print(platform.platform(), f"Python {platform.python_version()}", f"Helm {version}")
    print("PyYAML", importlib.metadata.version("PyYAML"),
          "YAMLrocks", importlib.metadata.version("YAMLrocks"))

    failed = False
    results = {}
    for case, template, flags in TEMPLATES:
        argv = [str(helm), "template", "dagster", str(chart), "--show-only", template, *flags]
        print(subprocess.list2cmdline(argv))
        rendered = subprocess.check_output(argv, encoding="utf-8")
        (ROOT / f"{args.revision}-{case}.yaml").write_bytes(rendered.encode("utf-8"))
        permissive = commands(yaml.safe_load_all(rendered))
        assert len(permissive) == (2 if case == "read-only-enabled" else 1), permissive
        for argv_from_yaml in permissive.values():
            assert len(argv_from_yaml) == 3 and argv_from_yaml[:2] == ["/bin/bash", "-c"]
        results[case] = permissive
        print(case, "PyYAML command", json.dumps(permissive, sort_keys=True))
        try:
            strict = commands(yamlrocks.loads_all(rendered, option=yamlrocks.OPT_PYYAML_COMPAT))
        except yamlrocks.YAMLRocksParseError as error:
            print(case, "YAMLrocks rejected the Helm output", error)
            failed = True
            continue
        assert strict == permissive, (strict, permissive)
        print(case, "YAMLrocks accepted the Helm output with identical command argv")

    (ROOT / f"{args.revision}-commands.json").write_text(
        json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
