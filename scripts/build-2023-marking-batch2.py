"""Extend the existing reviewed 2023 reference with Q14–19. Never rebuild Q9–13.
Usage: primary-runtime Python scripts/build-2023-marking-batch2.py SOURCE_DIR
Requires mark3.pdf, mark3.docx, brief3.pptx, brief3.pdf and teacher.pdf.
"""
from pathlib import Path
import collections, hashlib, json, re, sys
import fitz
from PIL import Image
from docx import Document
ROOT=Path(__file__).resolve().parent.parent
SRC=Path(sys.argv[1]); OUT=ROOT/'dist/marking/2023'
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
js_path=ROOT/'dist/dse2023-marking-reference.js'
s=js_path.read_text(); prefix='(function(root){const data='
data=json.loads(s[len(prefix):s.index(';if(typeof module')])
assert all('dse2023-q'+str(n) in data['questions'] for n in range(9,14))
prior={k:v for k,v in data['questions'].items() if int(k.split('-q')[1])<14 or int(k.split('-q')[1])>19}
docs={n:fitz.open(SRC/n) for n in ['mark3.pdf','brief3.pdf','teacher.pdf']}
assert len(docs['mark3.pdf'])==14 and len(docs['brief3.pdf'])==126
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
    return {'kind': 'table', 'rows': rows, 'sourcePage': page, 'sourceFile': 'mark3.pdf'}


def page_blocks(page, n):
    tables = [t for t in page.find_tables().tables if t.col_count >= 3]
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
                                  'sourcePage': n, 'sourceFile': 'mark3.pdf'}, None))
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

refs={n:{'group':3 if n in [14,15,18,19] else None,'blocks':[],'examples':[]} for n in range(14,20)}
current=None; band=''; general=[]
for pi in range(2,15):
 for _,b,table in page_blocks(docs['mark3.pdf'][pi-1],pi):
  match=re.match(r'^\s*(\d+)\s*\.',b['text']) if b['kind']=='paragraph' else None
  if match:
   current=int(match[1]); assert current in refs; band=''
  if current is None: general.append(b); continue
  if table and table.col_count==3 and table.extract()[0][1]=='答案舉隅':
   b['examples']=[]
   for row in table.extract()[1:]:
    level,answer,comment=row
    if level and level.strip(): band=level
    score=re.search(r'(\d+)\s*分',band); index=re.match(r'\s*(\d+)\s*\.',answer or '')
    assert score and index,(pi,row)
    e={'id':f'p{pi}-r{len(b["examples"])+1}','index':int(index[1]),'score':int(score[1]),'band':band,
       'text':answer,'comment':comment or '', 'sourcePage':pi,'sourceFile':'mark3.pdf','kind':'long'}
    b['examples'].append(e);refs[current]['examples'].append(e)
  refs[current]['blocks'].append(b)
for n,scores in {18:[4,4,3,3,2,2,1,1,1,1,0],19:[3,3,3,2,1,1,1,0,0]}.items():
 assert [e['score'] for e in refs[n]['examples']]==scores
 assert [e['index'] for e in refs[n]['examples']]==list(range(1,len(scores)+1))
# DOCX has each merged cell once in XML; final PDF additionally repeats page headers/table headers.
cjk=lambda t:collections.Counter(re.findall(r'[\u3400-\u9fff]',t))
docx_text=''.join(Document(SRC/'mark3.docx').element.body.xpath('.//w:t/text()'))
pdf_text=''.join(p.get_text() for p in docs['mark3.pdf'])
extra=cjk(pdf_text)-cjk(docx_text)
assert not(cjk(docx_text)-cjk(pdf_text))
assert extra==cjk('試卷一閱讀能力評分參考第三組'*13+'品第答案舉隅說明'*3+'機密只限閱卷員使用'),extra
images={}
def image(name,n):
 key=name,n
 if key not in images:
  p=docs[name][n-1]; dest=OUT/f'{Path(name).stem}-{n:03}.webp'
  if not dest.exists():
   pix=p.get_pixmap(matrix=fitz.Matrix(1400/p.rect.width,1400/p.rect.width),alpha=False)
   im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples);im.save(dest,format='WEBP',quality=80,method=6)
  im=Image.open(dest)
  images[key]={'file':name,'page':n,'image':'marking/2023/'+dest.name,'text':p.get_text(),
   'sha256':sha(dest),'width':im.width,'height':im.height}
  if name=='brief3.pdf':images[key].update(originalFile='brief3.pptx',slide=n)
 return images[key]
