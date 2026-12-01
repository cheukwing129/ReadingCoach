"""Rebuild the teacher-only 2026 reference from the audited original files.
Usage: CODEX_PRIMARY_RUNTIME_PYTHON scripts/build-2026-marking-reference.py SOURCE_DIR
"""
from pathlib import Path
import sys,json,re,hashlib
import fitz
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table,_Cell
from PIL import Image
from io import BytesIO
ROOT=Path(__file__).resolve().parent.parent
SRC=Path(sys.argv[1]);OUT=ROOT/'dist/marking/2026';OUT.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ids={'mark2.pdf':'1kpmPG--yiKUFnzkST2D0dlLXiM0Ojfux','mark3.pdf':'1z-p_TjgpEEJfu3b8DTyfbDv6_PceGBu3','mark4.pdf':'1L5CMlPmucs5xQiqT5aY67nXqR2_D1MU1','mark2.docx':'1zr40NPwUdFBRse9PU8xpZWCCoGmVegg1','mark3.docx':'1AB8mIPRMjN4q74uzrOQFQeVZyirLXIU6','mark4.docx':'1je6S1620njgbBnyNkXHLfEcPBykhyvKW','brief2.pdf':'14WT5aL5rSTiN0hF5kbbghDI6Lk3Gc2gj','brief3.pdf':'1GwVPEdHndvYTmk0bP9x0V5dsMRWc1CoN','brief4.pdf':'1HlBcOi5dDBzvmp4IjlTpV1HuW9tHy__N','teacher.pdf':'1FxEUiy0N3oX56O3oAO7NQLvh0M00cw2g'}
def text_block(p):
 return {'kind':'paragraph','text':p.text,'bold':bool(p.text.strip()) and all(r.bold for r in p.runs if r.text.strip())}
def table_block(e,d):
 table=Table(e,d);rows=[];active={}
 for tr in table._tbl.tr_lst:
  row=[];column=0;nextactive={}
  for tc in tr.tc_lst:
   cell=_Cell(tc,table);span=tc.grid_span;merge=tc.vMerge
   if merge=='continue' and column in active:
    origin=active[column];origin['rowSpan']=origin.get('rowSpan',1)+1;nextactive[column]=origin
   else:
    v={'text':cell.text,'colSpan':span,'rowSpan':1};row.append(v)
    if merge=='restart':nextactive[column]=v
   column+=span
  rows.append(row);active=nextactive
 return {'kind':'table','rows':rows,'widths':[c.width.twips if c.width else 1 for c in table.columns]}
reference={};general=[];coverage=[]
for g in [2,3,4]:
 doc=Document(SRC/f'mark{g}.docx');current=None
 for idx,e in enumerate(doc.element.body):
  if e.tag.endswith('}p'):
   p=Paragraph(e,doc);t=p.text
   if not t.strip():continue
   if g==2 and idx in [26,27,28]:general.append(t)
   match=re.match(r'^\s*(\d+)\s*\.',t)
   if match:
    n=int(match[1]);current=n if n>=9 else None
    if current:reference[n]={'group':g,'blocks':[],'examples':[]}
   if current:reference[current]['blocks'].append({**text_block(p),'sourceBodyIndex':idx})
  elif e.tag.endswith('}tbl') and current:
   b=table_block(e,doc);b['sourceBodyIndex']=idx;reference[current]['blocks'].append(b)
   if b['rows'][0][0]['text'].strip()=='品第' and '答案舉隅' in b['rows'][0][1]['text']:
    for i,original_row in enumerate(Table(e,doc).rows[1:],1):
     row=[{'text':c.text} for c in original_row.cells]
     score=re.search(r'([0-9]+)分',row[0]['text'])
     if not score:raise ValueError((g,current,idx,i,row))
     reference[current]['examples'].append({'index':i,'score':int(score[1]),'band':row[0]['text'],'text':row[1]['text'],'comment':row[2]['text']})
 # Every non-empty paragraph and unique cell of each relevant source block is retained.
 for n,r in reference.items():
  if r['group']==g:
   raw=json.dumps(r['blocks'],ensure_ascii=False,sort_keys=True);coverage.append({'question':n,'group':g,'sourceBodyIndices':[b['sourceBodyIndex'] for b in r['blocks']],'blocksSha256':hashlib.sha256(raw.encode()).hexdigest(),'numberedExamples':len(r['examples'])})
