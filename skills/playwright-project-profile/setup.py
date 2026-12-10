#!/usr/bin/env python3
"""Give the current project its own persistent Playwright MCP browser profile.

Copies the user-scope `playwright` MCP server from ~/.claude.json and re-adds it
at local scope (private to this project, never in git) with
--user-data-dir=<project>/.playwright-mcp/profile. Creates that folder (mode 700)
and drops a `*` .gitignore into .playwright-mcp/ so it ignores itself. Safe to run again.

Usage: setup.py [project_root]   (default: git top-level of the cwd, else cwd)
"""
import json
import os
import subprocess
import sys

SERVER_NAME = "playwright"
STATE_DIR = ".playwright-mcp"
PROFILE_DIR = f"{STATE_DIR}/profile"
DATA_DIR_FLAG = "--user-data-dir"
CLAUDE_CONFIG = os.path.expanduser("~/.claude.json")


def project_root() -> str:
    if len(sys.argv) > 1:
        return os.path.abspath(sys.argv[1])
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--show-toplevel"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except subprocess.CalledProcessError:
        return os.getcwd()


def main() -> None:
    root = project_root()
    profile = os.path.join(root, PROFILE_DIR)

    config = json.load(open(CLAUDE_CONFIG))
    local = config.get("projects", {}).get(root, {}).get("mcpServers", {}).get(SERVER_NAME)
    if local and f"{DATA_DIR_FLAG}={profile}" in local.get("args", []):
        print(f"• already set up: {SERVER_NAME} uses {profile}")
    else:
        base = config.get("mcpServers", {}).get(SERVER_NAME)
        if not base:
            sys.exit(f"✗ no user-scope '{SERVER_NAME}' MCP server in {CLAUDE_CONFIG} to copy from")
        server = dict(base)
        server["args"] = [a for a in base.get("args", []) if not a.startswith(DATA_DIR_FLAG)]
        server["args"].append(f"{DATA_DIR_FLAG}={profile}")
        if local:
            subprocess.run(["claude", "mcp", "remove", "-s", "local", SERVER_NAME], cwd=root, check=True,
                           stdout=subprocess.DEVNULL)
        subprocess.run(["claude", "mcp", "add-json", "-s", "local", SERVER_NAME, json.dumps(server)],
                       cwd=root, check=True)
        print(f"✓ {SERVER_NAME} (local scope) now uses {profile}")

    os.makedirs(profile, exist_ok=True)
    os.chmod(os.path.join(root, STATE_DIR), 0o700)
    os.chmod(profile, 0o700)

    # Self-ignoring folder: nothing inside it (snapshots, logs, the profile) ever reaches git,
    # without touching the project's own .gitignore.
    with open(os.path.join(root, STATE_DIR, ".gitignore"), "w") as f:
        f.write("*\n")
    print("→ restart Claude Code in this project, then sign in once in the Playwright window")


if __name__ == "__main__":
    main()
