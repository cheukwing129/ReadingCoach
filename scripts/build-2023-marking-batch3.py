"""Complete Q20–25 from fourth-group DOCX and PPTX; text-only.
Usage: primary runtime Python scripts/build-2023-marking-batch3.py SOURCE_DIR
Preserves all reviewed Q9–19; no page images or Word output are generated.
"""
from pathlib import Path
import collections, hashlib, json, re, sys
from docx import Document
from docx.oxml.ns import qn
from pptx import Presentation
import fitz
ROOT=Path(__file__).resolve().parent.parent; SRC=Path(sys.argv[1])
p=ROOT/'dist/dse2023-marking-reference.js';s=p.read_text();prefix='(function(root){const data=';suffix=s[s.index(';if(typeof module'):];d=json.loads(s[len(prefix):s.index(';if(typeof module')])
assert all('dse2023-q'+str(n) in d['questions'] for n in range(9,20))
refs={n:{'group':4 if n in [24,25] else None,'blocks':[],'examples':[],'originalPages':[],'meetingPages':[],'teacherPages':[]} for n in range(20,26)}
D=Document(SRC/'mark4.docx');body=D.element.body
text=lambda e: ''.join(e.xpath('.//w:t/text()'))
def paragraph(e):
 return ''.join(''.join(c.itertext()) if c.tag==qn('w:t') else '\n' if c.tag==qn('w:br') else '\t' if c.tag==qn('w:tab') else '' for c in e.iter() if c.tag in [qn('w:t'),qn('w:br'),qn('w:tab')])
def cell_text(e):return '\n'.join(paragraph(p) for p in e.findall(qn('w:p')))
def table(e,idx):
 rows=[];active={}
 for tr in e.findall(qn('w:tr')):
  row=[];col=0
  for tc in tr.findall(qn('w:tc')):
   span=tc.find(qn('w:tcPr')+'/'+qn('w:gridSpan'));span=int(span.get(qn('w:val'))) if span is not None else 1
   merge=tc.find(qn('w:tcPr')+'/'+qn('w:vMerge'))
   if merge is not None and merge.get(qn('w:val'))!='restart':
    assert col in active;active[col]['rowSpan']+=1
   else:
    c={'text':cell_text(tc),'rowSpan':1,'colSpan':span};row.append(c)
    for x in range(col,col+span):active.pop(x,None)
    if merge is not None:active[col]=c
   col+=span
  rows.append(row)
 return {'kind':'table','rows':rows,'sourceFile':'mark4.docx','sourceElement':idx}
# Unwrap layout tables so nested semantic tables are retained independently.
def blocks(e,idx):
 if e.tag==qn('w:p'):
  t=paragraph(e)
  if t.strip():yield {'kind':'paragraph','text':t,'bold':False,'sourceFile':'mark4.docx','sourceElement':idx}
 elif e.tag==qn('w:tbl'):
  cells=[tc for tr in e.findall(qn('w:tr')) for tc in tr.findall(qn('w:tc'))]
  if len(cells)==1:
   for child in cells[0]:yield from blocks(child,idx)
  else:yield table(e,idx)
current=None;selected=[]
for idx,e in enumerate(body):
 for b in blocks(e,idx):
  m=re.match(r'\s*(24|25)\.',b['text']) if b['kind']=='paragraph' else None
  if m:current=int(m[1])
  if current is None:continue
  if not selected or selected[-1] is not e:selected.append(e)
  if b['kind']=='table' and b['rows'][0][1]['text']=='答案舉隅':
   b['examples']=[];band=''
   for ri,row in enumerate(b['rows'][1:],1):
    assert len(row) in [2,3]
    level,answer,comment=([c['text'] for c in row] if len(row)==3 else ['',*[c['text'] for c in row]])
    if level.strip():band=level
    score=int(re.search(r'(\d+)\s*分',band)[1]);index=len(refs[current]['examples'])+1
    ex={'id':f'body{idx}-r{ri}','index':index,'score':score,'band':band,'text':answer,'comment':comment,'kind':'long','sourceFile':'mark4.docx','sourceElement':idx,'sourceRow':ri}
    b['examples'].append(ex);refs[current]['examples'].append(ex)
  refs[current]['blocks'].append(b)
# Independent exact CJK multiset validation across unique source XML nodes (including nested tables).
cjk=lambda t:collections.Counter(re.findall(r'[\u3400-\u9fff\U00020000-\U0003134f]',t))
original=cjk(''.join(text(e) for e in selected))
output=cjk(''.join(b['text'] if b['kind']=='paragraph' else ''.join(c['text'] for row in b['rows'] for c in row) for r in refs.values() for b in r['blocks']))
assert original==output,(original-output,output-original)
expected={24:[4,3,3,2,2,2,1,1,0],25:[4,3,2,2,1,1,0]}
for n,scores in expected.items():assert [e['score'] for e in refs[n]['examples']]==scores
# Supplementary slides preserve all native text and every distinct table cell, no images.
P=Presentation(SRC/'brief4.pptx');assert len(P.slides)==60
def shape_text(sh):
 if sh.shape_type==6:return '\n'.join(shape_text(x) for x in sh.shapes)
 if sh.has_table:
  return '\n'.join('\t'.join(c.text for c in row.cells if not c.is_spanned) for row in sh.table.rows)
 return sh.text if sh.has_text_frame else ''
