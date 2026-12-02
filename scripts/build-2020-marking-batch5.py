"""Merge Q16 final reference, including all 14 graded examples. Usage: script SOURCE_DIR."""
from pathlib import Path
import collections,hashlib,json,re,sys
import fitz
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1]);D=fitz.open(SRC/'final2.pdf');coverage=[]
d=json.loads((ROOT/'docs/marking/transcripts/2020-batch4.json').read_text());a0=json.loads((ROOT/'docs/marking/dse2020-complete-reference-audit.json').read_text())
assert a0['completedQuestions'] in [list(range(8,16)),list(range(8,17))],'Later batch exists; merge rather than overwrite'
CJK=lambda s:collections.Counter(re.findall(r'[\u3400-\u9fff\U00020000-\U0003134f]',s));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(SRC/'final2.pdf')==next(s['sha256'] for s in d['sources'] if s['file']=='final2.pdf')
s=(ROOT/'scripts/build-2020-marking-reference.py').read_text();helpers='def table_block'+s.split('def table_block',1)[1].split('refs=',1)[0];exec(helpers)
r=dict(group=2,blocks=[],examples=[],originalPages=[],meetingPages=[],teacherPages=[])
for n in [7,8,9,10]:r['blocks'].extend(b for _,b,_ in page_blocks(n))
tables=[b for b in r['blocks'] if b['kind']=='table'];assert len(tables)==4
rubric,first,second,continuation=tables
assert len(first['rows'])==6 and len(second['rows'])==9 and len(continuation['rows'])==1
# Carry the merged grade from page 8 onto f on page 9, and join n before display.
continuation_text=continuation['rows'][0][1]['text'];second['rows'][-1][-2]['text']+='\n'+continuation_text
second['sourceContinuationRows']=continuation['rows'];second['sourceContinuationPage']=10
r['blocks'].remove(continuation)
scores=[4,4,4,4,3,3,2,2,2,1,1,1,0,0];band=None
for t in [first,second]:
 t['examples']=[]
 for row in t['rows']:
  if row[0]['text']=='品第':continue
  assert len(row) in [2,3],row
  # Merged cells are omitted by table_block; rows with no grade contain answer/comment only.
  if len(row)==3:
   label,answer,comment=[c['text'] for c in row]
   if label.strip():band=label
  else:answer,comment=[c['text'] for c in row]
  letter=re.match(r'^([a-n])\.',answer)[1];score=scores[ord(letter)-97]
  assert re.search(str(score)+r'\s*分',band),(letter,band)
  e=dict(id=f'final2-q16-{letter}',index=letter,sourceIndex=letter,part='answer',score=score,band=band,text=answer,comment=comment,sourceFile='final2.pdf',sourcePage=t['sourcePage'],kind='long')
  if letter=='n':e['sourcePages']=[9,10]
  t['examples'].append(e);r['examples'].append(e)
assert [e['sourceIndex'] for e in r['examples']]==list('abcdefghijklmn')
r['notes']=['第16題4分：依第二組定稿按入品原則評閱，完整保留a–n共14份例答及每份原評語。主題理解、母親與主題的關係、闡述質量須合併判斷，不以單個關鍵詞機械計分。','本題特別訂明「冗餘而不矛盾之答案不扣分」；優先保留此題細則，不能把第二組一般混合答案原則機械套用為多寫即扣分。','準確主題包括對父親／父母親的遺憾與愧疚、愛需及時或彌補／珍惜免遺憾；單說愛、思念或珍惜家人屬浮泛。錯誤主題或母親與主題關係不合理列0分，全部六項入品說明照錄。','原g、h例主題準確及關係明確合理，但欠闡述列2分；原j例雖主題準確，關係模糊欠闡述列1分，保留實際原例分類，不自行提高分數。','原n例由PDF第9頁延續至第10頁，已接合完整例答，保留原「主題錯誤：鄉愁」評語及0分；末段再長也不改原評分。','本批核對第二組定稿；另套獨立樣本試卷及核分補充仍待收錄。只保留文字與表格，Word排版延後。']
d['questions']['dse2020-q16']=r
d.update(scope='乙部第8至16題，共39分；第17至23題待後續批次',completedQuestions=list(range(8,17)),pendingQuestions=list(range(17,24)))
d['generalPrinciples'][0]='第二組定稿一般原則（本批第8、第10、第13及第16題適用；第16題另有冗餘而不矛盾不扣分細則）：'
v=d['verification'];v['numberedLongExamples']=82
next(p for p in v['visuallyReviewedPages'] if p['file']=='final2.pdf')['pages']=list(range(2,11))
out=ROOT/'docs/marking/transcripts/2020-batch5.json';out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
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
for c in coverage:c['batch']=5
old=[c for c in a0['coverage'] if c.get('batch')!=5]
a.update(transcript=dict(path=str(out.relative_to(ROOT)),sha256=sha(out)),coverage=old+coverage,images=0,imageManifest=[],questions=[dict(question=int(id.split('-q')[1]),blocks=len(r['blocks']),examples=len(r['examples']),scores=[e['score'] for e in r['examples']]) for id,r in d['questions'].items()])
(ROOT/'docs/marking/dse2020-complete-reference-audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print(json.dumps(a['questions'],ensure_ascii=False))
