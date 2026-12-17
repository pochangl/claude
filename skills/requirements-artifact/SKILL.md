---
name: requirements-artifact
description: Turn requirements in any format (PDF, Word, Excel, images, a pasted message, a URL) into an artifact page that lists every requirement with a 確認 (spec confirmed) checkbox, a fixed 完成 (done) mark with its commit, and a 註明 note box, plus the open questions for the client with options, a free-text box, pictures of the source and of the current system, and copy / paste of the answers. Triggers on "整理需求", "需求整理成 artifact", "列出需求", "需求清單", "requirements to artifact", "/requirements-artifact".
user-invocable: true
---

# Requirements Artifact Skill

Turns a client's requirements, in whatever form they arrive, into one page the
team works from:

- **全部需求**: every requirement, grouped the way the source groups them, each
  with what to do, how things stand today, a **確認** checkbox (the
  spec is confirmed), a **✓ 完成** mark with the commit once it is built, and a
  **註明** box for notes.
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
     `T`, `DONE`, `CHANGES`. Its comments give the formats. `Q=[]` hides the
     questions, copy and paste; `DONE={}` and `CHANGES=[]` start empty (see
     "When items are built").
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
codes (`done/<code>`, pick `confirm`). After publishing:

- reorder and reword freely, but never change a code, and never reuse the code
  of something deleted;
- new questions, options and requirements get new codes;
- 完成 is not a checkbox: it is the `DONE` map in the page, `{code: commit}`,
  set by whoever builds the item. When an item is built and committed, add it
  to `DONE` and republish. Old saved data may still hold a `done` pick; it is
  ignored.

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

## When items are built

When requirements from the page are implemented, record them on the page in
the same turn:

1. **Before / after screenshots**, taken the same way for both:
   - Export the code before the change without touching the repo
     (`git archive <base> <dir> | tar -x -C <scratch>`), run it against
     throwaway seed data in its own containers, and capture each changed
     screen; then run the changed working tree against the **same** data and
     capture the same screens with the same script.
   - Check that the "after" server really runs the new code (grep a changed
     line inside the container) before capturing; a failed first run can leave
     the old server up, and the "after" shots then equal the "before" ones.
   - Save every shot with `keep-screenshots` (`<HHMMSS>-<name>-before.png` /
     `-after.png`). Never overwrite a kept shot: a retake gets a new name from
     `shot.py --path`. Look at every pair.
   - Remove only the containers and networks you started.
2. **Copy** the pairs into the page folder (`ba-<name>-before.png`, …) and add
   them to `CHANGES` under the requirement's code: what changed, and the
   pictures as `[file, label, description]`, in before/after pairs. Label them
   改前 / 改後; with several pairs, `改前：沒勾` / `改後：沒勾`, where the part
   after the colon titles the pair. The description says what to look at in
   that picture ("車牌號碼後面多了託運司機和驗車人員"). They show as small
   thumbnails after the item's 完成 mark, tagged 前 / 後, so a row barely grows.
   A click opens the item's pictures side by side in a viewer inside the page,
   under 改前 / 改後 column headings with each description, and ‹ 上一張 /
   下一張 › (or ← →) step through the built items in page order:
   an artifact cannot open its own files in a new tab ("this file cannot be
   opened here"), so never link to a picture with `target="_blank"`. When one set of pictures covers two
   requirements, give the second code the first code as its value. Say in the
   text when a change follows a default because a question is still
   unanswered.
3. **Add the items to `DONE`** with the commit that built them, once the work
   is committed. Until then, leave `DONE` alone and say so in the report.
4. Republish with the page and the new pictures.

## Notes left on the page

People write questions and remarks in the 註明 boxes. Read them
(`db_list` on `done`) whenever you update the page, answer each one in chat,
fix the page when the remark shows it was unclear, and write the answer into
that 註明 under the original text (keep what they wrote; the document needs its
current `ifVersion`). A public artifact needs `shared_live:"public"` on every
`db_write`.

## Reading the answers

Saved answers are in the database: `db_list` on `answers` and `done`. Each
document has `title`, `picks`, `labels` (option text, for answers) and `text`
(the free-text answer, or a requirement's 註明).
People without write access never reach the database; their answers arrive as
text pasted from 複製回答, which covers the questions only: ticks and 註明 of
requirements are not in it.
