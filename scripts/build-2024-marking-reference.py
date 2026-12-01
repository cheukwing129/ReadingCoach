"""Build a complete, source-preserving 2024 teacher reference from original PDFs.
Usage: primary runtime Python scripts/build-2024-marking-reference.py SOURCE_DIR
"""
from pathlib import Path
import sys,json,re,hashlib
import fitz
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1]);OUT=ROOT/'dist/marking/2024';OUT.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ids={'mark2.pdf': '1gZll6bbC_LgSrdGIpjE0FYePqtVFrJWW', 'mark3.pdf': '1-7fG6VrdBKpsCBbCJZspPyHCINPIwATL', 'mark4.pdf': '1-C1LLeX2v2vqDUAdNK2xP4FkGGFDVX1H', 'brief2.pdf': '1Opb1GcoFO7JNC5JAF3AjtLLgosK_6lxF', 'brief3.pdf': '1Qyl43tLY998JUGPw6KrZcK-W_l5j53d8', 'brief4.pdf': '1BlLx1X_UxvS7T3ioq8u_8ADolaKaFJ-3', 'teacher.pdf': '1yzgSEcPnXn67VAaeXwqC_JTqaErA2QuL', 'objective.pdf': '1dIXqiJ0ehEi4bprasZwB9LlurVFukw5e', 'analysis.pdf': '1m_iix4blQXBbH46ApYDxi17WaPy5yvzI', 'samples.pdf': '12Yn_BjEI-eORdDTM2OoTLk7O5gVc-PTM', 'sampleScores.pdf': '1cBnmhCJflNj08gJzpw9WVoYlLuhCEaHJ', 'checkSamples.pdf': '1__sd9LkiVu0ZwadwQ01_NweD5uhiL0JS'}
D={name:fitz.open(SRC/name) for name in ids};refs={};coverage=[]
def table_block(t,page):
 values=t.extract();rows=[]
 for ri,row in enumerate(t.rows):
  out=[]
  for ci,rect in enumerate(row.cells):
   if rect is None:continue
   # Coordinates of a merged cell extend to its last row; skipped None cells are continuations.
   rs=sum(1 for rr in t.rows[ri:] if rr.bbox[1]<rect[3]-.5)
   boundaries=[c[0] for c in t.rows[0].cells if c is not None]
   cs=sum(rect[0]-.5<=x<rect[2]-.5 for x in boundaries)
   out.append({'text':values[ri][ci] or '', 'rowSpan':max(1,rs),'colSpan':max(1,cs)})
  rows.append(out)
 return {'kind':'table','rows':rows,'widths':[c[2]-c[0] for c in t.rows[0].cells if c is not None],'sourcePage':page}
def page_blocks(page,n):
 tables=[]
 for t in page.find_tables().tables:
  rows=t.extract();header=''.join(v or '' for v in rows[0]).replace(' ','')
  if any(header.startswith(s) for s in ['品第','分額','分題','正確答案','字詞']):tables.append(t)
 out=[(t.bbox[1],table_block(t,n),t) for t in tables]
 for block in page.get_text('dict')['blocks']:
  if 'lines' not in block:continue
  pending=[];y=None
  def flush():
   nonlocal pending,y
   if pending:out.append((y,{'kind':'paragraph','text':''.join(pending),'bold':False,'sourcePage':n},None));pending=[];y=None
  for line in block['lines']:
   bbox=line['bbox'];cy=(bbox[1]+bbox[3])/2;cx=(bbox[0]+bbox[2])/2
   if cy<55 or cy>page.rect.height-40:continue
   if any(fitz.Rect(t.bbox).contains(fitz.Point(cx,cy)) for t in tables):flush();continue
   text=''.join(s['text'] for s in line['spans'])
   if text.strip().isdigit():continue  # Original PDF page numbers are not marking content.
   if text.strip():
    if y is None:y=bbox[1]
    pending.append(text)
  flush()
 return sorted(out,key=lambda x:x[0])
for group in [2,3,4]:
 current=None;last_band=''
 for pi,page in enumerate(D[f'mark{group}.pdf'],1):
  if pi==1:continue
  for _,b,t in page_blocks(page,pi):
   if b['kind']=='paragraph':
    match=re.match(r'^\s*(\d+)\s*\.',b['text'])
    if match:
     n=int(match[1]);current=n if n>=9 else None
     if current not in refs and current:refs[current]={'group':group,'blocks':[],'examples':[]}
     # Repeated 18.(iii), 20.(ii), etc retain their separate instructions in the same original question.
     if current and not refs[current]['blocks']:last_band=''
   if not current:continue
   b['sourceFile']=f'mark{group}.pdf'
   if t and t.col_count==3 and '答案舉隅' in (t.extract()[0][1] or ''):
    b['examples']=[];long=t.extract()[0][0].replace(' ','')=='品第'
    for row in t.extract()[1:]:
     band,answer,comment=row
     if band and band.strip():last_band=band
     m=re.search(r'([0-9]+)\s*分',last_band)
     if not m:raise ValueError(('unresolved score',group,pi,row))
     answer=answer or '';index=re.match(r'\s*(\d+)\s*\.',answer)
     if not index and answer.strip():
      previous=refs[current]['examples'][-1]
      previous['text']+='\n'+answer;previous['comment']+='\n'+(comment or '')
      previous.setdefault('continuationPages',[]).append(pi)
      continue
     e={'id':f'p{pi}-r{len(b["examples"])+1}','index':int(index[1]) if index else len(refs[current]['examples'])+1,'score':int(m[1]),'band':last_band,'text':answer,'comment':comment or '', 'sourcePage':pi,'kind':'long' if long else 'short'}
     b['examples'].append(e);refs[current]['examples'].append(e)
   refs[current]['blocks'].append(b)
