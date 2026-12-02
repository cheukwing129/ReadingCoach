"""Merge Q17 final reference, including both objective keys and 24 graded examples. Usage: script SOURCE_DIR."""
from pathlib import Path
import collections,hashlib,json,re,sys
import fitz
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1]);D=fitz.open(SRC/'final2.pdf');coverage=[]
d=json.loads((ROOT/'docs/marking/transcripts/2020-batch5.json').read_text());a0=json.loads((ROOT/'docs/marking/dse2020-complete-reference-audit.json').read_text())
assert a0['completedQuestions'] in [list(range(8,17)),list(range(8,18))],'Later batch exists; merge rather than overwrite'
CJK=lambda s:collections.Counter(re.findall(r'[\u3400-\u9fff\U00020000-\U0003134f]',s));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for name in ['final2.pdf','objective.pdf']:assert sha(SRC/name)==next(s['sha256'] for s in d['sources'] if s['file']==name)
s=(ROOT/'scripts/build-2020-marking-reference.py').read_text();helpers='def table_block'+s.split('def table_block',1)[1].split('refs=',1)[0];exec(helpers)
r=dict(group=2,blocks=[],examples=[],originalPages=[],meetingPages=[],teacherPages=[],objectiveAnswers=['落葉歸根處','心之所安處'])
r['blocks'].append(dict(kind='paragraph',text='第17(i)題：①落葉歸根處（1分）；②心之所安處（1分）。依原客觀題答案核對，共2分；(ii)另按下列入品原則評分，共4分。',bold=False,sourceFile='objective.pdf',sourcePage=1))
for n in range(11,17):r['blocks'].extend(b for _,b,_ in page_blocks(n))
tables=[b for b in r['blocks'] if b['kind']=='table'];assert len(tables)==6
rubric,*examples_tables=tables
assert [len(t['rows']) for t in examples_tables]==[3,5,7,9,2]
# n has BOTH answer and comment continued at the start of page 15.
prev=examples_tables[2];following=examples_tables[3];continuation=following['rows'][0]
assert not re.match(r'^[a-z]\.',continuation[-2]['text'])
prev['sourceContinuationRows']=[continuation];prev['sourceContinuationPage']=15
prev['rows'][-1][-2]['text']+='\n'+continuation[-2]['text']
prev['rows'][-1][-1]['text']+='\n'+continuation[-1]['text']
# Retain the raw continuation for provenance, but render only the complete n card.
following['sourceOpeningContinuationRows']=[continuation];following['rows']=following['rows'][1:]
scores=[4]*7+[3]*3+[2]*4+[1]*5+[0]*5;band=None
boxed={k:['有矛盾'] for k in ['a','d','h','i','k','l','o','p','r']}
boxed.update({k:['沒有矛盾'] for k in ['e','f','j','s']});boxed.update({k:['無矛盾'] for k in ['c','m','n','q']});boxed['g']=['有矛盾','無矛盾']
underlined={'c':['就故鄉是原生地這定義雖無矛盾','對故鄉的概念並不盡同'],'f':['故鄉為心之所安處'],'r':['他對故鄉沒有感情']}
for t in examples_tables:
 t['examples']=[]
 for row in t['rows']:
  if row[0]['text']=='品第':continue
  assert len(row) in [2,3],row
  if len(row)==3:
   label,answer,comment=[c['text'] for c in row]
   if label.strip():band=label
  else:answer,comment=[c['text'] for c in row]
  letter=re.match(r'^([a-x])\.',answer)[1];score=scores[ord(letter)-97]
  assert re.search(str(score)+r'\s*分',band),(letter,band)
  e=dict(id=f'final2-q17-{letter}',index=letter,sourceIndex=letter,part='ii',score=score,band='(ii) '+band,text=answer,comment=comment,sourceFile='final2.pdf',sourcePage=t['sourcePage'],kind='long')
  if letter=='n':e['sourcePages']=[14,15]
  if letter in boxed:e['sourceBoxes']=boxed[letter]
  if letter in underlined:e['sourceUnderlines']=underlined[letter]
  t['examples'].append(e);r['examples'].append(e)
assert [e['sourceIndex'] for e in r['examples']]==list('abcdefghijklmnopqrstuvwx')
r['notes']=['第17題共6分：(i)①落葉歸根處、②心之所安處各1分；(ii)比較論述4分。保留a–x共24份定稿原例、全部原評語、三個比較方向、入品表及五項評卷步驟。','(ii)不受(i)答錯或未答影響，冗餘答案不扣分，質（論述是否完備）量（論點的多寡）互補；有矛盾或沒有矛盾均可，須依分析角度及兩篇理解判斷。','比較方向包括故鄉所指之處、是否還鄉、對故鄉的感情；原c例就原生地是故鄉的定義說無矛盾，仍說兩者概念不盡同，原列4分。原g例兼論還鄉有矛盾及感情無矛盾，評語雖指較單薄，仍按質量互補列上品4分。','原r例有「對故鄉沒有感情」的錯誤，但原評語仍肯定故鄉可被取代的觀點，列1分；不能與完全錯誤理解某篇或單篇論述的0分情況機械混同。原s例原列1分，照原分類保留。','原n例的答案及評語由PDF第14頁延續至第15頁，兩欄均完整接合；c–g沿用上一頁4分，w、x沿用上一頁0分。原框線及畫線的文字另記metadata，所有文字均保留。','原j、n評語中的「聞述」經放大視讀確認為原稿用字，照錄而不擅改作「闡述」；一般文字／表格原生擷取後另以CJK多重集合核對。','本批核對第二組定稿及客觀答案，另套獨立樣本試卷與核分補充仍待收錄。只保留文字及表格，Word排版延後。']
d['questions']['dse2020-q17']=r
d.update(scope='乙部第8至17題，共45分；第18至23題待後續批次',completedQuestions=list(range(8,18)),pendingQuestions=list(range(18,24)))
d['generalPrinciples'][0]='第二組定稿一般原則（本批第8、第10、第13、第16及第17題適用；第16及第17題各有冗餘答案細則）：'
v=d['verification'];v['numberedLongExamples']=106
next(p for p in v['visuallyReviewedPages'] if p['file']=='final2.pdf')['pages']=list(range(2,17))
out=ROOT/'docs/marking/transcripts/2020-batch6.json';out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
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
for c in coverage:c['batch']=6
old=[c for c in a0['coverage'] if c.get('batch')!=6]
a.update(transcript=dict(path=str(out.relative_to(ROOT)),sha256=sha(out)),coverage=old+coverage,images=0,imageManifest=[],questions=[dict(question=int(id.split('-q')[1]),blocks=len(r['blocks']),examples=len(r['examples']),scores=[e['score'] for e in r['examples']]) for id,r in d['questions'].items()])
(ROOT/'docs/marking/dse2020-complete-reference-audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print(json.dumps(a['questions'],ensure_ascii=False))
