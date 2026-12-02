"""Merge Q21–23 final references; native text only. Usage: script SOURCE_DIR."""
from pathlib import Path
import collections,copy,hashlib,json,re,sys
import fitz
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1]);D=fitz.open(SRC/'final3.pdf');coverage=[]
d=json.loads((ROOT/'docs/marking/transcripts/2020-batch7.json').read_text());a0=json.loads((ROOT/'docs/marking/dse2020-complete-reference-audit.json').read_text())
assert a0['completedQuestions'] in [list(range(8,21)),list(range(8,24))],'Later batch exists; merge rather than overwrite'
CJK=lambda s:collections.Counter(re.findall(r'[\u3400-\u9fff\U00020000-\U0003134f]',s));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for name in ['final3.pdf','objective.pdf']:assert sha(SRC/name)==next(s['sha256'] for s in d['sources'] if s['file']==name)
s=(ROOT/'scripts/build-2020-marking-reference.py').read_text();helpers='def table_block'+s.split('def table_block',1)[1].split('refs=',1)[0]
helpers=helpers.replace("'final2.pdf'","'final3.pdf'").replace('def page_blocks(n,ymax=None):','def page_blocks(n,ymax=None,ymin=30):').replace('t.bbox[3]<=ymax+.5','t.bbox[3]<=ymax+.5 and t.bbox[1]>=ymin-.5').replace('if cy<30','if cy<ymin').replace('yMin=30','yMin=ymin');exec(helpers)
refs={n:dict(group=3,blocks=[],examples=[],originalPages=[],meetingPages=[],teacherPages=[]) for n in [21,22]}
cut=min(x.y0 for x in D[7].search_for('22.'))-1
refs[21]['blocks']=[b for _,b,_ in page_blocks(8,ymax=cut)]
refs[22]['blocks']=[b for _,b,_ in page_blocks(8,ymin=cut)]
for n in [9,10,11]:refs[22]['blocks'].extend(b for _,b,_ in page_blocks(n))
r=refs[21];main=next(b for b in r['blocks'] if b['kind']=='table');main['examples']=[]
scores=[2,2,2,1,1,0,0,0,0,0]
for ci,cell in enumerate(main['rows'][1]):
 for m in re.finditer(r'(?ms)^([a-z])\.\s.*?(?=^[a-z]\.\s|\Z)',cell['text']):
  letter=m[1];score=scores[ord(letter)-97]
  e=dict(id=f'final3-q21-{letter}',index=letter,sourceIndex=letter,part='answer',score=score,band=main['rows'][0][ci]['text']+f'；本例{score}分',text=m[0].strip(),comment='原稿未另列評語；逐點給分與括註見例文。',sourceFile='final3.pdf',sourcePage=8,kind='long')
  main['examples'].append(e);r['examples'].append(e)
assert len(r['examples'])==10
r=refs[22];tables=[b for b in r['blocks'] if b['kind']=='table'];assert len(tables)==4
context,rubric,first,second=tables
scores=[4,4,3,3,2,2,1,1,1,0,0,0];band=None
for t in [first,second]:
 t['examples']=[]
 for row in t['rows']:
  if row[0]['text']=='品第':continue
  if len(row)==3:
   label,answer,comment=[c['text'] for c in row]
   if label.strip():band=label
  else:
   assert len(row)==2;answer,comment=[c['text'] for c in row]
  letter=re.match(r'^([a-l])\.',answer)[1];score=scores[ord(letter)-97];assert re.search(str(score)+r'\s*分',band)
  e=dict(id=f'final3-q22-{letter}',index=letter,sourceIndex=letter,part='answer',score=score,band=band,text=answer,comment=comment,sourceFile='final3.pdf',sourcePage=t['sourcePage'],kind='long')
  t['examples'].append(e);r['examples'].append(e)
assert [e['sourceIndex'] for e in r['examples']]==list('abcdefghijkl')
for r in refs.values():
 general=copy.deepcopy([b for b in d['questions']['dse2020-q11']['blocks'] if b['sourceFile']=='final3.pdf' and b['sourcePage']==2]);r['blocks']=general+r['blocks']
