#!/usr/bin/env python3
"""Create a machine- and project-local skill: <project>/.claude/skills/<name>/ with a `*`
.gitignore so the folder ignores itself, plus a SKILL.md stub if there is none. Safe to run again.

Usage: setup.py <name> [project_root]   (default: git top-level of the cwd)
"""
import os
import re
import subprocess
import sys

SKILLS_DIR = ".claude/skills"
GLOBAL_SKILLS_DIR = os.path.expanduser("~/.claude/skills")
SKILL_FILE = "SKILL.md"
NAME_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]*$")

STUB = """---
name: {name}
description: TODO what it does and when to use it. Triggers on "TODO", "/{name}".
---

# {title}

## Why

Local to this machine and this project (ignored by git): TODO what makes it private.

## Steps

TODO
"""


def project_root(argv: list[str]) -> str:
    if len(argv) > 2:
        return os.path.abspath(argv[2])
    return git(os.getcwd(), "rev-parse", "--show-toplevel").strip()


def git(root: str, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"✗ git {args[0]} failed in {root}: {result.stderr.strip()}")
    return result.stdout


def tracked_files(root: str, path: str) -> list[str]:
    return git(root, "ls-files", "--", path).split()


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    name = sys.argv[1]
    if not NAME_PATTERN.match(name):
        sys.exit(f"✗ skill name must be lowercase letters, digits and dashes: {name!r}")

    root = project_root(sys.argv)
    rel = os.path.join(SKILLS_DIR, name)
    folder = os.path.join(root, rel)

    if tracked := tracked_files(root, rel):
        sys.exit(f"✗ {rel} is already shared through git ({len(tracked)} tracked files); not making it local")
    if os.path.isdir(os.path.join(GLOBAL_SKILLS_DIR, name)):
        print(f"! a global skill '{name}' exists in {GLOBAL_SKILLS_DIR}; consider another name")

    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, ".gitignore"), "w") as f:
        f.write("*\n")

    rel_skill = os.path.join(rel, SKILL_FILE)
    skill = os.path.join(root, rel_skill)
    if os.path.exists(skill):
        print(f"• {SKILL_FILE} already exists, left as is")
    else:
        with open(skill, "w") as f:
            f.write(STUB.format(name=name, title=name.replace("-", " ").title()))
        print(f"✓ wrote {rel_skill}")

    check = subprocess.run(["git", "check-ignore", "-q", rel_skill], cwd=root, capture_output=True, text=True)
    if check.returncode == 1:
        sys.exit(f"✗ {rel_skill} is not ignored by git; check for a negating rule")
    if check.returncode != 0:
        sys.exit(f"✗ git check-ignore failed in {root}: {check.stderr.strip()}")
    print(f"✓ {rel} is local: ignored by git through its own .gitignore")


if __name__ == "__main__":
    main()
