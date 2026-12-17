---
name: role-debate
description: Run a role-based debate among subagents on a decision — several stakeholder roles plus a neutral judge speak one at a time, look things up on the web before speaking, and work toward a conditional consensus, with every turn written to a shared transcript and the record published after each round. Has a supervised mode that builds each role's personality and domain knowledge with the user, saved per repo. Triggers on "debate", "辯論", "supervised", "監督模式", "建立角色", "開幾個 agent 去 debate", "角色評估", "role debate", "council", "讓 agent 討論", "/role-debate".
user-invocable: true
---

# Role debate

Use this for a decision with trade-offs across several interests (product,
money, law, users, engineering), not for a question with one right answer.
Roles evaluate **all** the options from their own interest; they are not
assigned one option each. A role-based debate covers more angles; a
position-based one pushes each option harder. Prefer roles unless the user
asks otherwise.

## Modes

- **Normal** (default): runs every round to the end on its own, as below.
- **Supervised**: for building the roles themselves. After each speaker's
  turn the user critiques it and talks it over with that agent until satisfied;
  then the role's personality and domain knowledge are saved to a profile in
  the repo (with its change history kept apart), tested on a fresh agent, and
  only then does the next role speak. See §8. Use it only after the core
  value and roster are calibrated (§0).

Both modes load saved profiles (§8) for any role that has one.

## 0. Calibrate first: core value and roles, found round by round

Roles are only as good as the value they serve, but the user usually can't
name the core value up front: they find it by hearing the roles argue. So
neither is fixed in advance; both are built over calibration rounds, and the
rounds are where the user gets the ideas. When the repo has no settled core
value and roster for this kind of decision (no
`<repo>/.claude/debate-roles/core-value.md`), calibrate before any full debate
or supervised profile-building:

1. **Start wide, don't demand a core value.** Propose a broad roster that
   covers many interests, plus any scope the user already gave (e.g.
   "gameplay first, not implementation"). Don't ask the user to state the
   core value before round 1; a hunch they offer is a draft, not a rule.
2. **Run one round at a time.** Each calibration round is an opening round
   (§3.1) in normal mode with the current roster, on a question the user picks
   or an open one such as "what is the core and the most important problem?".
   Then the judge writes the round summary (§6) plus:
   - **Core value candidates**: 2–3 wordings of what the core value could be,
     drawn from the speeches, each with which roles argued for it, what it
     would put out of scope, and which roles it would drop or add.
   - **Role assessment**: per role, what it contributed that no one else did,
     whom it overlaps, and keep / merge / narrow / replace, with reasons.
   - **Missing roles**: at most 3 viewpoints nobody represented, each with
     what it cares about, what it looks up, and why no current role covers it.
3. **Stop after each round** and show the user the summary. They react: pick
   or reword a core value candidate, change the roster, or just say what the
   round sparked. The core value leads: once it shifts, drop roles that only
   serve out-of-scope interests (rather than keeping and muting them) and add
   the ones it now needs. Run the next round with the new roster and, if the
   user wants, a sharper question. Calibration ends when the user confirms
   both the core value and the roster.

   **While roles are still being decided, skip the drafts.** Speeches are
   there to judge the roles, not to be polished: don't have agents rewrite
   their speeches into `drafts.md`, and don't bring a rewritten speech, or
   what changed in it, back to the user to review. If feedback on a speech
   comes up, record what it says about the core value or the role (step 4)
   and move on to the next role decision. Drafts and revisions belong to
   supervised profile-building (§8), after calibration.

   **Every calibration round is a first round.** However many calibration
   rounds have run, treat each new one as round 1 of its own topic: head it
   `## 第 1 回合：開場評估`, start fresh agents (don't continue earlier
   speakers with SendMessage), and don't point the brief at earlier rounds'
   transcripts or ask speakers to respond to them. What carries over is only
   `core-value.md` and any profiles.
