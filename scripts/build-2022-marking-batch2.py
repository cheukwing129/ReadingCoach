"""Extend reviewed 2022 reference with Q11–14; text-only.
Usage: primary runtime Python scripts/build-2022-marking-batch2.py SOURCE_DIR
Requires existing batch one and mark2/mark3/brief2/brief3/supplement2/objective PDFs.
"""
from pathlib import Path
import collections,hashlib,json,re,sys
import fitz
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1])
p=ROOT/'dist/dse2022-marking-reference.js';s=p.read_text();prefix='(function(root){const data=';suffix=s[s.index(';if(typeof module'):];d=json.loads(s[len(prefix):s.index(';if(typeof module')])
assert all('dse2022-q'+str(n) in d['questions'] for n in range(7,11))
docs={n:fitz.open(SRC/n) for n in ['mark2.pdf','mark3.pdf','brief2.pdf','brief3.pdf','supplement2.pdf','objective.pdf']};SOURCE_FILE='mark2.pdf'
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

refs={n:{'group':2 if n==14 else 3 if n in [11,12] else None,'blocks':[],'examples':[],'originalPages':[],'meetingPages':[],'teacherPages':[]} for n in range(11,15)}
coverage=[]
for source,pages,expected in [('mark3.pdf',range(4,8),[11,12]),('mark2.pdf',range(10,15),[14])]:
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
expected={11:[3,3,3,2,2,1,1,1,0,0,0],14:[4,4,3,3,2,2,2,2,1,1,1,0,0]}
for n,scores in expected.items():
 assert [e['score'] for e in refs[n]['examples']]==scores
 assert [e['index'] for e in refs[n]['examples']]==list(range(1,len(scores)+1))
def text_pages(file,ns):return [{'file':file,'page':i,'text':docs[file][i-1].get_text()} for i in ns]
refs[11]['meetingPages']=text_pages('brief3.pdf',range(20,43));refs[12]['meetingPages']=text_pages('brief3.pdf',range(43,56))
refs[13]['objectiveAnswers']=['錯誤','正確'];refs[13]['teacherPages']=text_pages('objective.pdf',[1]);refs[13]['blocks']=[{'kind':'paragraph','text':'第13題：(i) 錯誤（2分）；(ii) 正確（2分）。依原客觀題答案核對。','bold':False,'sourceFile':'objective.pdf','sourcePage':1}]
refs[14]['meetingPages']=text_pages('brief2.pdf',range(44,70))+text_pages('supplement2.pdf',range(33,42))
refs[11]['notes']=['完整保留11份定稿長答、全部原評語及3至0分各層次。只說職業／事業的分別，沒有扣連醫生工作的特點，最高1分；若一邊正確而另一邊有嚴重誤解，會議第36頁仍判0分。不能僅憑出現醫生一詞當作已說明工作特點。']
refs[12]['notes']=['完整保留兩欄2／1／0分分類。答案須為名詞，非名詞最高1分；漂流的破船須指相關的人，僅扣破的意涵而只說受挫後的狀況最高1分。欠「的人」、表述欠佳與概念錯誤按原表分開保留，不互改分數。']
refs[14]['notes']=['完整保留13份定稿長答、全部原評語、詩歌內容與寓意對照及合併入品表；含兩份4分及四份2分原例，同分不合併。',
 '核卷補充第34頁：只指出詩歌主旨，未解說「半人半神走了」的意涵，最高2分；半人半神或神所指欠準確而未錯解核心概念，仍可1或2分。第36頁：以第五段內容分析神的意涵，如準確可3或4分。',
 '簡報只展示部分舉隅，定稿13份全部保留。簡報第56頁頁題寫舉隅1，但表內為舉隅10（1分），按定稿第10例及表內編號核對，不錯配為第1例4分。']
d['questions'].update({'dse2022-q'+str(n):r for n,r in refs.items()});d['questions']=dict(sorted(d['questions'].items(),key=lambda kv:int(kv[0].split('-q')[1])))
d.update(scope='乙部第7至14題，共31分；第15至23題待後續批次',completedQuestions=list(range(7,15)),pendingQuestions=list(range(15,24)),status='partial')
p.write_text(prefix+json.dumps(d,ensure_ascii=False,separators=(',',':'))+suffix)
lines=['2022完整評分參考：已核對第7–14題',*d['generalPrinciples']];pages={}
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
a['convertedSourcePages']=[{'file':file,'page':n} for file,n in sorted(pages)]
a['batch2Coverage']=coverage;a['batch2Examples']=24
a_path.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'newExamples':24,'totalExamples':sum(len(r['examples']) for r in d['questions'].values()),'sourceTextPages':len(pages),'questions':a['questions']},ensure_ascii=False))
