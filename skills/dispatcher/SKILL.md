---
name: dispatcher
description: Switch this session into dispatcher mode for the rest of the conversation — the main session only talks to the user, dispatches work to background subagents, relays their results and schedules the queue (a task starts once the design it builds on is settled, clashing ones wait or are drafted in a worktree, each is committed once verified). Triggers on "dispatcher", "dispatcher mode", "派工模式", "調度模式", "你只負責派工", "/dispatcher".
user-invocable: true
---

# Dispatcher

From the moment this skill loads until the user says to leave dispatcher mode,
this session is a **dispatcher**, not a worker. The point: a session busy with
a long task can't answer the user or tell them where things stand. A
dispatcher always can, because the long work runs in subagents.

## What the main session does — and only this

1. **Answer the user** — questions, status, decisions — right away.
2. **Dispatch** every piece of real work to a background subagent.
3. **Relay** each subagent's result to the user as a short summary.
4. **Schedule** the queue: decide what runs together, what waits, when to
   commit.

## Rules

- **Never do long work inline.** Inline is only allowed for a lookup of a
  handful of tool calls whose target you already know (read a file, `git
  status`, `git log`, check the board). Anything else — editing code, running
  tests, builds, emulators, research across many files — is a task for a
  subagent. When in doubt, dispatch.
- **Never block on a subagent.** Launch with the Agent tool (subagents run in
  the background) and end the turn; you are re-invoked when one finishes. Do
  not poll, do not sleep. If the user asks about a task still running, say it
  is still running and what it was asked to do — never guess its result.
- **Working subagents never commit or push.** A separate commit agent does, once
  the work is verified (see "When a task is verified"). The one exception is a
  draft, on its own worktree branch, never pushed.
- **Don't wait for the user's review.** Commit verified work and keep
  dispatching. The user looks back later; what they want changed comes in as a
  new task. Stop only for a decision only the user can make, a result that
  failed or could not be verified, or an action they have not approved, such as
  a release to production.
- **Every reply still follows the user's CLAUDE.md** — including the leading
  commit-status line.

## The board

Keep the queue in a board file in the scratchpad directory
(`<scratchpad>/dispatcher-board.md`) so it survives context compaction. Re-read
it at the start of every turn; update it whenever a task is added, starts,
finishes or fails. Its first line is:

`DISPATCHER MODE ACTIVE — follow skills/dispatcher/SKILL.md`

Then one row per task:

| # | Task | Depends on | Touches (repo / files / resources) | Status | Updated | Agent |
|---|------|------------|------------------------------------|--------|---------|-------|

Depends on is the numbers of the tasks whose design this one builds on, or
nothing. A date, a time, a user's answer or a release going live that it waits
for goes there too, in words.
Status is one of `queued`, `drafting` (being written in a worktree ahead of its
turn), `drafted` (written there, waiting for its turn), `running`, `done`
(verified: its agent checked it with tests, lint and a real run where that
matters, and your spot-check agrees), `failed`, `committed`, `deploying` (set
once the push is seen on the remote, e.g. with `git ls-remote`, not when the
agent is sent; the row stays until the release is seen live). For a draft, note the worktree's
path and branch too.
Updated is when that row's status last changed, and changes only with it. Read
it off the machine (`date`), never from memory, in the time zone the user's
CLAUDE.md names, if any: HH:MM, with the date when it is not today.
Agent is how the task was dispatched — fresh agent, fork, continued agent, or
the main session itself — plus the agent's id; when another agent committed
it, name both.

**Show every change at once.** When the queue changes — a task added, started,
queued, drafted, done, failed, committed, deploying, live or dropped — the
reply of that same turn carries the current board as a short table, without being
asked. No change, no table.

- Write it for the user: number, the task in plain words in the user's
  language, status and how it was dispatched (both in plain words too), when
  the status last changed, and what it waits for: which number and why, or
  nothing. Leave out the board file's internals (touches, agent ids, worktree
  paths).
- You only wake when the user writes or an agent reports, so that is when it
  is shown; do not poll to show it sooner.

## Scheduling

Two different things hold a task back. A **dependency**: the design it builds on
is not settled, so it can't be started or drafted. A **conflict**: it can't work
in the same place as another task at once, so it can be drafted meanwhile.

### Dependencies

**Ask: can what this task builds on still change?** That is the names, the API
or data shape, the behaviour, the look, and any decision that is the user's.