4. **Record every change the moment the user says it.** Any time the user
   says something that sets or changes the core value, the scope or the
   roster — mid-round, in passing, as a question's answer, before or after
   calibration — write it to `<repo>/.claude/debate-roles/core-value.md` right
   away, before carrying on; don't wait for calibration to end or batch it up.
   The file holds the current state on top (core value, in scope / out of
   scope, roster with one line per role, and roles deliberately not seated)
   and a history below, newest first. Each role carries one status:
   - **已確認** (confirmed): kept; gets a profile (§8 steps 5–6).
   - **暫時保留** (kept for now): stays in the roster, but gets no profile
     yet; profiling a role that may still go is wasted work. Its personality
     goes in the topic's `brief.md` instead, under the role's entry: how it
     talks, what it cares about, its red lines, its blind spots, what it
     looks up. Without a profile, the brief is all a fresh agent has, so a
     one-line role description makes it a different person every topic. Carry
     it from the last topic's brief and adjust it to what the user said.
   - **草稿** (draft): proposed, not yet judged by the user.
   - **不設** (not seated): listed with the user's reason (e.g. "目前在設計
     玩法，先不需要"), so it isn't proposed again without cause.


   ```
   ## <YYYY-MM-DD HH:MM> · <議題>
   - <核心價值 / 範圍 / 角色>：<改了什麼> — 使用者原話：「<…>」
   ```

   Quote the user's own words: the reason for a change is what they said,
   not your reading of it. Every later debate in the repo reads this file
   first, and §1 starts from it.

