---
name: requirements-artifact
description: Turn requirements in any format (PDF, Word, Excel, images, a pasted message, a URL) into an artifact page that lists every requirement with 確認 (spec confirmed) and 完成 (done) checkboxes and a 註明 note box, plus the open questions for the client with options, a free-text box, pictures of the source and of the current system, and copy / paste of the answers. Triggers on "整理需求", "需求整理成 artifact", "列出需求", "需求清單", "requirements to artifact", "/requirements-artifact".
user-invocable: true
---

# Requirements Artifact Skill

Turns a client's requirements, in whatever form they arrive, into one page the
team works from:

- **全部需求**: every requirement, grouped the way the source groups them, each
  with what to do, how things stand today, two checkboxes, **確認** (the
  spec is confirmed) and **完成** (it is built), and a **註明** box for notes.
- **要問的問題**: only what is genuinely unclear, each with why it is unclear,
  sub-questions with options to tick, a free-text box, and pictures: the part
  of the source in question and the matching screen of the current system.
- Answers and ticks are saved in the artifact's database. Anyone without write
  access fills in locally and sends their answers with **複製回答**; the owner
  loads them with **貼上回答**.

The page code is finished and tested: `assets/template.html`. Each run only
fills in its content. Write the page in the user's language (Traditional
Chinese for this user).

## Procedure

1. **Read the whole source.** Use the matching skill or tool: `pdf` (also
   render the pages with `pdftoppm -r 150 -png` and look at them; text
   extraction misses drawings, red boxes and struck-out text), `docx`, `xlsx`,
   Read for images, the web-fetch agent for a URL. Note every file the source
   says exists but you were not given (templates, attachments): they go in the
   header's red "還缺" line.
2. **List the requirements.** Keep the source's grouping (screen, role,
   module) and order. Per item: a short name, what to do in plain words, and
   現況與備註. Split items that bundle unrelated changes; leave out what the
   source crossed out, and say so in the note.
3. **Check the current state** when the work is in a repo: grep and read the
   code each item touches. When a doubt can only be settled in the running app,
   start it (`dev-server` or `run`) and look; screenshots follow
   `keep-screenshots`. Write in 現況 what you found, e.g. "目前沒有這個欄位",
   "是程式漏洞：…". Never touch a production system; say in the header how the
   current state was checked.
4. **Pick the questions.** Ask only what blocks building and that the source
   does not answer. Each question: the title, why it is unclear (quote the
   source), and one or more sub-questions, each with 2–4 options. Put the
   option you recommend first and say why in the sub-question. Put a question
   in the requirement's note too, e.g. "位置見上方提問".
5. **Make the pictures.** For each question, crop the part of the source it is
   about (for a PDF: render the page, crop with Pillow), and take a screenshot
   of the matching current screen when there is one. Mask names, phone
   numbers, number plates and ID documents before they go in. Name files by
   question code (`lock.png`, `app-lock.png`) and look at every one.
6. **Build the page.** Copy `assets/template.html` to
   `summarize/<date>-<topic>/index.html` in the project root (`summarize/`
   holds a `.gitignore` of `*`, as in `work-summary`; outside a repo use the
   scratchpad), with the pictures beside it. Change only:
   - `<title>`, the `claude:search` meta, the header (`h1` states the result,
     e.g. "第三期共 25 項需求，7 個地方要先問客戶"; version, date, source, the
     "還缺" line or nothing), and the intro under 要問的問題;
   - the content block between `===== 內容` and `===== 以下不用改`: `KEY`, `Q`,
     `T`. Its comments give the formats. `Q=[]` hides the questions, copy and
     paste.
7. **Check it locally** with Playwright before publishing: stub
   `window.claude` (`use('db')` returning a doc/collection mock whose
   `onSnapshot` answers once with `metadata.fromCache:false`; `use('user')`
   with `can()`), route the page's files from disk, tick and type, assert
   what was written, round-trip 複製回答 → 貼上回答, and screenshot at 1280 and
   375 wide. Look at the screenshots.
8. **Publish.** Read `guide` topic `pages` first in the session. Publish the
   folder with `publish_files` (`index.html` plus every picture, icon
   `checklist`), then give it the database: `describe_capabilities`, then
   `declare_capabilities` with `db` rules
   `[{"path":"","read":"view","write":"interact"}]`. The artifact starts
   private; the user shares it. Declare the rules before it is made public:
   they cannot be loosened while it is public.
9. **Report** the link, the counts (requirements per group, questions), the
   missing files, and anything found broken in the current system. Do not
   repeat the page.

## Codes are permanent

Saved data is keyed by codes, not by position or wording: question code and
option codes (`answers/<question>`, picks `<sub>-<option>`) and requirement
codes (`done/<code>`, picks `confirm` / `done`). After publishing:

- reorder and reword freely, but never change a code, and never reuse the code
  of something deleted;
- new questions, options and requirements get new codes;
- the 完成 tick is stored as `done` because pages before 確認 existed only had
  that one tick; keep it.

## Updating a published page

- Get the live version with `get_artifact`. If the page has been edited since
  your last publish, read it and merge, instead of overwriting from the local
  copy.
- A public artifact needs `shared_live:"public"` and `artifact_title` on every
  publish.
- Change the local copy, rerun the Playwright check, publish, and keep the
  local copy equal to the live page.
- Bump the header's 版本 only when the requirements or questions change, not
  for page features.
- A change to the page code that is worth keeping goes back into
  `assets/template.html` too, so the next page starts with it.

## Reading the answers

Saved answers are in the database: `db_list` on `answers` and `done`. Each
document has `title`, `picks`, `labels` (option text, for answers) and `text`
(the free-text answer, or a requirement's 註明).
People without write access never reach the database; their answers arrive as
text pasted from 複製回答, which covers the questions only: ticks and 註明 of
requirements are not in it.
