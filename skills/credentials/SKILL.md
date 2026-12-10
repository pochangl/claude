---
name: credentials
description: Where a project's service credentials live — <repo>/.credentials/, a folder that ignores itself in git and that Claude's permission rules deny reading — and how a skill or script uses them without Claude ever seeing them. Use whenever a task needs an API key, service-account file, keystore or token for any service (App Store Connect, Google Play, a cloud provider, a third-party API). Triggers on "credential", "API key", "service account", "keystore", "金鑰", "憑證放哪", "/credentials".
---

# Credentials

## Why

A key pasted into chat or read by Claude ends up in a transcript; a key in the
repo ends up in git. Every service's credential for a project goes in one place
instead, which git ignores and Claude cannot read, and only scripts open it.

## The folder

`<repo>/.credentials/`, one per project:

- **Self-ignored**: it holds a `.gitignore` of `*`, so nothing in it reaches
  git and the repo's own `.gitignore` is left alone.
- **Claude-denied**: `~/.claude/settings.json` denies `Read` and `Edit` on
  `**/.credentials/**`.
- **Mode 700**.

Create it (safe to run again; it also reports which named files exist):

```bash
bash ~/.claude/skills/credentials/init.sh [file ...]
```

## Naming

One flat folder; a file is named after its service and what it is, in
kebab-case: `<service>.<ext>` for the key itself and `<service>.json` for the
fields that go with it (ids, aliases, passwords), e.g. `app-store-connect.p8` +
`app-store-connect.json`. A skill that uses a credential lists its files, what
each holds and where the user gets it. Files in use:

| File | Service | Used by |
|---|---|---|
| `app-store-connect.p8`, `app-store-connect.json` | App Store Connect API | `store-upload` |
| `google-play.json` | Google Play Developer API (service account) | `store-upload` (planned) |
| `upload-keystore.jks`, `upload-keystore.json` | Android upload signing key | `store-upload` (planned) |
| `store-uploads.json` | not a secret: the last build number uploaded per store, written by the scripts | `store-upload` |

Add a row when a new skill starts using a file here.

## Rules

- **Never open, print, copy, `cat`, `grep` or `head` a file in `.credentials/`**,
  and never pass its contents through a command line; scripts read the files
  themselves and print no secret.
- A missing or malformed file: tell the user which file, what it must hold and
  where to get it, then stop until they say it is in place. Never ask for the
  secret in chat.
- Never move a credential out of the folder or into an artifact, commit,
  message or log.
