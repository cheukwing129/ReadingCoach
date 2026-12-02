"""Merge Q18–20 final references; native text only. Usage: script SOURCE_DIR."""
from pathlib import Path
import collections,copy,hashlib,json,re,sys
import fitz
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1]);D=fitz.open(SRC/'final3.pdf');coverage=[]
d=json.loads((ROOT/'docs/marking/transcripts/2020-batch6.json').read_text());a0=json.loads((ROOT/'docs/marking/dse2020-complete-reference-audit.json').read_text())
assert a0['completedQuestions'] in [list(range(8,18)),list(range(8,21))],'Later batch exists; merge rather than overwrite'
CJK=lambda s:collections.Counter(re.findall(r'[\u3400-\u9fff\U00020000-\U0003134f]',s));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for name in ['final3.pdf','objective.pdf']:assert sha(SRC/name)==next(s['sha256'] for s in d['sources'] if s['file']==name)
s=(ROOT/'scripts/build-2020-marking-reference.py').read_text();helpers='def table_block'+s.split('def table_block',1)[1].split('refs=',1)[0]
helpers=helpers.replace("'final2.pdf'","'final3.pdf'").replace('def page_blocks(n,ymax=None):','def page_blocks(n,ymax=None,ymin=30):').replace('t.bbox[3]<=ymax+.5','t.bbox[3]<=ymax+.5 and t.bbox[1]>=ymin-.5').replace('if cy<30','if cy<ymin').replace('yMin=30','yMin=ymin');exec(helpers)
refs={n:dict(group=3,blocks=[],examples=[],originalPages=[],meetingPages=[],teacherPages=[]) for n in [18,19]}
start=min(x.y0 for x in D[5].search_for('18.'))-1
refs[18]['blocks']=[b for _,b,_ in page_blocks(6,ymin=start)]
refs[19]['blocks']=[b for _,b,_ in page_blocks(7)]
# Native PDF splits the final line mid-word into a separate text block; join the same source sentence.
blocks=refs[19]['blocks'];joined=0
for i in range(len(blocks)-1,0,-1):
 if blocks[i-1].get('text','').endswith('未有解') and blocks[i].get('text','').startswith('釋，不給分'):
  blocks[i-1]['text']+=blocks[i]['text'];blocks[i-1]['sourceParagraphJoin']=True;blocks.pop(i);joined+=1
assert joined==1
scores={18:[[2,1,1,0,0,0,0,0],[2,2,2,1,1,1,0,0,0,0,0]],19:[[2,1,1,0,0,0,0],[2,2,2,1,1,1,0,0]]}
for n,r in refs.items():
 main=next(b for b in r['blocks'] if b['kind']=='table' and b['rows'][0][0]['text']=='分題');main['examples']=[]
 for ri,row in enumerate(main['rows'][1:]):
  part='i' if ri==0 else 'ii'
  for ci,cell in enumerate(row[1:],1):
   for m in re.finditer(r'(?ms)^([a-z])\.\s.*?(?=^[a-z]\.\s|\Z)',cell['text']):
    letter=m[1];score=scores[n][ri][ord(letter)-97]
    e=dict(id=f'final3-q{n}-{part}-{letter}',index=f'{part}-{letter}',sourceIndex=letter,part=part,score=score,band=f'({part}) '+main['rows'][0][ci]['text']+f'；本例{score}分',text=m[0].strip(),comment='原稿未另列評語；逐點給分與括註見例文。',sourceFile='final3.pdf',sourcePage=6 if n==18 else 7,kind='long')
    if n==18 and part=='ii' and letter=='d':e['sourceCircledCharacters']=['他','牠']
    main['examples'].append(e);r['examples'].append(e)
 assert len(r['examples'])==(19 if n==18 else 15)
 # Reuse the already audited third-group principles, without extracting/counting the same page twice.
 general=copy.deepcopy([b for b in d['questions']['dse2020-q11']['blocks'] if b['sourceFile']=='final3.pdf' and b['sourcePage']==2])
 r['blocks']=general+r['blocks']
 for b in r['blocks']:
  if b['kind']=='paragraph' and '\uf09a' in b['text']:
   b['sourceSymbolNormalizations']=[dict(fromCodepoint='U+F09A',to='○',reason='Original scoring circle, visually verified')];b['text']=b['text'].replace('\uf09a','○')