marks={14:range(2,4),15:range(4,6),18:range(6,11),19:range(11,15)}
meetings={14:range(2,38),15:range(38,67),18:range(67,101),19:range(101,126)}
teachers={15:[118],16:[117],18:range(81,93),19:range(93,101)}
for n,r in refs.items():
 r['originalPages']=[image('mark3.pdf',p) for p in marks.get(n,[])]
 r['meetingPages']=[image('brief3.pdf',p) for p in meetings.get(n,[])]
 r['teacherPages']=[image('teacher.pdf',p) for p in teachers.get(n,[])]
 if n in [16,17]:
  old=data['questions']['dse2023-q9']['teacherPages'][-1]
  assert old['file']=='objective.pdf';r['teacherPages'].append(old)
refs[16]['objectiveAnswers']=['C','B','D'];refs[17]['objectiveAnswer']='A'
refs[14]['notes']=['第14題兩欄各2分，保留全部2／1／0分短答分類及扣分規則。「在石頭迴旋，流動得沒回頭」原表標2−1分；原例文字及分數照錄。會議補充須辨別水的形態、功能與存在意義，不以關鍵詞直接給分。']
refs[15]['notes']=['定稿題幹誤植「6分」，同版DOCX亦相同；原QAB及修訂會議第38頁均為4分，兩欄各2分。定稿原文保留，題目及總分仍採4分。',
 '定稿與修訂簡報分類有差異：仁者「能夠忍受惡劣的環境或情況」定稿列2分，簡報第51頁的近似表述列1分。「從不停留一處，不安於現狀，而是不斷前進」定稿列1分，簡報第66頁的較長版本列0分。各版本分開保留，不互改原分數。']
refs[18]['notes']=['完整保留11份定稿編號例答、原評語及4至0分各層次，同分不同例全部保留。只談生或死的一面，指出領悟可1分、闡述尚可另1分，最高2分；準確領悟兼一句引文具體而飽滿可3分。',
 '修訂會議第93頁起的舉隅編號與定稿後段不同，含額外0分答案；定稿第9、10例為各1分，並非簡報同號例答。會議全文及手寫樣本另附原頁，不以編號直接對換。']
refs[19]['notes']=['完整保留9份定稿編號原例（含三份3分與三份1分）。多於一項巧妙之處取較佳者，須結合老人的特點／意象及巧妙作用；只寫「首尾呼應」原例為1分。']
data['questions']={**prior,**{'dse2023-q'+str(n):r for n,r in refs.items()}}
data['questions']=dict(sorted(data['questions'].items(),key=lambda x:int(x[0].split('-q')[1])))
data.update(scope='乙部第9至19題；第20至25題待後續批次',completedQuestions=list(range(9,20)),pendingQuestions=list(range(20,26)))
ids={'mark3.pdf':'1ZZUaMMHHaJzd2JdbOVM3Mg4hmEMHqkhK','mark3.docx':'1Ot33nX1_aCmuIruV2cXr5g9VIzps_b2P','brief3.pptx':'1glgWYzg9eRgs0F3WAy8PEysGfBmnXHOq'}
data['sources']=[x for x in data['sources'] if x['file'] not in ids]+[{'file':n,'fileId':id,'url':f'https://drive.google.com/file/d/{id}/view','sha256':sha(SRC/n),'bytes':(SRC/n).stat().st_size,**({'pages':len(docs[n])} if n in docs else {})} for n,id in ids.items()]
data['derivedSources']=[x for x in data['derivedSources'] if x['file']!='brief3.pdf']+[{'file':'brief3.pdf','from':'brief3.pptx','method':'LibreOffice PDF conversion; one page per slide','pages':126,'sha256':sha(SRC/'brief3.pdf')}]
js_path.write_text(prefix+json.dumps(data,ensure_ascii=False,separators=(',',':'))+s[s.index(';if(typeof module'):])
audit_path=ROOT/'docs/marking/dse2023-complete-reference-audit.json'
a=json.loads(audit_path.read_text())
for k in ['scope','completedQuestions','pendingQuestions','sources','derivedSources']:a[k]=data[k]
a['questions']=[{'question':int(k.split('-q')[1]),'group':r['group'],'blocks':len(r['blocks']),'examples':len(r['examples']),'scores':[e['score'] for e in r['examples']]} for k,r in data['questions'].items()]
im={r['image']:r for r in a['imageManifest']}
im.update({r['image']:{k:r[k] for k in ['file','page','image','sha256']} for r in images.values()})
a['imageManifest']=list(im.values());a['images']=len(im)
a['contentCoverage']='All final PDF body CJK character multisets match extracted paragraphs and unique table cells, Q9–13 pages 2–11 and Q14–19 pages 2–14. Q14–19 DOCX XML text matches PDF excluding repeated page/table headers.'
audit_path.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'newExamples':20,'totalExamples':sum(len(r['examples']) for r in data['questions'].values()),'images':len(im)},ensure_ascii=False))
