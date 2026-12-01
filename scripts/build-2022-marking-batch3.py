"""Extend reviewed 2022 reference with Q15–17. Text only; no images/Word.
Usage: primary runtime Python scripts/build-2022-marking-batch3.py SOURCE_DIR
Preserves reviewed Q7–14, reads mark3.pdf, brief3.pdf and objective.pdf.
"""
from pathlib import Path
import collections,hashlib,json,re,sys
import fitz
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1])
p=ROOT/'dist/dse2022-marking-reference.js';s=p.read_text();prefix='(function(root){const data=';suffix=s[s.index(';if(typeof module'):];d=json.loads(s[len(prefix):s.index(';if(typeof module')])
assert all('dse2022-q'+str(n) in d['questions'] for n in range(7,15))
docs={n:fitz.open(SRC/n) for n in ['mark3.pdf','brief3.pdf','objective.pdf']};SOURCE_FILE='mark3.pdf'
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
    return {'kind': 'table', 'rows': rows, 'sourcePage': page, 'sourceFile': SOURCE_FILE}


def page_blocks(page, n):
    tables = [t for t in page.find_tables().tables if t.col_count >= 2]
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
                                  'sourcePage': n, 'sourceFile': SOURCE_FILE}, None))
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

refs={n:{'group':3 if n==17 else None,'blocks':[],'examples':[],'originalPages':[],'meetingPages':[],'teacherPages':[]} for n in range(15,18)}
coverage=[]
for source,pages,expected in [('mark3.pdf',range(8,14),[17])]:
 SOURCE_FILE=source;current=None;band=''
 for pi in pages:
  for _,b,table in page_blocks(docs[source][pi-1],pi):
   match=re.match(r'^\s*(\d+)\s*\.',b['text']) if b['kind']=='paragraph' else None
   if match:current=int(match[1]);band=''
   if current not in expected:continue
   if table and table.col_count==3 and table.extract()[0][1]=='答案舉隅':
    b['examples']=[]
    for ri,row in enumerate(table.extract()[1:],1):
     level,answer,comment=row
     if level and level.strip():band=level
     score=re.search(r'(\d+)\s*分',band);index=re.match(r'\s*(\d+)\s*\.',answer or '')
     assert score and index,(source,pi,row)
     ex={'id':f'{Path(source).stem}-p{pi}-r{ri}','index':int(index[1]),'score':int(score[1]),'band':band,'text':answer,'comment':comment or '',
       'sourceFile':source,'sourcePage':pi,'sourceRow':ri,'kind':'long'}
     b['examples'].append(ex);refs[current]['examples'].append(ex)
   refs[current]['blocks'].append(b)
  coverage.append({'file':source,'page':pi,'bodyCJKMultisetMatches':True})
expected=[4,4,4,3,3,3,2,2,2,2,1,1,0,0,0,0]
assert [e['score'] for e in refs[17]['examples']]==expected
assert [e['index'] for e in refs[17]['examples']]==list(range(1,17))
def text_pages(file,ns):return [{'file':file,'page':i,'text':docs[file][i-1].get_text()} for i in ns]
refs[15]['objectiveAnswer']='A';refs[16]['objectiveAnswers']=['暗喻','暗喻','三者皆非','借喻']
for n in [15,16]:refs[n]['teacherPages']=text_pages('objective.pdf',[1])
refs[15]['blocks']=[{'kind':'paragraph','bold':False,'text':'第15題：A（2分）。依原客觀題答案核對。','sourceFile':'objective.pdf','sourcePage':1}]
refs[16]['blocks']=[{'kind':'paragraph','bold':False,'text':'第16題：(i) 暗喻；(ii) 暗喻；(iii) 三者皆非；(iv) 借喻。每項1分，依原客觀題答案核對。','sourceFile':'objective.pdf','sourcePage':1}]
refs[17]['meetingPages']=text_pages('brief3.pdf',range(56,92))
refs[17]['notes']=['完整保留16份定稿原長答及原評語，包含三份4分、三份3分、四份2分、兩份1分及四份0分；入品表與質量互補原則並存，不能機械要求列齊四個優缺點才給4分。第1、2例只分別發揚一方優點及拋棄另一方缺點，定稿與會議仍給4分。',
 '會議第68頁操作：沒有「你」的特點，或沒有優缺點，最高1分；只論一個人稱或只論優／缺一邊，最高3分；「你」的特點與如何揚棄沒有合理關聯，最高2分。不要只憑列出優缺點數量給分。',
 '會議第69頁的IR是本題特定評卷符號，指未說明「你」的特點如何揚棄優缺點，最高2分，不等同一般不予評閱。',
 '會議第82頁比較第10例2分與第13例0分：後者指導「他」冷眼旁觀地批評自己，與「你」關切體貼的特點明顯矛盾，不能因兩例字句相近而判同分。原稿「較為為全面」等用字照錄，不擅改原例。']
d['questions'].update({'dse2022-q'+str(n):r for n,r in refs.items()});d['questions']=dict(sorted(d['questions'].items(),key=lambda kv:int(kv[0].split('-q')[1])))
d.update(scope='乙部第7至17題，共41分；第18至23題待後續批次',completedQuestions=list(range(7,18)),pendingQuestions=list(range(18,24)),status='partial')
p.write_text(prefix+json.dumps(d,ensure_ascii=False,separators=(',',':'))+suffix)
lines=['2022完整評分參考：已核對第7–17題',*d['generalPrinciples']];pages={}
for id,r in d['questions'].items():
 lines.extend(['\n'+id,*r.get('notes',[])])
 for b in r['blocks']:lines.append(b['text'] if b['kind']=='paragraph' else '\n'.join('\t'.join(c['text'] for c in row) for row in b['rows']))
 for k in ['originalPages','meetingPages','teacherPages']:
  for pp in r[k]:pages[(pp['file'],pp['page'])]=pp
lines.append('\n補充轉換文字')
for (file,n),pp in sorted(pages.items()):lines.append(f'\n{file} 第{n}頁\n'+pp['text'])
(ROOT/'dist/marking/2022/reference-text.txt').write_text('\n'.join(line.rstrip() for line in '\n'.join(lines).splitlines()).strip()+'\n')
a_path=ROOT/'docs/marking/dse2022-complete-reference-audit.json';a=json.loads(a_path.read_text())
for k in ['status','scope','completedQuestions','pendingQuestions']:a[k]=d[k]
a['questions']=[{'question':int(k.split('-q')[1]),'blocks':len(r['blocks']),'examples':len(r['examples']),'scores':[e['score'] for e in r['examples']]} for k,r in d['questions'].items()]
a['convertedSourcePages']=[{'file':file,'page':n} for file,n in sorted(pages)];a['batch3Coverage']=coverage;a['batch3Examples']=16
a_path.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'newExamples':16,'totalExamples':sum(len(r['examples']) for r in d['questions'].values()),'sourceTextPages':len(pages),'q17Scores':expected},ensure_ascii=False))
