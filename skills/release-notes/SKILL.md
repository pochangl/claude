---
name: release-notes
description: Generate user-facing release notes spanning one or more version bumps. Triggers on "release note", "release notes", "changelog", "/release-notes", or any request to summarize what changed between two versions for end users.
user-invocable: true
---

# Release Notes Skill

Generate a single short consolidated list of user-facing highlights — not a per-version commit breakdown.

## Why

End users receive a multi-version range as one release. Long per-version lists with refactors and internal changes don't get read.

## Procedure

1. Identify the commit range. If the project uses `version:` in `pubspec.yaml` or similar, walk `git log` on that file to find the SHA at each version. Range is `<from_version_prev_bump>..<to_version_bump>`.
   - For a store release, `<from_version>` is the **most recent release the store approved**, not the previous bump: a rejected release never reached users, so its changes still need telling. For Google Play, see `store-upload`'s "Google Play release notes" for where to look.
2. Run `git log --oneline <range>` to see all commits in the range.
3. Filter and group:
   - Drop pure refactors, chores, version bumps, internal-only changes.
   - Drop behavior/interaction tweaks to existing features (e.g. tap-to-enter instead of confirm, moving or renaming a section). Only new capabilities are worth a bullet.
   - Group related commits into a single bullet (e.g. multiple badge additions → one bullet).
   - Keep `feat:` commits that add something new, and user-visible `fix:` commits.
4. Write ~3 bullets, in the app's UI language (check `CLAUDE.md` or recent strings — Traditional Chinese for zh-TW apps, English for English apps, etc.). One short line each — name the feature, skip the rationale, the sub-steps, and the "更方便/更清楚" style justification.
5. Lead with a single header line naming the final version only (e.g. `**3.8.25 更新**`), not each sub-version.
6. Don't say which sub-version shipped which feature.

## Output Format

The reply has three parts, in this order:

1. One line stating the range covered, e.g. `範圍是 3.9.31 之後到 3.9.35 的所有改動。`
2. The note itself inside a fenced code block, so it can be copied whole into the store listing:

   ````
   ```
   **<final-version> 更新**
   - <highlight 1>
   - <highlight 2>
   - <highlight 3>
   ```
   ````

3. One short paragraph after the block naming what was left out (the adjustments to existing features, in a parenthesised list of a few words each) and saying more bullets can be added on request.

Nothing else goes inside the code block: the range line and the left-out paragraph stay outside it.

## What NOT to Do

- Don't list every commit.
- Don't split by sub-version.
- Don't include refactors, dependency bumps, or internal-only changes.
- Don't include behavior adjustments to existing features — only new things.
- Don't write more than ~3 bullets unless the user explicitly asks for more detail.
- Don't pad a bullet with explanation, sub-details, or benefit claims — one clause is enough.
- Don't translate commit messages literally — rewrite from the user's perspective.
