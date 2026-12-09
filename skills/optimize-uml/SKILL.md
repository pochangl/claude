---
name: optimize-uml
description: Use this skill to enforce UML diagram conventions in docs. Triggers on mentions of "UML", "sequence diagram", "activity diagram", "flow diagram", "state diagram", "順序圖", "流程圖", "Mermaid", "PlantUML", or whenever drawing how components, services or clients interact in a spec.
---

A diagram in the repo is text, lives in the spec it explains, and renders where the spec is read.

## 1. Text Diagrams Are Mermaid

A UML diagram that goes into the repo is written in Mermaid, in a fenced ```` ```mermaid ```` block. GitHub renders it in the Markdown it sits in, so a reader of `docs/specs/*.md` sees the picture with no tool installed, and a change to the flow shows up as a diff in the same PR as the code. PlantUML needs a renderer the PR reviewer does not have, and an image file cannot be diffed or grepped.

A picture made to be looked at outside the repo (an artifact for a chat, a slide) is a separate hand-drawn SVG; it is not the source of truth and the spec never links to it.

- **Correct:** a ```` ```mermaid ```` block with `sequenceDiagram` in `docs/specs/agora-call.md`
- **Incorrect:** `docs/specs/agora-call.puml`, `docs/images/call-flow.png`, a Mermaid block in a README that is not the spec

## 2. The Diagram Lives in the Spec It Describes

Put the diagram in the spec of the feature it draws, as its own `##` section after the endpoints and before the detail sections it summarises, with one or two sentences saying what the picture covers and which section has the detail. Participants, messages and notes use the real names from the code and the API (`CallManager.start`, `POST call/leave/room_id/`, `stop_ringing_own_devices`), so a grep for a function or path finds the diagram too.

- **Correct:** `## Call flow` in `docs/specs/agora-call.md`, messages named `GET agora/token/room_id/identity_id/?device=`
- **Incorrect:** a new `docs/diagrams.md` collecting every diagram; a message labelled "fetch token"

## 3. Write Only What GitHub Renders

GitHub's Mermaid is the baseline; what it cannot show is not in the diagram.

- No `;` inside a message or note: Mermaid reads it as a statement separator and the whole diagram fails to render. Use a comma, a colon or a new note.
- No `<placeholder>` in text: angle brackets are stripped as HTML. Write `room_id`, not `<room_id>`.
- No custom colours or `style` lines: GitHub drops them. Mark a path with a `Note`, an `opt`/`alt` block or a `rect` block instead.
- Alias every participant: `participant C as App (caller)`, so messages stay short (`C->>B:`) and the label can carry spaces and parentheses.
- Branches are `alt … else … end`, optional paths `opt … end`, repetition `loop … end`; a dashed arrow (`-->>`) is an answer or an out-of-band event, a solid one (`->>`) a request or push.

## 4. Parse Before Commit

A diagram that does not parse renders as an error box in place of the picture, and nothing in `git diff` says so. Before committing, run the Mermaid parser over the block:

```bash
mkdir -p /tmp/mm && cd /tmp/mm && npm i --no-audit --no-fund mermaid jsdom >/dev/null
cat > check.mjs <<'JS'
import { JSDOM } from 'jsdom';
const dom = new JSDOM('<!DOCTYPE html><body></body>');
globalThis.window = dom.window; globalThis.document = dom.window.document;
const mermaid = (await import('mermaid')).default;
const src = (await import('fs')).readFileSync(process.argv[2], 'utf8');
try { const r = await mermaid.parse(src); console.log('parse ok', r?.diagramType); }
catch (e) { console.log('PARSE ERROR', e.message); process.exit(1); }
JS
# extract the block to diagram.mmd, then:
node check.mjs diagram.mmd
```

Fix every `PARSE ERROR` before staging; the error names the line and the token it expected.