def slide(n):return {'file':'brief4.pptx','page':n,'slide':n,'text':'\n'.join(shape_text(sh) for sh in P.slides[n-1].shapes)}
for n,ns in {24:range(8,35),25:range(35,60)}.items():refs[n]['meetingPages']=[slide(i) for i in ns]
T=fitz.open(SRC/'teacher.pdf')
for n,ns in {24:range(101,106),25:range(106,112)}.items():refs[n]['teacherPages']=[{'file':'teacher.pdf','page':i,'text':T[i-1].get_text()} for i in ns]
obj=d['questions']['dse2023-q9']['teacherPages'][-1];assert obj['file']=='objective.pdf'
for n,a in {20:'D',21:'B',22:'D',23:['B','B']}.items():
 refs[n]['teacherPages']=[dict(obj)]
 if isinstance(a,list):refs[n]['objectiveAnswers']=a
 else:refs[n]['objectiveAnswer']=a
 refs[n]['blocks']=[{'kind':'paragraph','text':f'第{n}題：'+ ('；'.join(f'({i+1}) {v}（1分）' for i,v in enumerate(a)) if isinstance(a,list) else a+'（2分）')+'。依原客觀題答案核對。','bold':False,'sourceFile':'objective.pdf','sourcePage':1}]
refs[24]['notes']=['第24題完整保留定稿9份原長答及原評語；第8例定稿為1分，會議簡報第28張為0分，兩版本分開保存，以定稿分數為準。低分原例所述「問官依法處死御史」屬考生誤讀，不能當作篇章事實。',
 '只說不可有私心／不要落井下石而欠憐恤之心，最高2分；寓意準確但沒有就遭遇說明可2分。簡報第33張樣本E標「中上品2分」，品第與分數不一致，按原文保留，不擅改。']
refs[25]['notes']=['第25題完整保留定稿7份原長答及原評語，分清孔子的立場、理據與兩篇相通之處。理據含糊最高2分；完全未觸及第三篇內容，按會議第44張最高2分。',
 '定稿入品表另保留理據準確、欠相通之處而闡述平穩可2分的分支；簡報第37–38張的品第表較簡略，不能以簡表刪去定稿分支。原文「尚能含糊提出明孔子的理據」按定稿照錄。']
d['questions'].update({'dse2023-q'+str(n):r for n,r in refs.items()});d['questions']=dict(sorted(d['questions'].items(),key=lambda kv:int(kv[0].split('-q')[1])))
d.update(status='complete',scope='乙部第9至25題，共56分；完整轉換文字',completedQuestions=list(range(9,26)),pendingQuestions=[],sourceFormat='text',wordAvailable=False)
d['teacherGeneralPages']=[{'file':'teacher.pdf','page':i,'text':T[i-1].get_text()} for i in range(112,123)]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ids={'mark4.docx':'1E5bIS-uGibhyNCP8ipaKt1iRcIok5wpg','brief4.pptx':'1Pncz9HRmVTMgLAMfTp2D7_WgsIbWPFMD'}
d['sources']=[r for r in d['sources'] if r['file'] not in ids]+[{'file':name,'fileId':id,'url':f'https://drive.google.com/file/d/{id}/view','sha256':sha(SRC/name),'bytes':(SRC/name).stat().st_size} for name,id in ids.items()]
p.write_text(prefix+json.dumps(d,ensure_ascii=False,separators=(',',':'))+suffix)
# Rebuild the complete plain-text file from retained structured blocks and supplementary conversions.
lines=[];pages={}
for id,r in d['questions'].items():
 lines.extend(['\n'+id,*r.get('notes',[])])
 for b in r['blocks']:lines.append(b['text'] if b['kind']=='paragraph' else '\n'.join('\t'.join(c['text'] for c in row) for row in b['rows']))
 for k in ['originalPages','meetingPages','teacherPages']:
  for pp in r[k]:pages[(pp['file'],pp['page'])]=pp
for pp in d['teacherGeneralPages']:pages[(pp['file'],pp['page'])]=pp
lines.append('\n補充來源轉換文字（按檔案及頁碼）')
for (file,n),pp in sorted(pages.items()):lines.append(f'\n{file} 第{n}頁\n'+pp['text'])
(ROOT/'dist/marking/2023/reference-text.txt').write_text('\n'.join(line.rstrip() for line in '\n'.join(lines).splitlines()).strip()+'\n')
a_path=ROOT/'docs/marking/dse2023-complete-reference-audit.json';a=json.loads(a_path.read_text())
for k in ['status','scope','completedQuestions','pendingQuestions','sources','wordAvailable','sourceFormat']:a[k]=d[k]
a['questions']=[{'question':int(k.split('-q')[1]),'group':r['group'],'blocks':len(r['blocks']),'examples':len(r['examples']),'scores':[e['score'] for e in r['examples']]} for k,r in d['questions'].items()]
a['images']=0;a['imageManifest']=[];a['convertedSourcePages']=[{'file':file,'page':n} for file,n in sorted(pages)]
a['batch3Coverage']={'source':'mark4.docx','selectedTopLevelElements':len(selected),'sourceCJKCharacters':sum(original.values()),'extractedCJKCharacters':sum(output.values()),'uniqueCellCoverage':True,'examples':16,'q24Scores':expected[24],'q25Scores':expected[25],'scope':'Q24–25 only; excludes Q1 designated texts','supplementarySlides':52}
a_path.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'questions':len(d['questions']),'examples':sum(len(r['examples']) for r in d['questions'].values()),'sourceTextPages':len(pages),'coverage':a['batch3Coverage']},ensure_ascii=False))
