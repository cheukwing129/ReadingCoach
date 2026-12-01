"""2020 first complete-reference batch Q8–10, native final2 PDF text, text only.
Usage: primary runtime Python scripts/build-2020-marking-reference.py SOURCE_DIR
Later batches must merge existing questions; this builder refuses to overwrite them.
"""
from pathlib import Path
import collections,hashlib,json,re,sys
import fitz
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1])
IDS={'final2.pdf':'1p5CCSmwkS6dN3Smd6tq6xmMXZFZNsEzv','objective.pdf':'1rV5JAsiclKADHy9CoRF02mvSAEn29OIZ'}
docs={name:fitz.open(SRC/name) for name in IDS};D=docs['final2.pdf'];coverage=[]
existing=ROOT/'docs/marking/dse2020-complete-reference-audit.json'
if existing.exists():assert json.loads(existing.read_text())['completedQuestions']==[8,9,10],'Later batch exists; merge rather than overwrite'
CJK=lambda s:collections.Counter(re.findall(r'[\u3400-\u9fff\U00020000-\U0003134f]',s))
def table_block(t,n):
 vals=t.extract();boundaries=[c[0] for c in t.rows[0].cells if c is not None];rows=[]
 for ri,row in enumerate(t.rows):
  cells=[]
  for ci,rect in enumerate(row.cells):
   if rect is None:continue
   rowspan=sum(r.bbox[1]<rect[3]-.5 for r in t.rows[ri:]);colspan=sum(rect[0]-.5<=x<rect[2]-.5 for x in boundaries)
   cells.append(dict(text=vals[ri][ci] or '',rowSpan=max(1,rowspan),colSpan=max(1,colspan)))
  rows.append(cells)
 return dict(kind='table',rows=rows,sourceFile='final2.pdf',sourcePage=n)
def page_blocks(n,ymax=None):
 page=D[n-1];ymax=ymax or page.rect.height-30
 ts=[t for t in page.find_tables().tables if t.col_count>=2 and t.bbox[3]<=ymax+.5]
 out=[(t.bbox[1],table_block(t,n),t) for t in ts];body=[]
 for block in page.get_text('dict')['blocks']:
  if 'lines' not in block:continue
  pending=[];top=None
  def flush():
   nonlocal pending,top
   if pending:out.append((top,dict(kind='paragraph',text=''.join(pending),bold=False,sourceFile='final2.pdf',sourcePage=n),None))
   pending=[];top=None
  for line in block['lines']:
   x0,y0,x1,y1=line['bbox'];cx,cy=(x0+x1)/2,(y0+y1)/2;text=''.join(s['text'] for s in line['spans'])
   if cy<30 or cy>ymax or text.strip().isdigit():continue
   body.append(text)
   if any(fitz.Rect(t.bbox).contains(fitz.Point(cx,cy)) for t in ts):flush();continue
   if text.strip():
    if top is None:top=y0
    pending.append(text)
  flush()
 extracted=''.join(b['text'] if b['kind']=='paragraph' else ''.join(c['text'] for row in b['rows'] for c in row) for _,b,_ in out)
 assert CJK(''.join(body))==CJK(extracted),(n,CJK(''.join(body))-CJK(extracted),CJK(extracted)-CJK(''.join(body)))
 coverage.append(dict(file='final2.pdf',page=n,yMin=30,yMax=ymax,bodyCJKMultisetMatches=True))
 return sorted(out,key=lambda x:x[0])
refs={n:dict(group=2 if n!=9 else None,blocks=[],examples=[],originalPages=[],meetingPages=[],teacherPages=[]) for n in [8,9,10]}
generalblocks=[b for _,b,_ in page_blocks(2)]
general=['第二組定稿一般原則（本批第8及第10題適用）：']+[''.join(b['text'] if b['kind']=='paragraph' else '\n'.join(' '.join(c['text'] for c in row) for row in b['rows']) for b in generalblocks)]
for n in [3,4]:refs[8]['blocks'].extend(b for _,b,_ in page_blocks(n))
refs[10]['blocks'].extend(b for _,b,_ in page_blocks(5))
cut=min(rect.y0 for rect in D[5].search_for('13.'))-1
refs[10]['blocks'].extend(b for _,b,_ in page_blocks(6,cut))
def split_examples(text):
 return [(m.group(1),m.group(0).strip()) for m in re.finditer(r'(?ms)^([a-z])\.\s.*?(?=^[a-z]\.\s|\Z)',text)]
def ex(letter,text,part,score,band,page):
 return dict(id=f'final2-q{8 if part else 10}-{part or "answer"}-{letter}',index=(part+'-'+letter if part else letter),sourceIndex=letter,part=part or 'answer',score=score,band=(f'({part}) ' if part else '')+band+f'；逐點合計{score}分',text=text,comment='原稿未另列評語；逐點給分與括註見例文。',sourceFile='final2.pdf',sourcePage=page,kind='long',scoreMethod='sum of original inline point annotations; original classification retained')
t8=next(b for b in refs[8]['blocks'] if b['kind']=='table')
t8['examples']=[]
score8={'iv':[3,3,3,2,2,2,2,0,0],'v':[3,3,3,3,2,2,2,1,0]}
for row in t8['rows'][1:]:
 part=row[0]['text'].strip('() ')
 for ci,cell in enumerate(row[1:],1):
  for letter,text in split_examples(cell['text']):
   e=ex(letter,text,part,score8[part][ord(letter)-97],t8['rows'][0][ci]['text'],4)
   if part=='iv' and letter=='g':e['sourceUnderlines']=['引入下文，回想寡言的父親掛念大陸老家。']
   t8['examples'].append(e);refs[8]['examples'].append(e)