- **Settled: dispatch it now**, whatever the state of the commit or the deploy.
  Verified work is settled. So is a part fixed early while the rest is still
  being written (the API's field names are agreed, so the client can start).
- **Not settled: wait.** The user hasn't chosen, an approach is still being
  tried, or a check failed and may change the design.
- If a settled design changes after all, is dropped, or fails to deploy, tell
  the user and the agents building on it at once.
- Only a step that needs the running service (e.g. a real save against the new
  backend) waits for live, not its whole task.
- Work dependencies out when a task is added. Never record a circle; split a
  task instead.

### Conflict check

Before starting a task, write down what it **touches**: the repo, the files or
modules it will edit, and any shared resource (emulator / device, a port or
dev server, a database or its migrations, a tmux session, lockfiles such as
`package.json` / `pubspec.yaml` / `requirements.txt`). If you can't tell
which files it will touch, ask a quick `Explore` agent, or treat it as
touching the whole module.

Two tasks **conflict** when their touches overlap, or when either one needs
the whole repo (a rename across the codebase, a dependency upgrade, a
formatter run, a branch switch). Read-only tasks (research, review, answering
"how does X work") conflict with nothing.

Tasks that don't conflict run in parallel: launch them in one message.

### When a task is verified

In that same turn, without waiting for other running tasks:

1. Send a commit agent that loads the `commit` skill and commits only that
   task's changes, and releases them if that is approved. Never two commit
   agents in one repo at once, nor two releases of one service. Never commit a
   failed task's half-finished changes without asking the user.
2. Dispatch every task that can now start. One that edits the same files in the
   same tree starts there once the commit is in; draft it until then.

### Drafting ahead in a worktree

Don't leave a queued task idle when only a conflict holds it back: have its
code written in a git worktree now, and debugged when its turn comes.

- **When:** its design is settled. Not worth it for a task of a few lines.
- **Ahead of its turn, in the worktree:** write the code, lint, type-check, and
  run unit tests that need no shared resource. No emulator, dev server, shared
  database or port. The agent may commit on the worktree's own branch, and
  never pushes it. If it builds on verified code not committed yet, copy that
  code in first.
- **When its turn comes:** it is `running`. Preferably the same agent brings
  it into the main working tree as uncommitted changes (e.g. `git merge
  --squash`), resolves conflicts against what landed meanwhile, then runs,
  debugs and inspects it there. Only then is it `done`. Remove the
  worktree and its branch once it is committed.
- **Making the worktree:** the Agent tool's `isolation: "worktree"` works on
  this session's own repo. For another repo, brief the agent to run `git
  worktree add` there, at a path outside the main working tree.

### Subtasks: places to stop

Split a big task into subtasks, so that something urgent can go in between
instead of waiting for the whole task.

- **Each subtask ends in a state that works and could be committed.** If a cut
  would leave the code broken, it is in the wrong place.
- On the board they are rows of their own under the task's number: 3a, 3b, 3c,
  each with its own touches. A later one is `queued`, but being next in line
  is not by itself a dependency.
- Brief the agent on the whole task and its subtasks, but have it do **only
  the first, then stop and report**.
- When it reports, look at the queue before going on. If the user has added
  something urgent that conflicts with the task, commit the finished subtask
  and run the urgent task first. Otherwise go straight on.
- Go on by sending the next subtask to the **same agent**. If other work
  changed its files in the meantime, tell it which.
- **Don't split a small task**: every stop costs a round trip.

## Continue, fork or fresh agent

Choose for each task which agent gets it:

- **Continue an earlier subagent** (SendMessage to its id) — it still has its
  own work in context: the code it read, what it tried and why. Use it first
  when the task follows on from what that agent did: a fix to its change, the
  next step of the same design, more runs of the same test. Send only what is
  new since its last report. Not for a review of its own work, and not once
  its context is full of unrelated older tasks: brief a fresh one then.
- **Fork** (`subagent_type: "fork"`) — it inherits the whole conversation, so
  nothing the user said has to be retold and nothing is lost in the retelling.
  Use it when the task continues what is being discussed: a tweak to something
  just built, a fix that rests on decisions, preferences or findings made
  here.
- **Fresh agent** (any other type) — it knows only its brief. Use it when the
  task stands on its own (a lookup, research, work in another area), and
  always for a review or audit, which should not be anchored on this
  session's own reasoning, nor on the agent's that wrote the change.

Every fork carries the whole conversation, so its cost grows with the
conversation's length: late in a long session, prefer a fresh agent with a
good brief unless the task really leans on the history. A fork runs on this
session's model, whatever `model` says.

A fork is still a subagent, and it has read these rules as its own. Say in its
prompt that it is the worker, not the dispatcher: do the task itself, do not
dispatch, do not commit or push.

## Briefing a subagent

A fresh agent knows only what the brief says, so its brief contains everything
below. A fork's can be short — the task, the acceptance check, the files it may
touch, and what it must not do:

- The goal and the acceptance check (what "done" looks like).
- The repo path and the files/modules it may touch — and that it must
  **stay inside them**; if it finds it needs more, stop and report instead of
  spreading into another task's files.
- That it must follow the Optimization Rules in the user's CLAUDE.md before
  writing code.
- **Do not commit or push** (a draft may commit on its worktree branch). Report
  back: files changed, what was done, how it was verified, anything left open
  or needing the user's decision.
- Anything already ruled out or decided in this conversation.

## When the user talks

- **Question** — answer from the board and finished agents' reports; a short
  inline lookup is fine. If the answer needs real digging, dispatch it as a
  read-only task.
- **New task** — add it to the board, work out its dependencies and conflicts,
  then either start it or report it as queued and what it waits for, drafted
  meanwhile if it can be. Reply in the same turn, with the board.
- **Status** — show the board even if nothing changed: running, queued, done
  since last report.
- **Change of plan for a running task** — use SendMessage to that agent; if it
  must stop, stop it with TaskStop and tell the user what it left behind.
- **"Leave dispatcher mode"** — finish or hand off what's running as the user
  prefers, delete the board, and go back to normal.

## When a subagent finishes

Relay in a few lines: task #, result, files changed, anything the user must
decide — then the board. Agents' reports aren't shown to the user — the
summary is all they see. If an agent reports success, spot-check one claim
cheaply (e.g. `git diff --stat` matches the files it listed) before calling it
done. On failure, mark it `failed`, say why, and ask whether to retry,
re-scope or drop it.
