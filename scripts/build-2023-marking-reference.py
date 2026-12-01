"""Build the reviewed 2023 batch (questions 9–13), preserving source text.

Usage: primary-runtime Python scripts/build-2023-marking-reference.py SOURCE_DIR
SOURCE_DIR: mark2.pdf, brief2.pptx, brief2.pdf (LibreOffice conversion),
teacher.pdf, objective.pdf, qab.pdf. Word production is intentionally deferred.
"""
from pathlib import Path
import collections
import hashlib
import json
import re
import sys

import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1])
OUT = ROOT / 'dist/marking/2023'
OUT.mkdir(parents=True, exist_ok=True)
IDS = {
    'mark2.pdf': '1HJ9ffj51ddh2K_oqs183cTmIS1QU7QRf',
    'brief2.pptx': '1EtNUGg3w-2sbEM4l3dkEc0p-3yBa6Wo3',
    'teacher.pdf': '1q2sCwaMDfEAo5anl0L1rbMQdSgmZR0-t',
    'objective.pdf': '1NRcnkP74dpXmm2enYqCWNfxO2GyOMJzD',
    'qab.pdf': '1DUqyOsHX3YX6xb77mBbFxYFIuN41Z2Ml',
}
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
docs = {n: fitz.open(SRC / n) for n in [*filter(lambda n: n.endswith('.pdf'), IDS), 'brief2.pdf']}
assert len(docs['brief2.pdf']) == 87, 'Expected one rendered PDF page per original slide'


def table_block(table, page):
    values = table.extract()
    boundaries = [cell[0] for cell in table.rows[0].cells if cell is not None]
    rows = []
    for ri, row in enumerate(table.rows):
        cells = []
        for ci, rect in enumerate(row.cells):
            if rect is None:
                continue
            rowspan = sum(r.bbox[1] < rect[3] - .5 for r in table.rows[ri:])
            colspan = sum(rect[0] - .5 <= x < rect[2] - .5 for x in boundaries)
            cells.append({'text': values[ri][ci] or '', 'rowSpan': max(1, rowspan), 'colSpan': max(1, colspan)})
        rows.append(cells)
    return {'kind': 'table', 'rows': rows, 'sourcePage': page, 'sourceFile': 'mark2.pdf'}


def page_blocks(page, n):
    tables = page.find_tables().tables
    out = [(t.bbox[1], table_block(t, n), t) for t in tables]
    body = []
    for block in page.get_text('dict')['blocks']:
        if 'lines' not in block:
            continue
        pending, top = [], None

        def flush():
            nonlocal pending, top
            if pending:
                out.append((top, {'kind': 'paragraph', 'text': ''.join(pending), 'bold': False,
                                  'sourcePage': n, 'sourceFile': 'mark2.pdf'}, None))
            pending, top = [], None

        for line in block['lines']:
            x0, y0, x1, y1 = line['bbox']
            cy, cx = (y0 + y1) / 2, (x0 + x1) / 2
            text = ''.join(s['text'] for s in line['spans'])
            if cy < 55 or cy > page.rect.height - 40 or text.strip().isdigit():
                continue
            body.append(text)
            if any(fitz.Rect(t.bbox).contains(fitz.Point(cx, cy)) for t in tables):
                flush()
                continue
            if text.strip():
                if top is None:
                    top = y0
                pending.append(text)
        flush()
    # Independent character multiset: detect content lost/duplicated by table extraction.
    cjk = lambda s: collections.Counter(re.findall(r'[\u3400-\u9fff\U00020000-\U0003134f]', s))
    extracted = ''.join(b['text'] if b['kind'] == 'paragraph' else ''.join(c['text'] for row in b['rows'] for c in row)
                        for _, b, _ in out)
    original = cjk(''.join(body))
    assert original == cjk(extracted), (n, original - cjk(extracted), cjk(extracted) - original)
    return sorted(out, key=lambda item: item[0])


refs = {n: {'group': 2 if n in [10, 11, 12] else None, 'blocks': [], 'examples': []} for n in range(9, 14)}
current, band = None, ''
general_blocks = []
for pi in range(2, len(docs['mark2.pdf']) + 1):
    for _, b, table in page_blocks(docs['mark2.pdf'][pi - 1], pi):
        match = re.match(r'^\s*(\d+)\s*\.', b['text']) if b['kind'] == 'paragraph' else None
        if match:
            current = int(match[1])
            assert current in refs
            band = ''
        if current is None:
            general_blocks.append(b)
            continue
        if table and table.col_count == 3 and table.extract()[0][1] == '答案舉隅':
            b['examples'] = []
            for row in table.extract()[1:]:
                level, answer, comment = row
                if level and level.strip():
                    band = level
                score = re.search(r'(\d+)\s*分', band)
                index = re.match(r'\s*(\d+)\s*\.', answer or '')
                assert score and index, (pi, row)
                e = {'id': f'p{pi}-r{len(b["examples"]) + 1}', 'index': int(index[1]),
                     'score': int(score[1]), 'band': band, 'text': answer, 'comment': comment or '',
                     'sourcePage': pi, 'sourceFile': 'mark2.pdf', 'kind': 'long'}
                b['examples'].append(e)
                refs[current]['examples'].append(e)
        refs[current]['blocks'].append(b)

