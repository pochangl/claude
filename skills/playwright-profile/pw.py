#!/usr/bin/env python3
"""Open and drive named Playwright browser profiles shared by every project of this user.

Usage:
  pw.py list                        profiles, and which are open now
  pw.py <name> open [url] [--new]   open the profile's window, or reuse it if already open
                                    (--new is required to create a profile)
  pw.py <name> <command> [args...]  any other playwright-cli command: snapshot, click, close...

Each profile lives in ~/.playwright-profiles/<name>. Commands run from one fixed folder, so a
browser is found from any project and page snapshots never land in a project's repo.
"""
import json
import os
import re
import subprocess
import sys

CLI_PACKAGE = "@playwright/cli@0.1.26"
PROFILES_DIR = os.path.expanduser("~/.playwright-profiles")
WORK_DIR = os.path.join(PROFILES_DIR, ".work")
NAME_PATTERN = re.compile(r"[a-z0-9][a-z0-9_-]*")
NEW_FLAG = "--new"
# Uploads and screenshots use paths in the calling project, outside WORK_DIR.
CLI_ENV = {**os.environ, "PLAYWRIGHT_MCP_ALLOW_UNRESTRICTED_FILE_ACCESS": "true"}


def cli(*args: str, capture: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(["npx", "-y", CLI_PACKAGE, *args], cwd=WORK_DIR, env=CLI_ENV,
                          text=True, stdout=subprocess.PIPE if capture else None)


def profiles() -> list[str]:
    return sorted(n for n in os.listdir(PROFILES_DIR) if NAME_PATTERN.fullmatch(n))


def open_names() -> set[str]:
    result = cli("list", "--json", capture=True)
    if result.returncode != 0:
        sys.exit(f"✗ could not list browsers: {result.stdout}")
    return {b["name"] for b in json.loads(result.stdout)["browsers"] if b["status"] == "open"}


def open_profile(name: str, args: list[str]) -> int:
    create = NEW_FLAG in args
    args = [a for a in args if a != NEW_FLAG]
    path = os.path.join(PROFILES_DIR, name)
    if not os.path.isdir(path):
        if not create:
            sys.exit(f"✗ no profile '{name}'. Existing: {', '.join(profiles()) or 'none'}. "
                     f"Add {NEW_FLAG} to create it.")
        os.mkdir(path, 0o700)
    if name in open_names():
        # `open` would restart the browser and drop the tabs another session may be using.
        print(f"• '{name}' is already open, reusing it")
        return cli(f"-s={name}", *(["tab-new", *args] if args else ["tab-list"])).returncode
    return cli(f"-s={name}", "open", "--headed", "--browser=chrome", f"--profile={path}", *args).returncode


def main() -> int:
    os.makedirs(WORK_DIR, mode=0o700, exist_ok=True)
    os.chmod(PROFILES_DIR, 0o700)
    args = sys.argv[1:]
    if args == ["list"]:
        opened = open_names()
        for name in profiles():
            print(f"{name}{'  (open)' if name in opened else ''}")
        return 0
    if len(args) < 2 or not NAME_PATTERN.fullmatch(args[0]) or args[0] == "list":
        sys.exit(__doc__)
    name, command, *rest = args
    if command == "open":
        return open_profile(name, rest)
    return cli(f"-s={name}", command, *rest).returncode


if __name__ == "__main__":
    sys.exit(main())