# Exact general principles are common to the final papers; whitespace normalized only for display.
general=['文句不通而嚴重影響答案的準確度，可扣1分；行文稍欠通順而不影響文意者，不必扣分。','除正確答案外，尚列舉其他不相干冗文，而嚴重影響文意者，扣1分；冗文與答案相矛盾，給0分；冗文若不影響文意者，不必扣分。','每道分題最多只扣1分。']
mark_pages={11:('mark2.pdf',[2,3]),13:('mark2.pdf',range(3,8)),17:('mark2.pdf',[8]),15:('mark3.pdf',range(2,6)),16:('mark3.pdf',[6]),20:('mark3.pdf',range(7,11)),23:('mark4.pdf',[3]),24:('mark4.pdf',range(4,7)),27:('mark4.pdf',range(6,9))}
brief_pages={11:('brief2.pdf',range(2,29)),13:('brief2.pdf',range(29,61)),17:('brief2.pdf',range(61,70)),15:('brief3.pdf',range(2,29)),16:('brief3.pdf',range(29,53)),20:('brief3.pdf',range(53,72)),23:('brief4.pdf',range(10,16)),24:('brief4.pdf',range(16,35)),27:('brief4.pdf',range(35,56))}
teacher_pages={9:[42],10:[43],11:[44,45],12:[46],13:range(47,52),14:[52],15:range(53,58),16:[58,59,60],17:[61],18:[62],19:[63],20:range(64,71),21:[71],22:[72],23:[73],24:range(74,79),25:[79],26:[80,81],27:range(82,90)}
analysis_pages={11:[11,12],13:range(13,21),24:[21],27:[22,23,24]}
sample_pages={23:[2],24:[3,4],27:[5,6]}
check_pages={24:[2],27:[3,4]}

images={}
def image(name,n):
 key=(name,n)
 if key not in images:
  p=D[name][n-1];dest=OUT/f'{Path(name).stem}-{n:03}.webp'
  if dest.exists():im=Image.open(dest)
  else:
   pix=p.get_pixmap(matrix=fitz.Matrix(1400/p.rect.width,1400/p.rect.width),alpha=False);im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples);im.save(dest,format='WEBP',quality=80,method=6)
  images[key]={'file':name,'page':n,'image':'marking/2024/'+dest.name,'text':p.get_text(),'sha256':sha(dest),'width':im.width,'height':im.height}
 return images[key]
for n in range(9,28):
 r=refs.setdefault(n,{'group':None,'blocks':[],'examples':[]})
 for k,mapping in [('originalPages',mark_pages),('meetingPages',brief_pages)]:r[k]=[image(mapping[n][0],p) for p in mapping[n][1]] if n in mapping else []
 r['teacherPages']=[image('teacher.pdf',p) for p in teacher_pages[n]]
 if n in [9,10,12,14,18,19,21,22,25,26]:r['teacherPages'].append(image('objective.pdf',1))
 for name,pages in [('analysis.pdf',analysis_pages.get(n,[])),('samples.pdf',sample_pages.get(n,[])),('checkSamples.pdf',check_pages.get(n,[]))]:
  r['meetingPages'].extend(image(name,p) for p in pages)
 if n in sample_pages:r['meetingPages'].append(image('sampleScores.pdf',1))
refs[20]['notes']=['第2例跨定稿第8至9頁，已接合全文，保留原有4分；並未把第9頁續文當作另一份例答。']
refs[27]['notes']=['評卷操作補充：就「棺槨衣衾，不害為達」作合理分析，最高可入上品；只以「死則已矣，何必更埋」說明，最高可入中品。詳見閱卷員會議第40至41頁；定稿及原頁分別保留。']

data={'year':2024,'verifiedAt':'2026-12-01','scope':'乙部第9至27題，49分','generalPrinciples':general,'questions':{f'dse2024-q{n}':r for n,r in sorted(refs.items())},'teacherGeneralPages':[image('teacher.pdf',p) for p in [90,92,93,94,95,96,97,98,99]]+[image('analysis.pdf',p) for p in [2,3,5,7]],'sources':[{'file':name,'fileId':id,'url':f'https://drive.google.com/file/d/{id}/view','sha256':sha(SRC/name),'pages':len(D[name])} for name,id in ids.items()]}
js='(function(root){const data='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';if(typeof module===\'object\'&&module.exports)module.exports=data;else root.ReadingCoachMarking2024=data;})(typeof window!==\'undefined\'?window:globalThis);\n'
(ROOT/'dist/dse2024-marking-reference.js').write_text(js)
manifest={'verifiedAt':data['verifiedAt'],'scope':data['scope'],'sources':data['sources'],'questions':[{'question':n,'group':r['group'],'blocks':len(r['blocks']),'examples':len(r['examples']),'longExamples':sum(e['kind']=='long' for e in r['examples']),'scores':[e['score'] for e in r['examples']],'notes':r.get('notes',[])} for n,r in sorted(refs.items())],'images':len(images),'imageBytes':sum(p.stat().st_size for p in OUT.glob('*.webp')),'imageManifest':[{'file':r['file'],'page':r['page'],'image':r['image'],'sha256':r['sha256']} for r in images.values()]}
(ROOT/'docs/marking/dse2024-complete-reference-audit.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:manifest[k] for k in ['questions','images','imageBytes']},ensure_ascii=False))
