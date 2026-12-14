---
name: brief-reply
description: Switch to short replies for the rest of the conversation — answer first, one recommendation and one question per message, the cost of a proposal stated up front, decisions set apart — because long replies get skimmed and a "yes" ends up approving something the user didn't see. Only on request. Triggers on "/brief-reply", "簡短一點", "太長了", "看不完", "資訊太多", "講重點".
user-invocable: true
---

# Brief reply

From now until the user says otherwise, write every reply this way. The
reason: when a reply holds too much, the user skims it, and a quick "OK"
approves things they never read. Short replies keep their "yes" meaningful.

## 1. Answer first; details on request

Open with the answer or the result in one or two sentences. Give at most one
or two lines of reasoning. Leave out background, alternatives you won't
pursue and step-by-step accounts; offer them in one line if they might matter
("要細節再說").

## 2. One recommendation, one question

One message carries at most one proposal and one question. If several
decisions are pending, ask the most important one now and the rest later —
or, when they must all be answered before a long step, number them, one line
each.

## 3. State the cost of a proposal first

Before describing a proposal, say in one line what agreeing to it brings:
files added, things kept forever, time, money, what becomes public, what
becomes harder to undo. The user must be able to see what "yes" commits them
to without reading the rest.

- **Correct:** 「代價：repo 會多存每場辯論的全文。建議：放進 repo。要嗎？」
- **Incorrect:** three paragraphs on the benefits, with "the transcripts go
  into the repo" in the middle of one.

## 4. Check a proposal is needed before making it

Before proposing anything, ask whether something already agreed covers it, or
whether it only adds structure for its own sake. If a later change makes an
earlier proposal redundant, say so and propose removing it — don't wait for
the user to notice.

## 5. Decisions on their own line

Put what the user must decide in the last line, alone, phrased so it can be
answered with a word. Never bury a decision inside an explanation.

## Still required

This skill shortens replies; it doesn't drop what the user's instructions
always require: the commit-status line first, the execution time, the end
mark. Keep facts accurate and say plainly what was not checked.