expected = {10: [4, 3, 2, 1, 1, 1, 0], 11: [3, 2, 2, 1, 1, 1, 1, 0, 0], 12: [4, 3, 2, 2, 1, 0]}
for n, scores in expected.items():
    assert [e['score'] for e in refs[n]['examples']] == scores

images = {}


def image(name, n):
    key = name, n
    if key not in images:
        page = docs[name][n - 1]
        dest = OUT / f'{Path(name).stem}-{n:03}.webp'
        pix = page.get_pixmap(matrix=fitz.Matrix(1400 / page.rect.width, 1400 / page.rect.width), alpha=False)
        im = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
        im.save(dest, format='WEBP', quality=80, method=6)
        images[key] = {'file': name, 'page': n, 'image': 'marking/2023/' + dest.name,
                       'text': page.get_text(), 'sha256': sha(dest), 'width': im.width, 'height': im.height}
        if name == 'brief2.pdf':
            images[key].update({'originalFile': 'brief2.pptx', 'slide': n})
    return images[key]


marks = {10: range(2, 6), 11: range(6, 9), 12: range(9, 12)}
meetings = {10: range(2, 36), 11: range(36, 59), 12: range(59, 87)}
teachers = {9: [44], 10: range(49, 57), 11: range(57, 64), 12: range(74, 80), 13: [80]}
for n, ref in refs.items():
    ref['originalPages'] = [image('mark2.pdf', p) for p in marks.get(n, [])]
    ref['meetingPages'] = [image('brief2.pdf', p) for p in meetings.get(n, [])]
    ref['teacherPages'] = [image('teacher.pdf', p) for p in teachers[n]]
    if n in [9, 13]:
        ref['teacherPages'].append(image('objective.pdf', 1))
refs[9]['objectiveAnswer'] = 'D'
refs[13]['objectiveAnswer'] = 'A'
refs[10]['notes'] = ['第10(i)題定稿的2／1／0分分類及原有用字照錄（包括「末落」），不按日常語感改動分數。第10(ii)獨立評分；如未明言氣氛，須參照(i)的答案。']
refs[11]['notes'] = ['定稿第7至8頁共9份編號原例；與會議簡報的例數和排列分開保存。保留各例原評語，不把只重述村落歷史當作已說明作用。']
refs[12]['notes'] = ['版本核對：定稿第11頁第4例為2分；簡報第85頁的舉隅4是較長、文字不同的1分答案。兩者分別保存，不互改分數。只引錄原文而欠說明，不宜給中上品或以上。']

sources = [{'file': name, 'fileId': id, 'url': f'https://drive.google.com/file/d/{id}/view',
            'sha256': sha(SRC / name), 'bytes': (SRC / name).stat().st_size,
            **({'pages': len(docs[name])} if name in docs else {'slides': 87})} for name, id in IDS.items()]
general_text = ''.join(b['text'] for b in general_blocks if b['kind'] == 'paragraph')
general_text = re.sub(r'^\s*一般原則：', '', general_text)
general = [re.sub(r'\s+', '', part) for part in general_text.split('\uf0a0') if part.strip()]
assert len(general) == 3, 'Preserve three complete principles, not PDF line fragments'
data = {'year': 2023, 'verifiedAt': '2026-12-01', 'scope': '乙部第9至13題；第14至25題待後續批次',
        'status': 'partial', 'completedQuestions': list(range(9, 14)), 'pendingQuestions': list(range(14, 26)),
        'wordAvailable': False, 'generalPrinciples': general,
        'questions': {f'dse2023-q{n}': r for n, r in refs.items()}, 'teacherGeneralPages': [], 'sources': sources,
        'derivedSources': [{'file': 'brief2.pdf', 'from': 'brief2.pptx', 'method': 'LibreOffice PDF conversion; one page per slide',
                            'pages': 87, 'sha256': sha(SRC / 'brief2.pdf')}]}
js = '(function(root){const data=' + json.dumps(data, ensure_ascii=False, separators=(',', ':'))
js += ";if(typeof module==='object'&&module.exports)module.exports=data;else root.ReadingCoachMarking2023=data;})(typeof window!=='undefined'?window:globalThis);\n"
(ROOT / 'dist/dse2023-marking-reference.js').write_text(js)
manifest = {k: data[k] for k in ['year', 'verifiedAt', 'scope', 'status', 'completedQuestions', 'pendingQuestions',
                                'wordAvailable', 'sources', 'derivedSources']}
manifest['questions'] = [{'question': n, 'group': r['group'], 'blocks': len(r['blocks']),
                           'examples': len(r['examples']), 'scores': [e['score'] for e in r['examples']]} for n, r in refs.items()]
manifest['images'] = len(images)
manifest['imageManifest'] = [{k: r[k] for k in ['file', 'page', 'image', 'sha256']} for r in images.values()]
manifest['contentCoverage'] = 'All body CJK character multisets in final PDF pages 2–11 match extracted paragraphs and unique table cells.'
(ROOT / 'docs/marking/dse2023-complete-reference-audit.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'questions': manifest['questions'], 'images': len(images)}, ensure_ascii=False))