assert len(refs[8]['examples'])==18
# Original e is split across PDF pages 5/6; join the same column before splitting a–j.
t10=[b for b in refs[10]['blocks'] if b['kind']=='table'];assert len(t10)==2
cols=[t10[0]['rows'][1][i]['text']+'\n'+t10[1]['rows'][0][i]['text'] for i in range(3)]
scores10=[4,4,3,2,1,2,1,0,0,0];es=[]
for ci,text in enumerate(cols):
 for letter,text in split_examples(text):
  page=6 if letter in 'fg' else 5;e=ex(letter,text,'',scores10[ord(letter)-97],t10[0]['rows'][0][ci]['text'],page)
  if letter=='e':e['sourcePages']=[5,6]
  es.append(e)
es.sort(key=lambda e:e['sourceIndex']);assert len(es)==10
refs[10]['examples']=es;t10[0]['examples']=es
# Keep source continuation data for auditing but avoid displaying duplicate partial answers.
refs[10]['blocks'].remove(t10[1]);t10[0]['sourceContinuationRows']=t10[1]['rows'];t10[0]['sourceContinuationPage']=6
refs[9].update(objectiveAnswers=['C','D'],blocks=[dict(kind='paragraph',text='第9題：(i) C（2分）；(ii) D（2分）。依原客觀題答案核對。',bold=False,sourceFile='objective.pdf',sourcePage=1)])
refs[8]['notes']=['完整保留(iv)、(v)各9份a–i原例，共18份；原分類、逐點給分及括註均照錄，卡片分數按原文括註合計，不冒充原稿另有總分。','(i)至(iii)各1分；(iv)與(i)獨立評閱。(iv)原h例1-1=0按原扣分保留，g例畫線的「引入下文」句另記metadata，原文未另標扣分。','(iv)迷惑／迷惘／好奇列不準確，但原a例中「好奇」所在原因仍標1分，e例「迷茫」標0分；原例與準則均按原文保留，不擅改分數或用詞。']
refs[10]['notes']=['完整保留a–j共10份原例及全部逐點分數、括註；原e例跨PDF第5–6頁已接合，不能截去下半句，f、g亦在第6頁。','第9(ii)答錯或未答仍須評改第10題；在世與離世兩層各2分。原b例「嚴厲可怕」標不準確但仍列4分，照原文保留。','原例的逐點合計4、4、3、2、1、2、1、0、0、0；原稿用三欄分類而沒有另列評語，括註如「未見無法彌補之意」仍完整保留在例文。']
for n in [8,10]:refs[n]['notes'].append('本批完整核對範圍為第二組定稿；另有第二組樣本試卷及核分表，尚待獨立補充，不在本批完成範圍。')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sources=[dict(file=n,fileId=id,url=f'https://drive.google.com/file/d/{id}/view',sha256=sha(SRC/n),bytes=(SRC/n).stat().st_size,pages=len(docs[n])) for n,id in IDS.items()]
d=dict(year=2020,verifiedAt='2026-12-02',scope='乙部第8至10題，共17分；第11至23題待後續批次',status='partial',sourceFormat='text',wordAvailable=False,completedQuestions=[8,9,10],pendingQuestions=list(range(11,24)),generalPrinciples=general,questions={f'dse2020-q{n}':r for n,r in refs.items()},teacherGeneralPages=[],sources=sources,verification=dict(method='Native PDF text/table extraction, independent body CJK multiset comparison and visual page review',sourceTextLayer=True,visuallyReviewedPages=[dict(file='final2.pdf',pages=[2,3,4,5,6])],numberedLongExamples=28,sourceContinuationPreserved=True))
tp=ROOT/'docs/marking/transcripts/2020-batch1.json';tp.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
(ROOT/'dist/dse2020-marking-reference.js').write_text('(function(root){const data='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root.ReadingCoachMarking2020=data;})(typeof window!=='undefined'?window:globalThis);\n")
lines=['2020完整教師評分參考：'+d['scope'],*general]
for id,r in d['questions'].items():
 lines+=['\n'+id,*r.get('notes',[])]
 for b in r['blocks']:
  if b['kind']=='paragraph':lines.append(b['text'])
  elif b.get('examples'):
   for e in b['examples']:lines.extend([e['band'],e['text'],e['comment']])
  else:lines.append('\n'.join('\t'.join(c['text'] for c in row) for row in b['rows']))
out=ROOT/'dist/marking/2020';out.mkdir(parents=True,exist_ok=True);(out/'reference-text.txt').write_text('\n'.join(lines)+'\n')
a={k:d[k] for k in ['year','verifiedAt','scope','status','sourceFormat','wordAvailable','completedQuestions','pendingQuestions','sources','verification']}
a.update(transcript=dict(path=str(tp.relative_to(ROOT)),sha256=sha(tp)),coverage=coverage,images=0,imageManifest=[],questions=[dict(question=n,blocks=len(r['blocks']),examples=len(r['examples']),scores=[e['score'] for e in r['examples']]) for n,r in refs.items()])
(ROOT/'docs/marking/dse2020-complete-reference-audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print(json.dumps(a['questions'],ensure_ascii=False))
