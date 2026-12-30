---
name: user-manual
description: Write or update a user manual (使用說明書) for an app or a website, and find the pages the product has outgrown. Triggers on "user manual", "app manual", "web manual", "使用說明書", "說明書", "使用說明", "update the manual", "更新說明書", "哪些說明過期了", "which manual pages are stale", "/user-manual".
user-invocable: true
---

# User Manual

A manual tells the people who use a product what it can do and how. These are
the ideas every manual follows, for an app or a website. Where it is published,
its design, its categories and the accounts to capture with belong in a skill
in the project's own repo; load that one too if there is one.

## Group by feature

- One page per feature, named as the product names it on screen.
- Group pages by what the user wants to do, not by how the code is organized.
- Start with a few features and add more over time. A category appears once it
  has a page; no empty ones.

## Write from the code

Rules, scoring, limits and the way into a screen come from the current code
and from running the product, never from memory. If the code and the screen
disagree, report it instead of choosing one.

Write for the user: what they see and tap, in the product's own words, with no
code names.

## One commit per page

Each page records **one commit**: the version of the product's code the page
was made from.

- It is there for the AI that maintains the manual. Readers never see it: keep
  it in the page's source and out of everything sent to the browser, hidden
  markup included.
- Capture and write from a **clean commit** (`git status` empty), with the
  running product built from it. Otherwise the commit does not describe what
  is in the pictures.
- An update redoes the **whole page**, text and every screenshot, and then
  replaces the commit. Never replace the commit after a partial update.

## Find the stale pages

For each page, find the code behind the screens it shows (the screen, the
widgets or components it uses, and its rules), then see what changed since:

```bash
git -C <product repo> log --oneline <page's commit>..HEAD -- <files>
```

- Nothing listed: the page is current. Leave its commit alone.
- Something listed: read the diff. If it changes what the user sees or does,
  the page is stale; a refactor does not make it so.

## Screenshots

- Use an ordinary user's account, so no admin- or staff-only feature shows.
- Show no other person's data: names, pictures, ids, messages. Choose a screen
  or an account without any, or a test account's own.
- Look at every picture before it goes in.
