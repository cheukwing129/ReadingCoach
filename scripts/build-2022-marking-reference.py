"""Build 2022 text-only complete references, batch one Q7–10.
Usage: primary runtime Python scripts/build-2022-marking-reference.py SOURCE_DIR
Requires mark2.pdf, mark3.pdf, brief2.pdf, brief3.pdf, supplement2.pdf, objective.pdf, qab.pdf.
No page images or Word files are produced.
"""
from pathlib import Path
import collections,hashlib,json,re,sys
import fitz
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1])
IDS={'mark2.pdf':'1TW68R6fshLDkGRHj3yHSv2jLg4yl9B-g','mark3.pdf':'1UlYfnmJKJwHygqNU-4EpXrxDcntT6NSO',
'brief2.pdf':'1hihuzE7sv5qLBqIurbFgUuYZb71rYfb4','brief3.pdf':'19QxsUCJ1mgVkzP2bWaPhFjjRe-KzDz3j',
'supplement2.pdf':'1l098JBcXHZfmy_JCRvdIsGGuk3S5giiO','objective.pdf':'1M84YonZIIhL_HzjOQ_Kv_b-Ww_f3Te8-',
'qab.pdf':'1X08fv59jJiCVdvDcx9kbQ0dIdR6OGA5H'}
docs={n:fitz.open(SRC/n) for n in IDS};SOURCE_FILE='mark2.pdf'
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

refs={n:{'group':2 if n in [7,10] else 3 if n==8 else None,'blocks':[],'examples':[],'originalPages':[],'meetingPages':[],'teacherPages':[]} for n in range(7,11)}
coverage=[]
for source,pages,expected in [('mark2.pdf',range(3,10),[7,10]),('mark3.pdf',range(3,5),[8])]:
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
assert [e['score'] for e in refs[10]['examples']]==[4,4,3,3,2,2,1,1,0,0,0,0]
assert [e['index'] for e in refs[10]['examples']]==list(range(1,13))
SOURCE_FILE='mark2.pdf';general_blocks=[b for _,b,_ in page_blocks(docs['mark2.pdf'][1],2)]
general=[''.join(b['text'] if b['kind']=='paragraph' else '\n'.join(' '.join(c['text'] for c in row) for row in b['rows']) for b in general_blocks)]
def text_pages(file,ns):return [{'file':file,'page':i,'text':docs[file][i-1].get_text()} for i in ns]
refs[7]['meetingPages']=text_pages('brief2.pdf',range(2,18))+text_pages('supplement2.pdf',range(2,15))
refs[8]['meetingPages']=text_pages('brief3.pdf',range(2,20))
refs[9]['objectiveAnswers']=['錯誤','正確'];refs[9]['teacherPages']=text_pages('objective.pdf',[1])
refs[9]['blocks']=[{'kind':'paragraph','bold':False,'text':'第9題：(i) 錯誤（2分）；(ii) 正確（2分）。依原客觀題答案核對。','sourceFile':'objective.pdf','sourcePage':1}]
refs[10]['meetingPages']=text_pages('brief2.pdf',range(18,44))+text_pages('supplement2.pdf',range(15,33))
refs[7]['notes']=['完整保留三欄2／1／0分答案分類及原評分規則。「你」欄混入主觀／客觀或負面態度最多扣1分；混入與正確答案相矛盾的概念按原規則0分。不能只見關鍵詞便給分。','定稿第4頁上方列包含「主觀」「客觀」扣1分，但同頁2分分類表也保留「既主觀又客觀」。這兩處原文並存，均照錄並明示，不擅自刪除分類或改動分數；須連同核卷補充按完整答案判斷。']
refs[8]['notes']=['兩欄各1分，答案須四字，並須在本篇語境能視作缺失；錯別字原則不扣分，惟答案含相矛盾概念不給分。全部接受及不接受詞語分類表按原稿保留。']
refs[10]['notes']=['完整保留12份定稿原例（包括兩份4分及四份0分）、全部原評語與入品表。可舉一項同類精神活動或概括共同特點，不強制三項活動全部分析。',
 '核卷補充第15–20頁按精神性意涵、活動／例子如何喚醒及自我不足分步判斷：只指出精神性但欠如何喚醒可1分，沒有提及不足最高2分，間接顯示最高3分，明確指出最高4分。',
 '會議第43頁對樣本F按核卷小組給1分；若閱卷員判斷已概略說明如何喚醒，2分亦可接受。兩種條件按原補充保留，不強改成單一分數。']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sources=[{'file':name,'fileId':id,'url':f'https://drive.google.com/file/d/{id}/view','sha256':sha(SRC/name),'bytes':(SRC/name).stat().st_size,'pages':len(docs[name])} for name,id in IDS.items()]
data={'year':2022,'verifiedAt':'2026-12-01','status':'partial','scope':'乙部第一篇第7至10題，共16分；第11至23題待後續批次','sourceFormat':'text','wordAvailable':False,
'completedQuestions':list(range(7,11)),'pendingQuestions':list(range(11,24)),'generalPrinciples':general,'questions':{'dse2022-q'+str(n):r for n,r in refs.items()},'teacherGeneralPages':[],'sources':sources}
p=ROOT/'dist/dse2022-marking-reference.js'
p.write_text('(function(root){const data='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root.ReadingCoachMarking2022=data;})(typeof window!=='undefined'?window:globalThis);\n")
lines=['2022年完整評分參考：首批第7–10題',*general];supp={}
for id,r in data['questions'].items():
 lines.extend(['\n'+id,*r.get('notes',[])])
 for b in r['blocks']:lines.append(b['text'] if b['kind']=='paragraph' else '\n'.join('\t'.join(c['text'] for c in row) for row in b['rows']))
 for k in ['originalPages','meetingPages','teacherPages']:
  for pp in r[k]:supp[(pp['file'],pp['page'])]=pp
lines.append('\n補充轉換文字')
for (file,n),pp in sorted(supp.items()):lines.append(f'\n{file} 第{n}頁\n'+pp['text'])
out=ROOT/'dist/marking/2022';out.mkdir(exist_ok=True,parents=True);(out/'reference-text.txt').write_text('\n'.join(line.rstrip() for line in '\n'.join(lines).splitlines()).strip()+'\n')
a={k:data[k] for k in ['year','verifiedAt','status','scope','completedQuestions','pendingQuestions','sourceFormat','wordAvailable','sources']}
a.update(questions=[{'question':n,'blocks':len(r['blocks']),'examples':len(r['examples']),'scores':[e['score'] for e in r['examples']]} for n,r in refs.items()],images=0,imageManifest=[],convertedSourcePages=[{'file':file,'page':n} for file,n in sorted(supp)],coverage=coverage)
(ROOT/'docs/marking/dse2022-complete-reference-audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'questions':a['questions'],'convertedSourcePages':len(supp),'images':0},ensure_ascii=False))
