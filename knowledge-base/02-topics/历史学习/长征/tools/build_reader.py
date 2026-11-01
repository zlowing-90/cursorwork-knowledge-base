"""Build the offline reader from the topic's Markdown, using only the standard library.

Run: python tools/build_reader.py
The supported Markdown subset is intentionally small: headings, paragraphs,
lists, links, bold/code, and the authored details/summary review blocks.
"""
from pathlib import Path
import html
import json
import re

ROOT = Path(__file__).resolve().parents[1]
DOCS = [
    ('README.md', 'home', '阅读入口'),
    ('01-三阶段总览.md', 'overview', '三阶段总览'),
    ('02-第一阶段.md', 'stage-one', '第一阶段'),
    ('03-第二阶段.md', 'stage-two', '第二阶段'),
    ('08-第三阶段.md', 'stage-three', '第三阶段'),
    ('04-四渡赤水.md', 'chishui', '四渡赤水'),
    ('05-史实辨析.md', 'facts', '史实辨析'),
    ('06-复习问答.md', 'review', '复习问答'),
    ('07-来源与维护.md', 'sources', '来源与维护'),
]
IDS = {name: slug for name, slug, _ in DOCS}


def inline(text):
    """Escape text before adding markup; only authored HTTP(S)/relative links are allowed."""
    tokens = []

    def stash(value):
        tokens.append(value)
        return f'\x00{len(tokens)-1}\x00'

    def link(match):
        label, url = match.groups()
        if re.match(r'^[a-z]+:', url, re.I) and not url.startswith(('https://', 'http://')):
            raise ValueError(f'Unsupported link scheme: {url}')
        file_part, _, anchor = url.partition('#')
        if file_part in IDS:
            url = '#' + IDS[file_part] + ('--' + anchor if anchor else '')
        elif url == 'index.html':
            url = '#home'
        external = ' target="_blank" rel="noopener noreferrer"' if url.startswith(('http://', 'https://')) else ''
        return stash(f'<a href="{html.escape(url, quote=True)}"{external}>{html.escape(label)}</a>')

    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link, text)
    text = html.escape(text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    text = re.sub(r'\[(S\d{2})\]', lambda m: f'<a class="citation" href="#sources--{m[1].lower()}" aria-label="查看来源{m[1]}">[{m[1]}]</a>', text)
    return re.sub(r'\x00(\d+)\x00', lambda m: tokens[int(m[1])], text)


def render(body, slug):
    out, paragraph = [], []
    list_kind = None
    heading_count = 0

    def flush():
        if paragraph:
            out.append('<p>' + inline(' '.join(paragraph)) + '</p>')
            paragraph.clear()

    def close_list():
        nonlocal list_kind
        if list_kind:
            out.append(f'</{list_kind}>')
            list_kind = None

    for raw in body.splitlines():
        line = raw.strip()
        if re.fullmatch(r'<a id="s\d{2}"></a>', line):
            continue  # Source headings below provide the reader's namespaced anchors.
        if not line:
            flush()
            close_list()
            continue
        heading = re.match(r'^(#{1,6})\s+(.+)', line)
        item = re.match(r'^(- |\d+\. )(.+)', line)
        if heading:
            flush()
            close_list()
            heading_count += 1
            level = min(len(heading[1]) + 1, 6)
            source_id = re.match(r'^(S\d{2})', heading[2])
            anchor = f'{slug}--{source_id[1].lower()}' if source_id else f'{slug}--h{heading_count}'
            out.append(f'<h{level} id="{anchor}">{inline(heading[2])}</h{level}>')
        elif line in ('<details>', '</details>'):
            flush()
            close_list()
            out.append(line)
        elif line.startswith('<summary>') and line.endswith('</summary>'):
            flush()
            close_list()
            out.append('<summary>' + inline(line[9:-10]) + '</summary>')
        elif item:
            flush()
            desired = 'ul' if item[1] == '- ' else 'ol'
            if list_kind != desired:
                close_list()
                list_kind = desired
                out.append(f'<{list_kind}>')
            out.append('<li>' + inline(item[2]) + '</li>')
        else:
            close_list()
            paragraph.append(line)
    flush()
    close_list()
    return '\n'.join(out)


raw_docs = {}
articles = []
nav = []
for index, (filename, slug, label) in enumerate(DOCS):
    raw = (ROOT / filename).read_text(encoding='utf-8-sig')
    if not raw.startswith('---\n'):
        raise ValueError(f'Missing front matter: {filename}')
    _, meta, body = raw.split('---', 2)
    raw_docs[slug] = body.strip()
    articles.append(f'<section class="chapter" id="{slug}" data-doc="{slug}" data-label="{label}" data-od-id="{slug}">{render(body, slug)}</section>')
    nav.append(f'<a href="#{slug}" data-nav="{slug}"><span class="num">{index:02}</span>{label}</a>')

steps = []
for label, content in re.findall(r'^## ([一二三四]渡[^\n]*)\n(.*?)(?=^## |\Z)', raw_docs['chishui'], flags=re.M | re.S):
    steps.append({'label': label, 'body': render(content.strip(), f'step-{len(steps)}')})
if len(steps) != 4:
    raise ValueError('Expected four crossing sections in 04-四渡赤水.md')

TEMPLATE = (ROOT / 'tools' / 'reader.template.html').read_text(encoding='utf-8')

page = TEMPLATE.replace('@@NAV@@', '\n'.join(nav)).replace('@@ARTICLES@@', '\n'.join(articles))
page = page.replace('@@STEPS@@', json.dumps(steps, ensure_ascii=False).replace('</', '<\\/'))
(ROOT / 'index.html').write_text(page, encoding='utf-8', newline='\n')
print(f'Built index.html: {len(DOCS)} chapters, {len(steps)} crossing steps; {len(page):,} characters')
