"""Merge Q12 final reference; native PDF text only. Usage: script SOURCE_DIR."""
from pathlib import Path
import collections,hashlib,json,re,sys
import fitz
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1]);D=fitz.open(SRC/'final3.pdf');coverage=[]
d=json.loads((ROOT/'docs/marking/transcripts/2020-batch2.json').read_text());a0=json.loads((ROOT/'docs/marking/dse2020-complete-reference-audit.json').read_text())
assert a0['completedQuestions'] in [list(range(8,12)),list(range(8,13))],'Later batch exists; merge rather than overwrite'
CJK=lambda s:collections.Counter(re.findall(r'[\u3400-\u9fff\U00020000-\U0003134f]',s));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert next(s for s in d['sources'] if s['file']=='final3.pdf')['sha256']==sha(SRC/'final3.pdf')
s=(ROOT/'scripts/build-2020-marking-reference.py').read_text();helpers='def table_block'+s.split('def table_block',1)[1].split('refs=',1)[0]
helpers=helpers.replace("'final2.pdf'","'final3.pdf'").replace('def page_blocks(n,ymax=None):','def page_blocks(n,ymax=None,ymin=30):').replace('t.bbox[3]<=ymax+.5','t.bbox[3]<=ymax+.5 and t.bbox[1]>=ymin-.5').replace('if cy<30','if cy<ymin').replace('yMin=30','yMin=ymin');exec(helpers)
r=dict(group=3,blocks=[],examples=[],originalPages=[],meetingPages=[],teacherPages=[])
start=min(x.y0 for x in D[4].search_for('12.'))-1;cut=min(x.y0 for x in D[5].search_for('18.'))-1
r['blocks'] += [b for _,b,_ in page_blocks(5,ymin=start)]
r['blocks'] += [b for _,b,_ in page_blocks(6,ymax=cut)]
tables=[b for b in r['blocks'] if b['kind']=='table'];assert len(tables)==2
main,cont=tables;main['rows']+=cont['rows'];main['sourceContinuationPage']=6;r['blocks'].remove(cont)
main['examples']=[];scores=[[2,1,1,0,0,0],[2,2,1,1,1,0,0]]
for ri,row in enumerate(main['rows'][1:]):
 part='i' if ri==0 else 'ii'
 for ci,cell in enumerate(row[1:],1):
  for m in re.finditer(r'(?ms)^([a-z])\.\s.*?(?=^[a-z]\.\s|\Z)',cell['text']):
   letter=m[1];score=scores[ri][ord(letter)-97]
   e=dict(id=f'final3-q12-{part}-{letter}',index=f'{part}-{letter}',sourceIndex=letter,part=part,score=score,band=f'({part}) '+main['rows'][0][ci]['text']+f'；本例{score}分',text=m[0].strip(),comment='原稿未另列評語；逐點給分與括註見例文。',sourceFile='final3.pdf',sourcePage=5+ri,kind='long')
   main['examples'].append(e);r['examples'].append(e)
assert len(r['examples'])==13
r['notes']=['(i)、(ii)各2分，分別保留6份及7份原例，共13份；同分不同例及原逐點分數／括註全部照錄。','兩分題均區分「不準確」與「錯誤」：感受錯誤或欠缺，全分題不給分；事件或回應不準確，感受仍可給分；事件或回應錯誤，感受不給分。原(i)b震驚列1分、(ii)e慚愧列1分，均照原分類，不把不準確一律當0分。','(i)後悔／懊悔可接受，(ii)後悔／懊悔／慚愧列不準確。原(ii)a同寫「後悔和無奈」仍列2分；混合答案如含錯誤答案給0分，不含錯誤答案則取較高分，不能把欠準確詞一律視為錯誤。','原(i)c「悔疚」等字詞按原例保留，不代改。原(i)e回應錯誤，感受不給分；(ii)f事件正確但感受錯誤仍0分，不能只給事件1分。','原分類表在PDF第5–6頁，已接合兩個分題；第5頁上半屬第11題、第6頁以下屬第18題，均不重複收入本題。第三組一般原則見第11題附錄。獨立樣本及核分補充仍待後批。']
d['questions']['dse2020-q12']=r;d.update(scope='乙部第8至12題，共27分；第13至23題待後續批次',completedQuestions=list(range(8,13)),pendingQuestions=list(range(13,24)))
v=d['verification'];v['numberedLongExamples']=58;next(p for p in v['visuallyReviewedPages'] if p['file']=='final3.pdf')['pages']=[2,3,4,5,6]
out=ROOT/'docs/marking/transcripts/2020-batch3.json';out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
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
for c in coverage:c['batch']=3
old=[c for c in a0['coverage'] if c.get('batch')!=3]
a.update(transcript=dict(path=str(out.relative_to(ROOT)),sha256=sha(out)),coverage=old+coverage,images=0,imageManifest=[],questions=[dict(question=int(id.split('-q')[1]),blocks=len(r['blocks']),examples=len(r['examples']),scores=[e['score'] for e in r['examples']]) for id,r in d['questions'].items()])
(ROOT/'docs/marking/dse2020-complete-reference-audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print(json.dumps(a['questions'],ensure_ascii=False))