refs[21]['notes']=['第21題2分：努力做好自己能勝任的工作1分，等待別人任用自己1分；保留a–j共10份原例及所有逐點給分、括註，同分不同例不刪減。','只引錄原文「若姑修其可任者，以待人之任己」而未有解釋不給分；原j例列0分，並保留「抄錄原文」括註。原d只做好本分、e只等待任用各1分；f改成建議君主珍惜賢士原列0分，不把作答對象混同。','第三組一般原則隨本題重列；本頁以下第22題不重複收入。定稿及客觀答案為已核對範圍，獨立核卷樣本與補充資料仍待收錄，Word排版延後。']
refs[22]['notes']=['第22題4分：完整保留表面原因、真正原因、友人的筆與賢士君子的本質／正確用途／遭遇／結果比較表、入品方法、五級入品表及a–l共12份例答與全部原評語。','表面原因是只見筆的不幸，未留意賢士君子被糟蹋；筆易得、賢士難求，筆尚盡本分、賢士未得其用更可惜。真正原因是作者無力改變賢士不為世所用而遭拋棄的情況，兩層原說明及文本依據全部保留。','原d有「作者與君主無異」的局部錯誤仍列3分，e錯說筆和人才均易得仍列2分；原i賢士遭遇理解尚算正確、但與作者用筆繫連不當仍列1分。保留整體入品結果及原評語，不因一個誤述擅自改成0分。','原g提到自己見識不如友人，但仍談到賢士遭遇，列1分；不能與單說自己比友人愚味而完全未及賢士的0分情況混同。h沿用前頁下品1分，原j、k、l均列0分；l的「愧」原因與賢士君子無關。','原稿「愚味」「職份」等用字照錄，沒有擅改考生原例。第三組一般原則隨本題重列，無原頁圖片；獨立核卷樣本與補充資料另待收錄，Word排版延後。']
for n,r in refs.items():d['questions'][f'dse2020-q{n}']=r
r=dict(group=None,blocks=[dict(kind='paragraph',text='第23題：C（2分）。依原客觀題答案核對。',bold=False,sourceFile='objective.pdf',sourcePage=1)],examples=[],originalPages=[],meetingPages=[],teacherPages=[],objectiveAnswer='C');d['questions']['dse2020-q23']=r
d.update(scope='乙部第8至23題定稿及客觀答案，共63分；獨立核卷樣本與補充資料待收錄',completedQuestions=list(range(8,24)),pendingQuestions=[])
v=d['verification'];v['numberedLongExamples']=162;next(p for p in v['visuallyReviewedPages'] if p['file']=='final3.pdf')['pages']=list(range(2,12))
v['pendingSupplementSources']=['第二組獨立樣本試卷及核分小組表','早期評卷稿及其他會議補充／教師報告，待盤點差異']
out=ROOT/'docs/marking/transcripts/2020-batch8.json';out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
(ROOT/'dist/dse2020-marking-reference.js').write_text('(function(root){const data='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root.ReadingCoachMarking2020=data;})(typeof window!=='undefined'?window:globalThis);\n")
lines=['2020完整教師評分參考：'+d['scope'],*d['generalPrinciples']]
for id,r in d['questions'].items():
 lines+=['\n'+id,*r.get('notes',[])]
 for b in r['blocks']:
  if b['kind']=='paragraph':lines.append(b['text'])
  elif b.get('examples'):
   for e in b['examples']:lines.extend([e['band'],e['text'],e['comment']])
  else:lines.append('\n'.join('\t'.join(c['text'] for c in row) for row in b['rows']))
(ROOT/'dist/marking/2020/reference-text.txt').write_text('\n'.join(line.rstrip() for line in '\n'.join(lines).splitlines())+'\n')
a={k:d[k] for k in ['year','verifiedAt','scope','status','sourceFormat','wordAvailable','completedQuestions','pendingQuestions','sources','verification']}
for c in coverage:c['batch']=8
old=[c for c in a0['coverage'] if c.get('batch')!=8]
a.update(transcript=dict(path=str(out.relative_to(ROOT)),sha256=sha(out)),coverage=old+coverage,images=0,imageManifest=[],questions=[dict(question=int(id.split('-q')[1]),blocks=len(r['blocks']),examples=len(r['examples']),scores=[e['score'] for e in r['examples']]) for id,r in d['questions'].items()])
(ROOT/'docs/marking/dse2020-complete-reference-audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print(json.dumps(a['questions'],ensure_ascii=False))
