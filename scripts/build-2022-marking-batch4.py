"""Complete reviewed 2022 reference with Q18–23; text only.
Usage: primary runtime Python scripts/build-2022-marking-batch4.py SOURCE_DIR
Requires existing Q7–17 and mark4.pdf, brief4.pdf, objective.pdf.
"""
from pathlib import Path
import collections,hashlib,json,re,sys
import fitz
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1])
p=ROOT/'dist/dse2022-marking-reference.js';s=p.read_text();prefix='(function(root){const data=';suffix=s[s.index(';if(typeof module'):];d=json.loads(s[len(prefix):s.index(';if(typeof module')])
assert all('dse2022-q'+str(n) in d['questions'] for n in range(7,18))
docs={n:fitz.open(SRC/n) for n in ['mark4.pdf','brief4.pdf','objective.pdf']};SOURCE_FILE='mark4.pdf'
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

refs={n:{'group':4 if n>=20 else None,'blocks':[],'examples':[],'originalPages':[],'meetingPages':[],'teacherPages':[]} for n in range(18,24)}
current=None;band='';coverage=[]
for pi in range(3,10):
 for _,b,table in page_blocks(docs['mark4.pdf'][pi-1],pi):
  match=re.match(r'^\s*(\d+)\s*\.',b['text']) if b['kind']=='paragraph' else None
  if match:current=int(match[1]);band=''
  if current not in [20,21,22,23]:continue
  if table and current==20 and table.col_count==2 and '正確答案' in table.extract()[0][0]:
   b['examples']=[]
   for ri,row in enumerate(table.extract()):
    answer,comment=row
    if comment=='說明':band=answer;continue
    score=re.search(r'(\d+)\s*分',band);index=re.match(r'\s*(\d+)\s*\.',answer or '')
    assert score and index,(pi,row)
    e={'id':f'mark4-p{pi}-r{ri}','index':int(index[1]),'score':int(score[1]),'band':band,'text':answer,'comment':comment or '',
     'sourceFile':'mark4.pdf','sourcePage':pi,'sourceRow':ri,'kind':'long'}
    b['examples'].append(e);refs[current]['examples'].append(e)
  elif table and table.col_count==3 and table.extract()[0][1]=='答案舉隅':
   b['examples']=[];last_comment=''
   for ri,row in enumerate(table.extract()[1:],1):
    level,answer,comment=row
    if level and level.strip():band=level
    score=re.search(r'(\d+)\s*分',band);index=re.match(r'\s*(\d+)\s*\.',answer or '')
    assert score and index,(pi,row)
    shared=comment is None and table.rows[ri].cells[2] is None
    if shared:comment=last_comment
    elif comment:last_comment=comment
    e={'id':f'mark4-p{pi}-r{ri}','index':int(index[1]),'score':int(score[1]),'band':band,'text':answer,'comment':comment or '',
     'sourceFile':'mark4.pdf','sourcePage':pi,'sourceRow':ri,'kind':'long'}
    if shared:e['sharedSourceComment']=True
    b['examples'].append(e);refs[current]['examples'].append(e)
  refs[current]['blocks'].append(b)
 coverage.append({'file':'mark4.pdf','page':pi,'bodyCJKMultisetMatches':True})
expected={20:[2,2,2,1,1,0,0],21:[3,3,3,2,2,1,1,1,1,1,0,0,0],23:[4,4,3,2,2,1,1,0,0]}
for n,scores in expected.items():
 assert [e['score'] for e in refs[n]['examples']]==scores
 assert [e['index'] for e in refs[n]['examples']]==list(range(1,len(scores)+1))
def text_pages(file,ns):return [{'file':file,'page':i,'text':docs[file][i-1].get_text()} for i in ns]
for n,a in {18:'C',19:'D'}.items():
 refs[n]['objectiveAnswer']=a;refs[n]['teacherPages']=text_pages('objective.pdf',[1]);refs[n]['blocks']=[{'kind':'paragraph','bold':False,'text':f'第{n}題：{a}（2分）。依原客觀題答案核對。','sourceFile':'objective.pdf','sourcePage':1}]
