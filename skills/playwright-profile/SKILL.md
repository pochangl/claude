---
name: playwright-project-profile
description: Give a project its own persistent Playwright MCP browser profile, so its logins (Google, admin consoles, the app's own accounts) are kept across restarts and no other project can use or lock them. Use when a project needs a Playwright session that keeps state, or when Playwright fails with "Browser is already in use for …/ms-playwright-mcp/profile". Triggers on "獨立的 playwright session", "playwright 要保留狀態", "自己的 google profile", "playwright 被其它專案拿去用", "Browser is already in use", "own playwright profile", "/playwright-project-profile".
user-invocable: true
---

# Playwright Project Profile

## Why

The user-scope `playwright` MCP server points every project at one shared
browser profile (`~/.cache/ms-playwright-mcp/profile`). Only one browser can
hold a profile at a time, so:

- whichever Claude session starts Playwright first locks it, and every other
  project then fails with `Browser is already in use for …/profile`;
- logins made for one project (e.g. a client's Google account) are visible to
  every other project.

The fix is a **local-scope** override of the same server for the project,
pointing at a profile inside the project. Local scope lives in `~/.claude.json`
under that project only: private to this machine, never committed, and it wins
over the user-scope server of the same name. Other projects keep the shared
profile and are unaffected.

## Set it up

Run from anywhere inside the project:

```bash
python3 ~/.claude/skills/playwright-project-profile/setup.py   # or: setup.py <project_root>
```

It is the one place that does the setup, and it is safe to run again:

1. Copies the user-scope `playwright` server (command, args, env), swaps its
   `--user-data-dir` for `<project>/.playwright-mcp/profile`, and adds it with
   `claude mcp add-json -s local playwright …`.
2. Creates `.playwright-mcp/profile` with mode `700` (owner only).
3. Writes `.playwright-mcp/.gitignore` containing `*`, so the folder ignores
   itself (snapshots, logs and the profile never reach git) and the project's
   own `.gitignore` is left alone.

Check it with `claude mcp get playwright`: expect `Scope: Local config` and
the project path in `Args`.

## Then tell the user

- **Restart Claude Code** in this project: a running session keeps its old
  Playwright connection until it restarts.
- The new profile starts empty: **sign in once** in the Playwright window
  (the user types passwords and 2FA themselves). From then on the state stays.
- **One session at a time per project.** Two Claude sessions open in the same
  project share this profile, and the second cannot open the browser while the
  first holds it. A profile per session would avoid that but loses its login
  when the session ends, which defeats keeping state.

## Credentials on disk

Playwright MCP saves page snapshots and console logs into `.playwright-mcp/`.
A page that displays a secret (an OAuth client secret, an API key) lands there
as plain text. After such a page, find the files by name only, without reading
them, and delete them:

```bash
grep -lE '<pattern of the secret, e.g. GOCSPX>' .playwright-mcp/*.yml .playwright-mcp/*.log
```

## Undo

```bash
claude mcp remove -s local playwright    # back to the shared user-scope profile
rm -rf .playwright-mcp/profile           # drops the project's saved logins
```
