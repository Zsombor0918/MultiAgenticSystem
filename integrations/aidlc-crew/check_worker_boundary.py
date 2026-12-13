"""Offline P0 diagnostic for the pinned Crew Linux launcher. Uses synthetic files only."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

CHILD = """
import json, os, pathlib, sys, subprocess

def check(root):
    root = pathlib.Path(root)
    try:
        read = (root / "fixture").read_text() == "marker"
    except OSError:
        read = False
    try:
        (root / "output").write_text("child")
        write = True
    except OSError:
        write = False
    return dict(read=read, write=write)

report = dict(ns=os.readlink("/proc/self/ns/mnt"), net=os.readlink("/proc/self/ns/net"),
              paths=[check(p) for p in sys.argv[1:]])
if os.path.isfile("/usr/bin/bwrap") and os.path.isfile("/usr/bin/true"):
    args = ["/usr/bin/bwrap", "--unshare-all"]
    for directory in ["/usr", "/lib", "/lib64"]:
        if os.path.isdir(directory):
            args.extend(["--ro-bind", directory, directory])
    nested = subprocess.run([*args, "/usr/bin/true"], capture_output=True, text=True, timeout=10)
    report["nested"] = [nested.returncode, nested.stderr.strip()[:160]]
print(json.dumps(report))
"""


def main() -> int:
    if sys.platform != "linux":
        raise SystemExit("Linux mount namespaces required")
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp).resolve()
        os.environ.update(HOME=str(base), KIROCREW_HOME=str(base / "crew"))
        from kiro_crew import __version__, sandbox
        from kiro_crew.config.loader_document import update_config_locked
        from kiro_crew.config.loader_locations import config_path

        if __version__ != "0.13.0" or not sandbox.userns_available():
            raise SystemExit("Crew 0.13.0 with Linux namespace support required")
        config = config_path()
        if config.resolve().parent != base / "crew":
            raise SystemExit("Refusing to touch a non-fixture configuration")
        config.parent.mkdir(exist_ok=True)
        repo = base / "project"
        private = repo / "other-intent"
        neighbor = base / "other-project"
        scratch = base / "scratch"
        targets = [repo, private, neighbor, scratch]
        for folder in targets:
            folder.mkdir()
            (folder / "fixture").write_text("marker")

        for name, readonly, hidden in [
            ("strict", [], []),
            ("readonly", [repo], []),
            ("scoped", [repo], [private]),
            ("masked", [], [repo]),
            ("sealed", [], [repo]),
        ]:
            settings = {"sandbox_readonly_paths": list(map(str, readonly))}
            update_config_locked(config, mutate=lambda _: {"agent": settings})
            argv = sandbox.namespace_argv(
                [sys.executable, "-I", "-S", "-c", CHILD, *map(str, targets)],
                "strict",
                seal_hidden_dirs=name == "sealed",
                extra_hidden_dirs=tuple(map(str, hidden)),
            )
            p = subprocess.run(argv, capture_output=True, text=True, timeout=30, cwd=repo)
            if p.returncode:
                raise SystemExit(f"{name}: launcher failed: {p.stderr[-500:]}")
            data = json.loads(p.stdout)
            if data["ns"] == os.readlink("/proc/self/ns/mnt"):
                raise SystemExit("No mount namespace separation")
            results = {}
            for folder, result in zip(targets, data["paths"], strict=True):
                marker = folder / "output"
                result["persisted"] = marker.exists() and marker.read_text() == "child"
                marker.unlink(missing_ok=True)
                results[folder.name] = result
            if not all(results[scratch.name].values()):
                raise SystemExit("Invalid control: scratch unavailable")
            print(json.dumps(dict(case=name, files=results, nested=data.get("nested"),
                                  shared_network=data["net"] == os.readlink("/proc/self/ns/net"))))
            if name == "sealed":
                if any(any(results[d.name].values()) for d in (repo, private, neighbor)):
                    print("STOP: sealed project alone does not isolate a worker", file=sys.stderr)
                    return 2
        print("File probes passed. Further P0 checks required.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
