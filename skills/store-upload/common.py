"""Shared by the store upload scripts: the project, its version and
the credentials folder (see ~/.claude/skills/credentials). Prints no secret."""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import NoReturn, Optional

UPLOADS = "store-uploads.json"


def fail(message: str) -> NoReturn:
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def git_root() -> Path:
    return Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())


def project_root() -> Path:
    root = git_root()
    # A monorepo keeps the Flutter app in a subfolder; take the one we are in, else the only one.
    cwd = Path.cwd()
    for folder in [cwd, *cwd.parents]:
        if (folder / "pubspec.yaml").exists():
            return folder
        if folder == root:
            break
    found = [p.parent for p in root.glob("*/pubspec.yaml")] + ([root] if (root / "pubspec.yaml").exists() else [])
    if len(found) != 1:
        fail("run from the Flutter app's folder: no single pubspec.yaml found")
    return found[0]


def credentials_dir() -> Path:
    return git_root() / ".credentials"


def credential(name: str, what: str) -> Path:
    path = credentials_dir() / name
    if not path.is_file():
        fail(f"missing {path} ({what})")
    return path


def credential_fields(name: str, fields: list[str]) -> dict:
    path = credential(name, "JSON with " + ", ".join(fields))
    try:
        data = json.loads(path.read_text())
    except ValueError:
        fail(f"{path} is not valid JSON")
    missing = [f for f in fields if not data.get(f)]
    if missing:
        fail(f"{path} lacks " + ", ".join(missing))
    return data


def version(app: Path) -> tuple[str, int]:
    match = re.search(r"^version:\s*([0-9][^+\s]*)\+(\d+)", (app / "pubspec.yaml").read_text(), re.M)
    if not match:
        fail("pubspec.yaml has no `version: x.y.z+N`")
    return match.group(1), int(match.group(2))


def _uploads() -> dict:
    path = credentials_dir() / UPLOADS
    return json.loads(path.read_text()) if path.exists() else {}


def check_build_number(store: str, build: int) -> None:
    last = _uploads().get(store, {}).get("build")
    if last is not None and build <= last:
        fail(f"build number {build} is not above the last one uploaded to {store} ({last}); bump pubspec.yaml first")


def record_upload(store: str, name: str, build: int) -> None:
    uploads = _uploads()
    uploads[store] = {"version": name, "build": build}
    (credentials_dir() / UPLOADS).write_text(json.dumps(uploads, indent=2) + "\n")


def run(cmd: list[str], cwd: Path) -> None:
    print("$ " + " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=cwd, check=True)


def add_skip_tests(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--skip-tests", action="store_true",
                        help="upload without running flutter analyze and flutter test first")


def run_tests(app: Path, skip: bool) -> Optional[str]:
    """Stops the upload when the analyzer or a test fails. Returns what was left
    untested, to be printed last, or None when everything ran."""
    if skip:
        print("--skip-tests: no flutter analyze, no flutter test", flush=True)
        return "NOT TESTED: this upload skipped flutter analyze and flutter test (--skip-tests)"
    commands = [["flutter", "analyze", "--no-fatal-infos"]]
    if (app / "test").is_dir():
        commands.append(["flutter", "test"])
    else:
        print(f"no test/ folder in {app}: flutter analyze only", flush=True)
    for cmd in commands:
        try:
            run(cmd, app)
        except subprocess.CalledProcessError:
            fail(f"{' '.join(cmd)} failed (see the output above); nothing was built or uploaded")
    return None if len(commands) == 2 else "no tests ran: the project has no test/ folder"
