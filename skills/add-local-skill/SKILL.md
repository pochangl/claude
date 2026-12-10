---
name: add-local-skill
description: Create a skill that belongs to this machine and this project only — in the repo's .claude/skills/, ignoring itself so it never reaches git. Use for project know-how that is private or machine-specific (test accounts, device ids, local paths, a client's details). Triggers on "local skill", "只有這台機器用的 skill", "這個專案自己的 skill 但不要進 git", "不要 commit 的 skill", "/add-local-skill".
---

# Add Local Skill

## Why

Some skills fit neither place a skill usually goes:

- **The repo's `.claude/skills/`, committed** — everyone who clones the repo gets
  it, so anything private or tied to this machine (accounts, device ids, hosts,
  local paths, a client's details) would be published.
- **`~/.claude/skills/`, global** — every project loads it, so its triggers
  fire in projects it has nothing to do with, and `~/.claude` is itself a repo
  pushed to GitHub, so private content leaks there too.

A local skill lives in the repo's `.claude/skills/<name>/`, so only this
project loads it, and carries a `.gitignore` holding `*`, so the folder ignores
itself: nothing in it reaches git and the repo's own `.gitignore` is left alone.

## Create one

```bash
python3 ~/.claude/skills/add-local-skill/setup.py <name> [project_root]
```

`project_root` defaults to the git top-level of the current directory. The
script is the one place that does the setup, and it is safe to run again:

1. Refuses if `.claude/skills/<name>/` already has files tracked by git (that
   skill is shared; making it local would hide later edits from the team), and
   warns when a global skill of the same name exists in `~/.claude/skills/`.
2. Creates `.claude/skills/<name>/` and writes its `.gitignore` (`*`).
3. Writes a `SKILL.md` stub (frontmatter, `## Why`, `## Steps`) only if none exists.
4. Checks with `git check-ignore` that `SKILL.md` is really ignored.

Then fill in the `SKILL.md`: a `description` with concrete triggers, a **Why**
section saying what makes it local, and the steps. Put helper scripts and data
files beside it; they are ignored too.

## Rules

- **Never** add the skill to the repo's `.gitignore`; the folder's own
  `.gitignore` is the only thing hiding it.
- Content that is fine to share belongs in a committed project skill instead;
  content useful to every project belongs in `~/.claude/skills/`. Use a local
  skill only for what is both project-specific and private to this machine.
- A local skill is not backed up anywhere. If losing it would hurt, tell the
  user.
- Tell the user a running session may need a restart to see a new skill.
