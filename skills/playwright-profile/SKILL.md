---
name: playwright-profile
description: Open a named Playwright browser profile that is shared by every project of this user and keeps its logins (Google, admin consoles, an app's own accounts). Use when the user names the profile to use, wants a browser login kept, or when the Playwright MCP fails with "Browser is already in use for …/ms-playwright-mcp/profile". Triggers on "用 <name> 的 playwright profile", "用 <name> 的 playwright", "開 <name> 的 playwright", "playwright 要保留狀態", "有哪些 playwright profile", "Browser is already in use", "use the <name> playwright profile", "/playwright-profile".
user-invocable: true
---

# Playwright Profile

Profiles belong to the user, not to a project: `~/.playwright-profiles/<name>`.
Any project opens one by name, with no per-project setup and no restart of
Claude Code.

## Open the one the user named

```bash
python3 ~/.claude/skills/playwright-profile/pw.py list
python3 ~/.claude/skills/playwright-profile/pw.py <name> open [url]
```

- A window opens on the user's screen. If the profile is already open, even
  from another Claude session, that window is reused and the url gets a new tab.
- If the name does not exist the command stops and lists the existing ones.
  A near match is probably a typo or mishearing: ask. Add `--new` only when the
  user wants a new profile.
- A new profile starts empty: the user signs in once in the window, typing
  passwords and 2FA themselves.

## Drive it

Use `pw.py <name> <command>` for everything in that browser. The
`mcp__playwright__*` tools control a **different** browser (the shared default
profile), so do not use them for a named profile.

```bash
pw.py <name> snapshot                          # page content with element refs
pw.py <name> click e15
pw.py <name> fill e20 "text"
pw.py <name> screenshot --filename=/abs/path.png
pw.py <name> --help                            # all commands
```

- **Use absolute paths** for screenshots and uploads: commands run from
  `~/.playwright-profiles/.work`, not from the project.
- Snapshot links in the output (`.playwright-cli/….yml`) are relative to that
  same folder.
- Two sessions using one profile share its tabs. If other tabs are open, leave
  them alone.
- Leave the window open when done unless the user asks to close it
  (`pw.py <name> close`). Logins are kept either way.

## Credentials on disk

Page snapshots are saved in `~/.playwright-profiles/.work/.playwright-cli/`. A
page that displays a secret (an OAuth client secret, an API key) lands there as
plain text. After such a page, find the files by name only, without reading
them, and delete them:

```bash
grep -rlE '<pattern of the secret, e.g. GOCSPX>' ~/.playwright-profiles/.work/.playwright-cli
```