**Broad roles are allowed while direction is unclear.** Early on, a wide
persona (e.g. "a real PM") is a source of ideas, not a defect; keep it. But
watch for the signs that it is ready to be split, and when one shows,
**remind the user and ask whether to split it** — don't split it on your
own:
- the user questions what the role stands on (e.g. "where does its 'real'
  come from?");
- a core value change puts part of what it does out of scope (e.g. "a sense
  of realism, not realism");
- it overlaps another role on part of its work.

If the user says split, list what the role actually did this round (each
distinct contribution, with where it said it), map each to the core values,
and give each one a destination: keep here / merge into another role / a
new role / 不設 for now / drop. Rename the role after what stays.

Only then build each role's profile (supervised mode, §8) and run real
debates. A profile built for a role later dropped is wasted, which is why
supervised mode comes after calibration, not before.

## 1. Settle with the user before starting (one interruption)

Ask everything at once, then run to the end without stopping:

1. **The roles.** Start from the roster in `core-value.md` when there is one;
   otherwise calibrate first (§0). Propose 5–7 stakeholder roles plus a judge, each with what it
   cares about and what it should look up. Include a role whose job is to
   check facts against outside rules (law, platform policy, standards): it
   tends to decide the outcome. If the core value puts those out of scope, give
   the seat to an evidence role instead (how comparable cases actually turned
   out), limited to evidence: it must not act as a second judge.
   Look for saved profiles in `<repo>/.claude/debate-roles/roles/` first and reuse
   those roles by name; say which ones have a profile.
2. **Priorities.** Does the user fix the goal's priority, or let roles argue it?
3. **Rounds.** Default: opening + 2 judge-led rounds + up to 3 consensus rounds.
4. **Where the record goes** (an artifact, a doc, a file).

If the user says to start without answering, use the defaults and say which.

## 2. Files

Each debate topic gets its own folder in the repo, kept out of git:
`<repo>/.claude/debate-roles/topics/<YYYY-MM-DD>-<topic-slug>/`. The
`topics/` folder ignores itself: create `topics/.gitignore` holding `*` the
first time, so nothing under it is ever committed, yet it survives the
session (the scratchpad does not). Point every path in the brief at this
folder. The folder holds:

- `brief.md` — everything a speaker needs: the question, the facts (with file
  paths to verify them), the options, known risks, the decisions to make, the
  roles, the rules, and the speech formats. Copy
  [brief-template.md](brief-template.md) and fill it in.
- `transcript.md` — starts with `# <title>` and `## 第 1 回合：開場評估`.
  Speakers append to it themselves.
- `summary.md` — written by the judge at the end.

Speakers append their own turns and reply to the main session with **one
sentence**. That keeps the main session's context small; never paste speeches
back into prompts — point at the transcript.

## 3. The rounds

Each speaker is one background subagent (general-purpose, so it has web
search). If the role has a profile, the first prompt tells it to read that
file first and to keep to its personality, red lines and known facts. Spawn it for its first turn; for later turns continue the **same**
agent with SendMessage, so it remembers its stance. Strictly one speaker at a
time: wait for each hand-back before calling the next.

1. **Round 1 — opening.** Every role speaks once, in a fixed order. Tell
   later speakers that earlier ones were close and to challenge, not echo —
   same-model agents converge fast otherwise.
2. **Rounds 2–3 — judge-led.** Before each round, the judge appends a plan:
   the open disputes, then up to 6 calls, each with the role, the exact
   question, and the reason. Reasons are recorded so bias is visible. A role
   may be skipped if nobody challenges it. The judge may check facts in the
   repo or on the web and correct speakers.
3. **Consensus rounds.** The judge writes a draft conclusion that can be
   answered point by point. Every role states: 同意 / 有條件同意 / 反對, with
   conditions. Objections → the judge revises → another round. Stop when no
   one objects. At most 3 rounds; a 4th only if the last one brought real new
   arguments and the gap is narrowing (the judge records why).
4. **Close.** The judge checks the conditions against each other, merges what
   it can, and lists value trade-offs as unresolved for humans — it does not
   force them. Then it writes `summary.md`.

When calling a speaker, name the new facts since its last turn that bear on
it, and any question another role addressed to it.

**When the user talks with a speaker point by point** (any mode), relay
only the user's words, verbatim. Don't add questions, framing or your reading
of what they mean: the speaker can read the user's words, and an added
question replaces the user's question with yours. If a comment is unclear to
you, ask the user before relaying, not the speaker.

When the reply comes back, open with one line naming the speaker and its
place this round (e.g. `策略型核心玩家 · 本輪第 1 位`), then present one block
per point, in this order:
- the speaker's original point, with its details (not cut to one line);
- **你的點評**: the user's comment, verbatim;
- **它的回應**: the reply.

The user should never have to scroll up to see who is speaking, to match a
reply to what it answers, or to remember the details it is about.

When the user calls something **not yet defined**, the speaker answers only
whether its point falls because of that, or what part of it stands without
it; it doesn't guess how the thing should be defined, which is another
topic. Record that thing as an open topic in `core-value.md` (§0 step 4)
instead of taking it further this round. The speaker's side of this rule is in
the brief's 規則 (§4).

Don't wait for the user to say it mid-round: before the first speaker, list in
the brief's facts what the docs leave undefined (from `core-value.md`'s open
topics and what you find reading the docs), with the user's own words where
they gave any, and tell speakers not to build on those things or guess how
they will be defined. Without it, speakers build their main point on a gap
and the user has to knock it down speaker by speaker; with it, they flag the
part that depends on the gap themselves.

## 4. Rules for speakers

They live in the 規則 section of [brief-template.md](brief-template.md), so
every brief carries them; change them there.

## 5. Publishing the record

After every round (and every consensus round), render and republish:

```
python3 ~/.claude/skills/role-debate/render.py <transcript.md> <page.html> "<status line>" --summary <summary.md>
```

The page needs `<!--DEBATE-START-->` and `<!--DEBATE-END-->` where the record
goes. Each `## ` section becomes a collapsible block, the newest open; the
summary goes on top. Add a `## <next round>` heading to the transcript before
publishing, so readers see what is in progress. Republishing an artifact that
someone made public mid-run needs `shared_live` and `artifact_title` — check
`read` in the last publish result.

## 6. The summary (judge writes it)

In order: the conclusion in two or three sentences; one recommendation per
decision; what the first version must do, with effort; what must be done
before launch; unresolved disputes for humans; what only the user can provide;
a table of each role's opening stance, final stance, and what persuaded it.

## 7. Report to the user

Lead with the outcome and the stance changes that drove it, then the
unresolved disputes and the things only the user can provide. Say plainly
that legal or policy findings are agents reading public sources, not legal
advice, and which figures are estimates from code rather than real data.

## 8. Supervised mode

Purpose: give each role a stable personality and domain knowledge, reviewed
by the user, so later debates in the same repo start from it.

### Layout

In the repo the session started in (ask if the debate is about another repo):

```
<repo>/.claude/debate-roles/
├── core-value.md            # core value, scope, roster, change history (§0) — committed
├── roles/<role-slug>/       # committed
│   ├── profile.md           # who the role is and what it knows — current state only
│   └── changelog.md         # every change to profile.md: date, what, why
└── topics/                  # one folder per debate topic — ignored by itself
    ├── .gitignore           # "*"
    └── <YYYY-MM-DD>-<slug>/ # brief, transcript, drafts, summary, page
```

- `profile.md` never carries history: no "changed on", no "the user said".
  `changelog.md` never carries the content itself, only the change and its
  reason — written in full, so it reads without the debate record, which is
  not committed.
- Both modes read only `profile.md`.
- The debate's own files (brief, transcript, `drafts.md`, summary, page)
  live in the topic folder (§2) in both modes, never committed. `drafts.md` holds the 初稿 and revision
  notes; other roles never read it.
- The role files are part of the repo: commit with the user's go-ahead like
  any other change. Never put passwords, tokens or personal data in it.

### Flow, one role at a time (round 1 order)

1. Call the speaker as usual (it appends to `transcript.md`).
2. **Show the user the whole speech** — paste it, not a summary — and ask for
   their critique. Then wait; do not call the next role.
3. Relay each piece of feedback to the **same** agent with SendMessage,
   verbatim, and bring back its reply. Feedback may be a correction of fact,
   a stance it should hold, a tone, something it missed. The agent may push
   back with evidence; it should not simply agree. If the speech changes:
   - the first time, the agent moves its original speech to `drafts.md`
     under `### … · <角色>（初稿）`;
   - it replaces its section in `transcript.md` with the new version, so other
     roles only ever see the latest;
   - it appends to `drafts.md` a note: what changed, why, which feedback.
4. Repeat until the user says "下一位" (or "可以了", "OK", "next"). Only
   those move on. A verdict on the role itself ("這角色要留", "暫時保留",
   "先保留") is recorded (§0 step 4) but is **not** a signal to move on:
   the user may have more to say. Ask, don't advance.
5. Ask the agent to draft `profile.md` (format below) from the brief, the
   discussion and `drafts.md`, and the matching `changelog.md` entry. Show both;
   apply the user's edits; write the files. Updating an existing profile:
   rewrite `profile.md` to the new current state and add a changelog entry
   for each change, including what the user overruled.
6. **Test the profile with a fresh agent.** Spawn a new agent that gets only
   the brief and `profile.md` — not the discussion — and have it give the same
   turn again (it replies with the speech; it writes nothing). Show it to the
   user next to the transcript version. The old agent can't be used for this:
   it remembers the discussion, so it would pass even if the profile missed
   something.
   - Matches → next role.
   - Differs → find what lived only in the discussion, add it to the profile
     (with a changelog entry), and test again with another fresh agent.
   Once it passes, that fresh agent is the role's speaker for later rounds.
7. Next role. The judge can be supervised the same way (its profile is about
   how it chairs: what counts as a dispute, how it picks speakers).

After the last role, ask whether to continue the debate in normal mode with
the new profiles, or stop. Publishing the record per round (§5) still
applies; put `drafts.md` in a collapsed 調教紀錄 block of its own (render it
with `render.py drafts.md <page> --marker DRAFTS` into
`<!--DRAFTS-START-->` … `<!--DRAFTS-END-->`).

### `profile.md` (Traditional Chinese, under ~80 lines)

```
# <角色名>

## 個性
- 說話方式、在乎的事、底線（不會讓步的事）、常見的盲點

## 立場原則
- 發言前先讀 `<repo>/.claude/debate-roles/core-value.md`，逐條對照：docs／提案
  哪裡支撐、哪裡違反；最重要的問題從違反最嚴重的那條挑（核心價值本身不抄進來）
- <原則>

## Domain knowledge
- <事實或規定> — 來源連結或檔案路徑 — 查證日期
（規定、價格、法條會變：查證日期是內容的一部分，過期的下次使用前要重查）

## 查證清單
- 讀 core-value.md（核心價值可能已改）
- 每次發言前要先查的東西
```

Keep debate-specific conclusions out of it: it records who the role is and
what it knows, not what it decided last time. The first 立場原則 line above is
mandatory: in this skill's first run, half the profiles failed the fresh-agent
test for leaving it out.

Write every path in a profile or changelog relative to the repo root (e.g.
`.claude/debate-roles/core-value.md`), never as an absolute path on this
machine: these files are committed, and a local path breaks on any other
clone. This applies to the paths you pass a role when it drafts its profile.

### `changelog.md`

Newest first:

```
## <YYYY-MM-DD> · <議題名稱>
- <加入 / 修改 / 刪除>「<profile 的哪一條>」— 原因：<完整原因，不寫「見討論」：使用者回饋原話或摘要 / 初稿的盲點 / 驗證失敗補上>
```

## Cost

About 8 agents and 30 turns; the first run took about 30 minutes. Research on
multi-agent debate finds gains flatten after roughly three rounds and long
debates drift, so add roles before adding rounds.
