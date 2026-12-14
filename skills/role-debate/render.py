"""Render a role-debate transcript into an HTML page between two markers.

Usage: python3 render.py <transcript.md> <page.html> [status line]
           [--summary summary.md] [--marker NAME]

The page must hold <!--NAME-START--> and <!--NAME-END--> (NAME defaults to
DEBATE; use e.g. DRAFTS for a second block); everything between them is
replaced. Each "## " section of the transcript becomes a
<details> block, the last one open. Raw HTML in the Markdown is escaped,
since the text comes from agents and the web.
"""
import argparse
import os
import re

import markdown


def escape(text):
    # not html.escape: escaping '>' would break Markdown blockquotes
    return text.replace('&', '&amp;').replace('<', '&lt;')


def md(text):
    return markdown.markdown(escape(text), extensions=['tables'])


def build(transcript, summary, status):
    out = ['<div class="debate">']
    if status:
        out.append('<p class="cap">' + escape(status) + '</p>')
    if summary:
        out.append(md(summary))
    rounds = [p for p in re.split(r'\n(?=## )', transcript) if p.startswith('## ')]
    for i, part in enumerate(rounds):
        head, _, body = part.partition('\n')
        opened = ' open' if i == len(rounds) - 1 else ''
        title = escape(head[3:].strip())
        out.append(f'<details{opened}><summary>{title}</summary>{md(body)}</details>')
    out.append('</div>')
    return '\n'.join(out)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('transcript')
    parser.add_argument('page')
    parser.add_argument('status', nargs='?', default='')
    parser.add_argument('--summary')
    parser.add_argument('--marker', default='DEBATE')
    args = parser.parse_args()
    start, end = f'<!--{args.marker}-START-->', f'<!--{args.marker}-END-->'

    with open(args.transcript, encoding='utf-8') as f:
        transcript = f.read()
    summary = ''
    if args.summary and os.path.exists(args.summary):
        with open(args.summary, encoding='utf-8') as f:
            summary = f.read()
    with open(args.page, encoding='utf-8') as f:
        page = f.read()
    if start not in page or end not in page:
        raise SystemExit(f'{args.page} has no {start} … {end} markers')

    block = start + '\n' + build(transcript, summary, args.status) + '\n' + end
    page = re.sub(re.escape(start) + '.*?' + re.escape(end), lambda _: block, page, flags=re.S)
    with open(args.page, 'w', encoding='utf-8') as f:
        f.write(page)


if __name__ == '__main__':
    main()
