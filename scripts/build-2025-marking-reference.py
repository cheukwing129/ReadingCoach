"""Build a complete, source-preserving 2025 teacher reference from original PDFs.
Usage: primary runtime Python scripts/build-2025-marking-reference.py SOURCE_DIR
"""
from pathlib import Path
import sys,json,re,hashlib
import fitz
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1]);OUT=ROOT/'dist/marking/2025';OUT.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ids={'mark2.pdf':'1k8VQe2SDq8ca0u9MrqkHIhXic5P_V-EF','mark3.pdf':'1s6BpY-w4rBAplxShhjPDMMA6wslFD0Ca','mark4.pdf':'1DjoEcfX1QfK3p3c_gBPqHRgNtH4Ew8bR','brief2.pdf':'1PWs2b1uk1OUFXU9o2tucFd8Y95WwaC4r','brief3.pdf':'1yA7lnmuZ9g4ZKOQTfah2NnG8OkrpqaWG','brief4.pdf':'1acoB6GHziKdTvfnRezlIdHu0GoyPHyfE','teacher.pdf':'1iISwvWRdejC3ikGBoP_6bvU1JUClpqVi','objective.pdf':'1onC3i8sNU3nlgujiP1xF8wFP9VLUtWe5'}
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
 return {'kind':'table','rows':rows,'widths':[1]*t.col_count,'sourcePage':page}
def page_blocks(page,n):
 tables=[]
 for t in page.find_tables().tables:
  rows=t.extract();header=''.join(v or '' for v in rows[0]).replace(' ','')
  if any(header.startswith(s) for s in ['品第','分額','分題','正確答案']):tables.append(t)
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
     e={'id':f'p{pi}-r{len(b["examples"])+1}','index':int(index[1]) if index else len(refs[current]['examples'])+1,'score':int(m[1]),'band':last_band,'text':answer,'comment':comment or '', 'sourcePage':pi,'kind':'long' if long else 'short'}
     b['examples'].append(e);refs[current]['examples'].append(e)
   refs[current]['blocks'].append(b)
# Exact general principles are common to the final papers; whitespace normalized only for display.
general=['文句不通而嚴重影響答案的準確度，可扣1分；行文稍欠通順而不影響文意者，不必扣分。','除正確答案外，尚列舉其他不相干冗文，而嚴重影響文意者，扣1分；冗文與答案相矛盾，給0分；冗文若不影響文意者，不必扣分。','每道分題最多只扣1分。']
mark_pages={11:('mark2.pdf',[2]),12:('mark2.pdf',range(3,6)),13:('mark2.pdf',range(6,10)),19:('mark2.pdf',[10]),18:('mark3.pdf',range(2,5)),20:('mark3.pdf',range(5,11)),16:('mark4.pdf',[3]),25:('mark4.pdf',range(4,7)),26:('mark4.pdf',range(7,10))}
brief_pages={11:('brief2.pdf',range(2,12)),19:('brief2.pdf',range(12,25)),12:('brief2.pdf',range(25,49)),13:('brief2.pdf',range(49,76)),18:('brief3.pdf',range(2,41)),20:('brief3.pdf',range(41,94)),16:('brief4.pdf',range(9,16)),25:('brief4.pdf',range(16,37)),26:('brief4.pdf',range(37,66))}
teacher_pages={9:[47],10:[48],11:[49],12:range(50,54),13:range(54,60),14:range(60,64),15:[64,65],16:[66,67],17:[68,69,70],18:[71,72,73],19:[74],20:range(75,83),21:[83,84],22:[85],23:[86],24:[87],25:range(88,93),26:range(93,101)}
images={}
def image(name,n):
 key=(name,n)
 if key not in images:
  p=D[name][n-1];dest=OUT/f'{Path(name).stem}-{n:03}.webp'
  if dest.exists():im=Image.open(dest)
  else:
   pix=p.get_pixmap(matrix=fitz.Matrix(1400/p.rect.width,1400/p.rect.width),alpha=False);im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples);im.save(dest,format='WEBP',quality=80,method=6)
  images[key]={'file':name,'page':n,'image':'marking/2025/'+dest.name,'text':p.get_text(),'sha256':sha(dest),'width':im.width,'height':im.height}
 return images[key]
for n in range(9,27):
 r=refs.setdefault(n,{'group':None,'blocks':[],'examples':[]})
 for k,mapping in [('originalPages',mark_pages),('meetingPages',brief_pages)]:r[k]=[image(mapping[n][0],p) for p in mapping[n][1]] if n in mapping else []
 r['teacherPages']=[image('teacher.pdf',p) for p in teacher_pages[n]]
 if n in [9,10,14,15,17,21,22,23,24]:r['teacherPages'].append(image('objective.pdf',1))
refs[26]['notes']=['版本差異：第四組定稿第9頁的第8例列為0分；閱卷員會議簡報第52頁標為1分並註「理解錯誤」。主冊及定稿原例按定稿保留0分，簡報原頁不改寫。']
data={'year':2025,'verifiedAt':'2026-12-01','scope':'乙部第9至26題，56分','generalPrinciples':general,'questions':{f'dse2025-q{n}':r for n,r in sorted(refs.items())},'teacherGeneralPages':[image('teacher.pdf',p) for p in [101,103,104,105,106,107,108,109,110,111,112]],'sources':[{'file':name,'fileId':id,'url':f'https://drive.google.com/file/d/{id}/view','sha256':sha(SRC/name),'pages':len(D[name])} for name,id in ids.items()]}
js='(function(root){const data='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';if(typeof module===\'object\'&&module.exports)module.exports=data;else root.ReadingCoachMarking2025=data;})(typeof window!==\'undefined\'?window:globalThis);\n'
(ROOT/'dist/dse2025-marking-reference.js').write_text(js)
manifest={'verifiedAt':data['verifiedAt'],'scope':data['scope'],'sources':data['sources'],'questions':[{'question':n,'group':r['group'],'blocks':len(r['blocks']),'examples':len(r['examples']),'longExamples':sum(e['kind']=='long' for e in r['examples']),'scores':[e['score'] for e in r['examples']],'notes':r.get('notes',[])} for n,r in sorted(refs.items())],'images':len(images),'imageBytes':sum(p.stat().st_size for p in OUT.glob('*.webp')),'imageManifest':[{'file':r['file'],'page':r['page'],'image':r['image'],'sha256':r['sha256']} for r in images.values()]}
(ROOT/'docs/marking/dse2025-complete-reference-audit.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:manifest[k] for k in ['questions','images','imageBytes']},ensure_ascii=False))
