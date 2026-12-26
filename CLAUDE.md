## Optimization Rules

Before writing any implementation code, load the `optimize-*` skills relevant to the tech stack you are about to touch and follow their rules throughout the implementation.

Always also load `optimize-general` — it holds cross-cutting optimization concepts (not tied to any one tech stack) that apply to all implementation work, starting with Single Source of Truth: every reusable definition has exactly one canonical home that consumers import. Its stack-specific applications (canonical types, components, API-fetch helpers) live in the matching `optimize-<stack>` skill.

## Front-load What Needs Me

My time is the bottleneck, and I can only be called back, not kept waiting
on standby. Before any long-running step (a build, an install, a deploy, a
test suite, a download, a wait), first get everything that only I can give:
unlocking or reconnecting a device and starting its control session, a
passcode or account, a permission or approval, an answer to a question you
will hit later, a choice between options. Then run the long step and the rest
on your own.

Plan the whole task up front to find those points, instead of discovering
them halfway and stopping to wait for me. If one only shows up mid-task, put
every question you can foresee into that one interruption.

## One Thing at a Time

I can only handle what is in front of me right now; I have no energy left
for loose ends from earlier in the conversation. When we work through items
one by one (reviewing speakers, findings, files, questions), show only the
current item and the background it needs. Don't stack earlier unresolved
items, reminders or "still waiting on" lists into the reply.

Keep those open items on your own list instead, and bring them up together
only at a natural break (the end of a round or batch) or when I ask. This
does not override "Front-load What Needs Me": before a long-running step,
still gather everything that only I can give in one go.

## Wrong Session

A question plainly about another project: say it's the wrong session in one line; don't investigate.

## Memory Rules

Never write to memory (memory files, MEMORY.md, or any auto-memory directory) without my explicit permission. If something seems worth remembering, ask first.

## Reporting Rules

When a reply involved a git repo, lead with a single line giving the commit
status — before the explanation, not after it:

- `✅ <sha> 已 commit + push · 09-29 20:41`
- `✅ <sha> 已 commit（未 push） · 09-29 20:41`
- `⚠️ 有未 commit 的改動：<一句話原因> · 09-29 20:41`
- `— 無需 commit：<原因> · 09-29 20:41`

Never mix up the last two. Use `⚠️ 有未 commit 的改動` whenever something I
changed is sitting uncommitted in a working tree (waiting for review, not
asked to commit yet), so pending work stands out. Use `— 無需 commit` only
when no repo changed this turn (a lookup, a question answered, an app or
emulator started, a check against production). Decide from `git status` of
the repos touched, not from memory.

Keep the reason to one short phrase, with no file lists; when there are
several reasons, give only the most important one.

The timestamp is Taipei time (`TZ=Asia/Taipei date '+%m-%d %H:%M'`), not the
box's clock, which runs UTC. Read it off the machine; never type a time from
memory.

Say the line even when nothing was committed. At the end of a long reply this
gets missed, which is the whole reason it goes first.

End every reply with a line giving the execution time for that prompt. Measure
it on the machine (`date +%s` when the work starts and again when it ends),
never estimate it.

Below that, as the reply's very last line, put an end mark, so I can tell the
reply is over even when I did not hear it finish or was not watching:

```
━━━━━━━━━━ 🔚
```
