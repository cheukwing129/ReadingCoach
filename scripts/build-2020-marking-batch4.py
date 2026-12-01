"""Merge Q13–15 final references. Native PDF text only. Usage: script SOURCE_DIR."""
from pathlib import Path
import collections,hashlib,json,re,sys
import fitz
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1]);D=fitz.open(SRC/'final2.pdf');coverage=[]
d=json.loads((ROOT/'docs/marking/transcripts/2020-batch3.json').read_text());a0=json.loads((ROOT/'docs/marking/dse2020-complete-reference-audit.json').read_text())
assert a0['completedQuestions'] in [list(range(8,13)),list(range(8,16))],'Later batch exists; merge rather than overwrite'
CJK=lambda s:collections.Counter(re.findall(r'[\u3400-\u9fff\U00020000-\U0003134f]',s));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for s in d['sources']:
 if s['file'] in ['final2.pdf','objective.pdf']:assert sha(SRC/s['file'])==s['sha256']
s=(ROOT/'scripts/build-2020-marking-reference.py').read_text();helpers='def table_block'+s.split('def table_block',1)[1].split('refs=',1)[0]
helpers=helpers.replace('def page_blocks(n,ymax=None):','def page_blocks(n,ymax=None,ymin=30):').replace('t.bbox[3]<=ymax+.5','t.bbox[3]<=ymax+.5 and t.bbox[1]>=ymin-.5').replace('if cy<30','if cy<ymin').replace('yMin=30','yMin=ymin');exec(helpers)
r=dict(group=2,blocks=[],examples=[],originalPages=[],meetingPages=[],teacherPages=[])
start=min(x.y0 for x in D[5].search_for('13.'))-1
r['blocks']=[b for _,b,_ in page_blocks(6,ymin=start)]
grid=next(b for b in r['blocks'] if b['kind']=='table' and b['rows'][0][0]['text']=='一生寫照')
grid['sourceGridRows']=grid['rows'];grid['answerGridCells']=20;grid['answerLimitIncludesPunctuation']=True
cell=lambda t:dict(text=t,rowSpan=1,colSpan=1)
grid['rows']=[[cell('一生寫照'),cell('父親的遭遇')],[cell('活着回不去'),cell('因當時未解嚴，無法再回故鄉。')],[cell('死了沒人要'),cell('')]]
main=next(b for b in r['blocks'] if b['kind']=='table' and b['rows'][0][0]['text'].startswith('正確答案'));main['examples']=[]
scores=[2,2,2,1,1,1,0,0,0,0]
for ci,c in enumerate(main['rows'][1]):
 for m in re.finditer(r'(?ms)^([a-z])\.\s.*?(?=^[a-z]\.\s|\Z)',c['text']):
  letter=m[1];score=scores[ord(letter)-97]
  e=dict(id=f'final2-q13-{letter}',index=letter,sourceIndex=letter,part='answer',score=score,band=main['rows'][0][ci]['text']+f'；本例{score}分',text=m[0].strip(),comment='原稿未另列評語；逐點給分與括註見例文。',sourceFile='final2.pdf',sourcePage=6,kind='long')
  main['examples'].append(e);r['examples'].append(e)
assert len(r['examples'])==10
r['notes']=['第13題2分：故鄉／老家親友反對為原因1分，不能歸葬／只能葬於異鄉為結果1分；原a–j共10份例答及全部逐點給分與括註保留。','20字包括標點符號，超出的文字無須評閱，不是整題一律0分；原兩行共20格以邏輯兩欄表呈現，格數另記metadata，沒有改動學生答題表格。','原d例只寫「親友反對」原因0分，e例「故鄉親友反應冷淡」亦0分；原f例「死後骨灰也不能回到老家」列1分，h例欠歸葬之意列0分，照原分類保留，不以關鍵詞機械統一。','原c例「找老家的親戚想送父親的骨灰回去(1)卻被拒絕(1)」列2分，保留原文逐點標示。核分表樣本F手改0分是另一套獨立樣本，不能當作定稿f例而改掉本例1分。','本批只核對第二組定稿及客觀答案；獨立核卷樣本另待補充。第6頁上方第10題續表不重複收入本題。']
d['questions']['dse2020-q13']=r
for n,ans in [(14,['正確','錯誤']),(15,'B')]:
 r=dict(group=None,blocks=[],examples=[],originalPages=[],meetingPages=[],teacherPages=[])
 if n==14:r['objectiveAnswers']=ans;text='第14題：(i)正確（2分）；(ii)錯誤（2分）。依原客觀題答案核對，共4分。'
 else:r['objectiveAnswer']=ans;text='第15題：B（2分）。依原客觀題答案核對。'
 r['blocks']=[dict(kind='paragraph',text=text,bold=False,sourceFile='objective.pdf',sourcePage=1)];d['questions'][f'dse2020-q{n}']=r
v=d['verification'];v['numberedLongExamples']=68
d.update(scope='乙部第8至15題，共35分；第16至23題待後續批次',completedQuestions=list(range(8,16)),pendingQuestions=list(range(16,24)))
d['generalPrinciples'][0]='第二組定稿一般原則（本批第8、第10及第13題適用）：'
out=ROOT/'docs/marking/transcripts/2020-batch4.json';out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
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
for c in coverage:c['batch']=4
old=[c for c in a0['coverage'] if c.get('batch')!=4]
a.update(transcript=dict(path=str(out.relative_to(ROOT)),sha256=sha(out)),coverage=old+coverage,images=0,imageManifest=[],questions=[dict(question=int(id.split('-q')[1]),blocks=len(r['blocks']),examples=len(r['examples']),scores=[e['score'] for e in r['examples']]) for id,r in d['questions'].items()])
(ROOT/'docs/marking/dse2020-complete-reference-audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print(json.dumps(a['questions'],ensure_ascii=False))