for n,ns in {20:range(11,23),21:range(23,45),22:range(45,50),23:range(50,78)}.items():refs[n]['meetingPages']=text_pages('brief4.pdf',ns)
refs[20]['notes']=['完整保留7份定稿原例及原評語（2、2、2、1、1、0、0分），分清仍有國籍之分／偏私國民，與只是說遺弓不用找。只摘錄原文而不解釋0分；把不大理解為弓的尺寸屬錯誤。']
refs[21]['notes']=['完整保留13份定稿長答及原評語。只說老子視萬物一體的原例可2分；只指出孔子仍有人物之分、欠老子正面說明的原例1分；只說動物也可得弓而欠整體境界的原例1分，不按哲理詞命中自動判高分。']
refs[22]['notes']=['兩分題各1分、答案不可多於兩字，原稿全部接受／不接受分類保留。會議第49頁的第22(ii)樣本A明列仁道1分，另保留為補充接受答案；不以定稿分類表未列此詞便當成錯誤。兩欄的互助、死亡及名利、輸贏等不接受答案按各自分題保存。']
refs[23]['notes']=['完整保留9份定稿長答及原評語（4、4、3、2、2、1、1、0、0分）。原例第6、7份共用合併評語，在兩例均保留並記錄來源共用。',
 '入品表保留：未獨立詮釋藏天下於天下，若仍以魚相忘的寓意合理說明不遺失的因果，可3分；4分須兼有合理詮釋及清晰因果。只說破除相對概念的口號，原例第7份1分；以平常心面對失物、保住人格的原例第8份0分。']
d['questions'].update({'dse2022-q'+str(n):r for n,r in refs.items()});d['questions']=dict(sorted(d['questions'].items(),key=lambda kv:int(kv[0].split('-q')[1])))
d.update(scope='乙部第7至23題，共56分；完整轉換文字',completedQuestions=list(range(7,24)),pendingQuestions=[],status='complete')
d['teacherGeneralPages']=text_pages('mark4.pdf',[2])+text_pages('brief4.pdf',range(2,6))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ids={'mark4.pdf':'1kDk2ssQ1lllUaRoql-_oj0Dy7-xMidO4','brief4.pdf':'14VvgOOX2W1qAk5Toqqad1_el59Ibm2NF'}
d['sources']=[x for x in d['sources'] if x['file'] not in ids]+[{'file':name,'fileId':id,'url':f'https://drive.google.com/file/d/{id}/view','sha256':sha(SRC/name),'bytes':(SRC/name).stat().st_size,'pages':len(docs[name])} for name,id in ids.items()]
p.write_text(prefix+json.dumps(d,ensure_ascii=False,separators=(',',':'))+suffix)
lines=['2022完整評分參考：已核對乙部第7–23題',*d['generalPrinciples']];pages={}
for id,r in d['questions'].items():
 lines.extend(['\n'+id,*r.get('notes',[])])
 for b in r['blocks']:lines.append(b['text'] if b['kind']=='paragraph' else '\n'.join('\t'.join(c['text'] for c in row) for row in b['rows']))
 for k in ['originalPages','meetingPages','teacherPages']:
  for pp in r[k]:pages[(pp['file'],pp['page'])]=pp
for pp in d['teacherGeneralPages']:pages[(pp['file'],pp['page'])]=pp
lines.append('\n補充轉換文字')
for (file,n),pp in sorted(pages.items()):lines.append(f'\n{file} 第{n}頁\n'+pp['text'])
(ROOT/'dist/marking/2022/reference-text.txt').write_text('\n'.join(line.rstrip() for line in '\n'.join(lines).splitlines()).strip()+'\n')
a_path=ROOT/'docs/marking/dse2022-complete-reference-audit.json';a=json.loads(a_path.read_text())
for k in ['status','scope','completedQuestions','pendingQuestions','sources']:a[k]=d[k]
a['questions']=[{'question':int(k.split('-q')[1]),'blocks':len(r['blocks']),'examples':len(r['examples']),'scores':[e['score'] for e in r['examples']]} for k,r in d['questions'].items()]
a['convertedSourcePages']=[{'file':file,'page':n} for file,n in sorted(pages)];a['batch4Coverage']=coverage;a['batch4Examples']=29
# Source-derived general discussion excludes the unrelated designated-text Q1.
a['excludedSourceQuestions']=['mark4.pdf Q1','brief4.pdf pages 6–10 (Q1)']
a_path.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'newExamples':29,'totalExamples':sum(len(r['examples']) for r in d['questions'].values()),'sourceTextPages':len(pages),'q23SharedComment':refs[23]['examples'][6].get('sharedSourceComment')},ensure_ascii=False))