mark_pages={9:('mark2.pdf',range(2,6)),13:('mark2.pdf',[6]),17:('mark2.pdf',range(7,11)),14:('mark3.pdf',[2]),18:('mark3.pdf',range(3,8)),19:('mark3.pdf',range(8,12)),25:('mark4.pdf',[3,4]),26:('mark4.pdf',range(4,7))}
brief_pages={9:('brief2.pdf',range(12,37)),13:('brief2.pdf',range(37,54)),17:('brief2.pdf',range(54,79)),14:('brief3.pdf',range(3,12)),18:('brief3.pdf',range(12,42)),19:('brief3.pdf',range(42,63)),25:('brief4.pdf',range(15,31)),26:('brief4.pdf',range(31,55))}
teacher_pages={9:range(42,50),10:[50,51],11:[52,53],12:[54],13:[55],14:[56],15:[57],16:[58,59],17:range(60,67),18:range(67,74),19:range(74,79),20:[79],21:[80],22:[81],23:[82],24:[83],25:[84],26:range(85,89)}
# Page images preserve handwritten samples, red annotations, merged tables, and score labels.
images={};documents={name:fitz.open(SRC/name) for name in ids if name.endswith('.pdf')}
def page_record(name,n):
 key=(name,n)
 if key not in images:
  page=documents[name][n-1];fname=f'{Path(name).stem}-{n:03}.webp';dest=OUT/fname
  zoom=1400/page.rect.width
  pix=page.get_pixmap(matrix=fitz.Matrix(zoom,zoom),alpha=False)
  im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples);im.save(dest,format="WEBP",quality=80,method=6)
  images[key]={'file':name,'page':n,'image':'marking/2026/'+fname,'text':page.get_text(),'sha256':sha(dest),'width':im.width,'height':im.height}
 return images[key]
for n in range(9,27):
 r=reference.setdefault(n,{'group':None,'blocks':[],'examples':[]})
 r['originalPages']=[page_record(mark_pages[n][0],p) for p in mark_pages.get(n,('',[]))[1]] if n in mark_pages else []
 r['meetingPages']=[page_record(brief_pages[n][0],p) for p in brief_pages.get(n,('',[]))[1]] if n in brief_pages else []
 r['teacherPages']=[page_record('teacher.pdf',p) for p in teacher_pages[n]]
# Keep the source's actual words and marks, including mistaken content in candidate examples.
data={'year':2026,'verifiedAt':'2026-12-01','scope':'乙部第9至26題，56分','generalPrinciples':general,'questions':{f'dse2026-q{n}':r for n,r in sorted(reference.items())},'teacherGeneralPages':[page_record('teacher.pdf',n) for n in [89,91,92,93,94,95]],'sources':[{'file':name,'fileId':id,'url':f'https://drive.google.com/file/d/{id}/view','sha256':sha(SRC/name),'pages':len(documents[name]) if name.endswith('.pdf') else None} for name,id in ids.items()]}
js='(function(root){const data='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';if(typeof module===\'object\'&&module.exports)module.exports=data;else root.ReadingCoachMarking2026=data;})(typeof window!==\'undefined\'?window:globalThis);\n'
(ROOT/'dist/dse2026-marking-reference.js').write_text(js)
manifest={'verifiedAt':data['verifiedAt'],'scope':data['scope'],'sources':data['sources'],'questions':sorted(coverage,key=lambda r:r['question']),'images':len(images),'imageBytes':sum(p.stat().st_size for p in OUT.glob('*.webp')),'imageManifest':[{'file':r['file'],'page':r['page'],'image':r['image'],'sha256':r['sha256']} for r in images.values()]}
(ROOT/'docs/marking/dse2026-complete-reference-audit.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'questions':len(reference),'numberedLongExamples':sum(len(r['examples']) for r in reference.values()),'images':len(images),'imageBytes':manifest['imageBytes']},ensure_ascii=False))
