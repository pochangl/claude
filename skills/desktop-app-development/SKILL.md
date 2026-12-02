---
name: desktop-app-development
description: Rules for building and testing desktop apps (Tauri, Electron, Flutter desktop, Qt, ...) on the user's own machine. Use when creating, running or testing a desktop GUI app, and at the start of a desktop app project. Triggers on "desktop app", "桌面程式", "Tauri", "Electron", "system tray", "系統匣", "常駐程式", "/desktop-app-development".
user-invocable: true
---

# Desktop App Development

A desktop app runs on the user's real desktop, next to their browser, terminals
and other windows. These rules keep that desktop private while still letting
the app be run and checked.

## At the start of a desktop app project

Early in the project (when it is created, or the first time this skill loads
in a project that lacks them), copy the **Rules** section below into the
project's `CLAUDE.md`, creating the file if needed, so they apply in every
session even when this skill is not loaded. When a rule is added here later,
add it to the `CLAUDE.md` of the desktop projects being worked on as well.

## Rules

### 1. Never screenshot the full screen

The user's desktop holds sensitive information (browser tabs, other apps,
terminals, notifications). Never capture the whole screen or desktop
(`gnome-screenshot` without `-w`, `import -window root`, `scrot`, `xwd -root`,
`screencapture` without a window id, PowerShell full-screen capture, ...).

- Check the app without pictures first: the process is running (`pgrep`), its
  window exists or is gone (`wmctrl -l`, `xdotool search`), the dev log shows
  no errors.
- If a picture is really needed, ask the user first. With their OK, capture
  only the app's own window (by its window id), never the desktop around it.
- If a full-screen capture was taken by mistake, delete every copy right away
  and tell the user.
