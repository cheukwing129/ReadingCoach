"""Generate the printable Word main volume from the complete audited dataset.
Use the primary runtime Python. The reference JSON and site question JSON are inputs.
"""
from pathlib import Path
import json,sys,re
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path(__file__).resolve().parent.parent
qs=json.loads(Path(sys.argv[1]).read_text())['questions'];year=qs[0]['year']
s=(ROOT/f'dist/dse{year}-marking-reference.js').read_text();ref=json.loads(s.split('const data=',1)[1].rsplit(';if(typeof module',1)[0])
doc=Document();sec=doc.sections[0];sec.page_width=Cm(21);sec.page_height=Cm(29.7);sec.top_margin=Cm(1.7);sec.bottom_margin=Cm(1.7);sec.left_margin=Cm(1.8);sec.right_margin=Cm(1.8)
for name in ['Normal','Title','Heading 1','Heading 2','Heading 3']:
 st=doc.styles[name];st.font.name='Noto Serif CJK TC';st.font.color.rgb=RGBColor(0,0,0);st.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Noto Serif CJK TC')
 st.font.size=Pt(11 if name=='Normal' else 18 if name=='Title' else 14 if name=='Heading 1' else 12)
st=doc.styles['Normal'];st.paragraph_format.line_spacing=Pt(18);st.paragraph_format.space_after=Pt(4)
# Page numbers help teachers locate examples while marking.
f=sec.footer.paragraphs[0];f.alignment=1;fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');f._p.append(fld)
def p(text,bold=False,keep=False):
 x=doc.add_paragraph();x.paragraph_format.keep_with_next=keep;x.paragraph_format.widow_control=True;x.add_run(re.sub('[\ue000-\uf8ff]','•',text.strip())).bold=bool(bold);return x
def add_matrix(b):
 rows=b['rows'];cols=max(sum(c['colSpan'] for c in r) for r in rows);t=doc.add_table(rows=len(rows),cols=cols);t.autofit=False;t.style='Table Grid';total=sum(b['widths']);widths=[17.4*w/total for w in b['widths']]
 for col,w in zip(t.columns,widths):col.width=Cm(w)
 occupied=set()
 for ri,row in enumerate(rows):
  ci=0
  for cell in row:
   while (ri,ci) in occupied:ci+=1
   c=t.cell(ri,ci);rs=cell['rowSpan'];cs=cell['colSpan']
   if rs>1 or cs>1:c=c.merge(t.cell(ri+rs-1,ci+cs-1))
   c.text=cell['text']
   for rr in range(ri,ri+rs):
    for cc in range(ci,ci+cs):occupied.add((rr,cc))
   for para in c.paragraphs:
    para.paragraph_format.space_after=Pt(3);para.paragraph_format.line_spacing=Pt(16)
    for run in para.runs:run.font.size=Pt(10)
   ci+=cs
  trpr=t.rows[ri]._tr.get_or_add_trPr();trpr.append(OxmlElement('w:cantSplit'))
  if ri==0:trpr.append(OxmlElement('w:tblHeader'))
 # Small comparison matrices stay together; long example tables are separate paragraphs below.
 for row in t.rows:
  for cell in row.cells:
   for para in cell.paragraphs:para.paragraph_format.keep_with_next=True
 doc.add_paragraph()
doc.add_paragraph(str(year)+'年DSE中文閱讀完整評分參考',style='Title')
p('教師批改主冊 '+ref['scope'],True)
p('按原題號整理參考答案及第二、三、四組定稿的完整評分原文，保留各分數的全部原例、原評語、入品表及作答方向。閱卷員會議的手寫樣本及補充原頁，可在網站老師答案表逐題展開，或勾選附圖列印。')
p('原例及原評分照錄，例答可能含考生誤述，並非每句均可當作正確解讀。')
doc.add_heading('一般評分原則',level=1)
for t in ref['generalPrinciples']:p(t)
for q in qs:
 doc.add_heading(f'第{q["number"]}題 {q["marks"]}分',level=1)
 p(q['prompt'],keep=True)
 for part in q['answerParts']:
  if part['kind']=='choice':
   vals=re.split('[、,]',part['answer']);names=[]
   for v in vals:
    item=next((c for c in part['choices'] if c['value']==v),None);names.append(v+(' '+item['text'] if item and item['text']!=v else ''))
   p(part['label']+'：'+'、'.join(names),True,keep=True)
 r=ref['questions'][q['id']]
 for note in r.get('notes',[]):p(note,True)
 if r['blocks']:
  doc.add_heading('定稿完整原文',level=2)
  for b in r['blocks']:
   if b['kind']=='paragraph':
    t=b['text'];isheading=len(t.strip())<40 and (t.strip().endswith(('：',':')) or bool(re.match('^(上品|中上品|中下品|下品|不入品)',t.strip())));p(t,b['bold'] or isheading,isheading or b is r['blocks'][0])
   elif len(b['rows'][0])>1 and b['rows'][0][1]['text']=='答案舉隅':
    for e in b.get('examples',r['examples']):
     doc.add_heading(f'原例 {e["index"]} {e["score"]}分',level=3);p(e['text'],keep=True);p('原評語：'+e['comment']).paragraph_format.keep_together=True
   else:add_matrix(b)
 # Later teacher meeting clarifications are preserved as separate, attributed notes.
 if (year==2026 and q['number'] in [13,14,25,26]) or (year==2025 and q['number'] in [11,12,13,16,18,19,20,25,26]) or (year==2024 and q['number'] in [11,13,15,16,17,20,23,24,27]):
  doc.add_heading('教師會議及網頁核對補充',level=2)
  for o in q['official']:
   if q['number'] in [13,14]:
    p(o.get('label',''),True)
    for a in o.get('answers',[]):p(a)
   for text in o.get('criteria',[]):p(text)
 # PDF page indexes distinguish original sources without pretending adjacent questions belong to this one.
 refs=[]
 for key,label in [('originalPages','定稿PDF'),('meetingPages','閱卷員會議'),('teacherPages','教師會議')]:
  grouped={}
  for page in r[key]:grouped.setdefault(page['file'],[]).append(page['page'])
  for filename,pages in grouped.items():refs.append(label+' '+filename+' 第'+'、'.join(str(n) for n in pages)+'頁')
 p('核對位置：'+'；'.join(refs))
doc.add_heading('原稿索引',level=1)
for source in ref['sources']:
 if source['file'].endswith('.pdf'):
  para=p(source['file']+'\n'+source['url']);para.paragraph_format.line_spacing=Pt(12);para.paragraph_format.space_after=Pt(3)
  for run in para.runs:run.font.size=Pt(9)
for element in list(doc.styles.element.iter(qn('w:pBdr')))+list(doc.element.body.iter(qn('w:pBdr'))):element.getparent().remove(element)
path=ROOT/f'dist/worksheets/{year}-complete-marking-reference.docx';path.parent.mkdir(exist_ok=True);doc.save(path);print(path)