refs[18]['notes']=['第18題4分：(i)「遺」贈送、(ii)「之」它／筆，各2分；完整保留(i)a–h共8份及(ii)a–k共11份原例，共19份，含所有同分不同例及原括註。','本題是第三組一般原則中錯別字不扣分的例外：每個錯別字扣1分，每道分題最多只扣一個錯別字，原評卷圈號以○呈現。概念欠準確／表達欠清晰給1分，錯誤答案0分。','混合答案含錯誤答案給0分，無錯誤答案取較高分；原(i)d「留下，贈送」含錯誤答案列0分，不能只取贈送而給2分。','原(ii)d「他／牠」原稿圈出錯字，列1分，另存sourceCircledCharacters，不能由原1分再扣成0分；e「客人所送的筆／客贈送的毛筆／善筆」因未明確指向一枝筆或作者的筆列1分。','原(ii)f「客人留下的筆」列1分；括註說「留下」錯誤已在(i)處理，本分題不再扣分，照錄分類及評語，不擅改作2分或再扣成0分。','第三組一般原則隨本題重列；上半頁第12題續表不重複收入。定稿及原客觀答案為本批核對範圍，獨立核卷樣本另待補充，Word排版延後。']
refs[19]['notes']=['第19題4分：(i)作者的筆之結果及(ii)友人的筆之遭遇各2分，完整保留(i)a–g共7份、(ii)a–h共8份原例，共15份及所有逐點給分／括註。','兩分題均須以自己的文句解釋，只抄原文而未有解釋不給分；原表的固定資料、兩個空答位置及兩份未編號參考答案均保留，不改學生作答資料。','(i)歷久如新／雖久猶新原列2分；只答如新的一樣列1分，用了很久但答新穎／完整列1分；只有用了很長時間或只有很新穎／完整均列0分，不能混同。','(ii)原f先表達不珍惜及用作瑣事，但把筆與貧賤、兇惡的人相比，原括註「2-1=1」列1分，保留原扣分而不改作2分；只答被抛棄或經常使用列0分。','第三組一般原則隨本題重列，與第二組第16–17題特別冗餘規則分開。獨立核卷樣本另待補充，Word排版延後。']
for n,r in refs.items():d['questions'][f'dse2020-q{n}']=r
r=dict(group=None,blocks=[dict(kind='paragraph',text='第20題：A（2分）。依原客觀題答案核對。',bold=False,sourceFile='objective.pdf',sourcePage=1)],examples=[],originalPages=[],meetingPages=[],teacherPages=[],objectiveAnswer='A');d['questions']['dse2020-q20']=r
d.update(scope='乙部第8至20題，共55分；第21至23題待後續批次',completedQuestions=list(range(8,21)),pendingQuestions=list(range(21,24)))
v=d['verification'];v['numberedLongExamples']=140;next(p for p in v['visuallyReviewedPages'] if p['file']=='final3.pdf')['pages']=list(range(2,8))
out=ROOT/'docs/marking/transcripts/2020-batch7.json';out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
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
for c in coverage:c['batch']=7
old=[c for c in a0['coverage'] if c.get('batch')!=7]
a.update(transcript=dict(path=str(out.relative_to(ROOT)),sha256=sha(out)),coverage=old+coverage,images=0,imageManifest=[],questions=[dict(question=int(id.split('-q')[1]),blocks=len(r['blocks']),examples=len(r['examples']),scores=[e['score'] for e in r['examples']]) for id,r in d['questions'].items()])
(ROOT/'docs/marking/dse2020-complete-reference-audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print(json.dumps(a['questions'],ensure_ascii=False))
