"""Append Q13 G–J grids without changing prior samples or guessing scores."""
from pathlib import Path
import copy,hashlib,json,sys
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads((ROOT/'docs/marking/transcripts/2020-batch15.json').read_text());a0=json.loads((ROOT/'docs/marking/dse2020-complete-reference-audit.json').read_text())
assert a0['verification']['independentSampleExamples'] in [48,52], 'Later batch exists; merge rather than overwrite'
sp=ROOT/'docs/marking/transcripts/2020-supplement8-source.json';source=json.loads(sp.read_text())
for s in source['sources']:assert sha(SRC/s['file'])==s['sha256']
assert sha(SRC/'early2.pdf')==source['scoreSourceSearch']['sha256']
r=d['questions']['dse2020-q13'];assert len(r['examples'])==16
r['notes']+=['另收第13題G–J核卷用樣本四份，保留兩行各10格及原字；分數未核實，不套用A–F或定稿小寫同字母分數。H一格待辨，其餘三份只表示視讀轉錄完成。']
r['blocks'].append(dict(kind='paragraph',text='第二組第13題額外G–J核卷用樣本（PDF第11頁上半；分數未核實；H一格待辨）：',bold=True,sourceFile='sample2.pdf',sourcePage=11))
es=copy.deepcopy(source['examples']);r['examples']+=es;r['blocks'].append(dict(kind='table',rows=[],examples=es,sourceFile='sample2.pdf',sourcePage=11))
d['supplementaryTables'][0]['notes'][-1]='A–F共36份核卷樣本與定稿來源分開；另收第8／10／13題G–J共16份，分數未核實，不屬本表。第16／17題G–J仍待收錄。'
d['scope']='乙部定稿及客觀答案63分；另收A–F共36份及G–J第8／10／13題16份核卷樣本（含待辨），G–J分數未核實；其餘補充待收'
v=d['verification'];v.update(numberedLongExamples=214,independentSampleExamples=52,additionalGJSamples=16)
v['unverifiedScoreSamples'] += [e['id'] for e in es]
v['scoreSourceSearches'].append(source['scoreSourceSearch'])
v['handwrittenUncertaintyDetails']+=source['uncertainties'];v['handwrittenUncertainties']=len(v['handwrittenUncertaintyDetails']);assert v['handwrittenUncertainties']==57
v['pendingSupplementSources']=['既有56處及本批H一格共57處手寫待辨，保留原標示；第10題17處A–F待辨仍維持','G–J已收第8／10／13題16份分數未核實；第16題G（第11頁下半）、H–J（第12頁）及第17題G–J（第13頁）待轉錄與核分','早期評卷稿其餘頁及教師報告差異待盤點']
v['partiallyTranscribedSamples'].append(dict(question=13,collection='additional-review-GJ',samples=['H'],unresolvedSpans=1));v['sourceInventory']=source['sourceInventory']
p=next(p for p in v['visuallyReviewedPages'] if p['file']=='sample2.pdf');p['pages']=list(range(1,12));p['scope']='第1–10頁及第11頁上半Q13已轉錄（含待辨）；第11頁下半Q16及第12–13頁待轉錄，第14頁空白'
out=ROOT/'docs/marking/transcripts/2020-batch16.json';out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
(ROOT/'dist/dse2020-marking-reference.js').write_text('(function(root){const data='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root.ReadingCoachMarking2020=data;})(typeof window!=='undefined'?window:globalThis);\n")
lines=['2020完整教師評分參考：'+d['scope'],*d['generalPrinciples']]
for table in d.get('supplementaryTables',[]):
 lines += ['\n'+table['title'],*table['notes'],'\n'.join('\t'.join(c['text'] for c in row) for row in table['rows'])]
for id,r in d['questions'].items():
 lines+=['\n'+id,*r.get('notes',[])]
 for b in r['blocks']:
  if b['kind']=='paragraph':lines.append(b['text'])
  elif b.get('examples'):
   for e in b['examples']:lines.extend([e['band'],e['text'],e['comment']])
  else:lines.append('\n'.join('\t'.join(c['text'] for c in row) for row in b['rows']))
(ROOT/'dist/marking/2020/reference-text.txt').write_text('\n'.join(line.rstrip() for line in '\n'.join(lines).splitlines())+'\n')
a={k:d[k] for k in ['year','verifiedAt','scope','status','sourceFormat','wordAvailable','completedQuestions','pendingQuestions','sources','verification']}
old=a0['coverage'];coverage=[]
a.update(transcript=dict(path=str(out.relative_to(ROOT)),sha256=sha(out)),coverage=old+coverage,scanCoverage=[c for c in a0['scanCoverage'] if c.get('batch')!=16]+[dict(c,batch=16) for c in source['scanCoverage']],supplementaryTables=d['supplementaryTables'],sourceInventory=source['sourceInventory'],manualTranscript=dict(path=str(sp.relative_to(ROOT)),sha256=sha(sp)),manualTranscripts=[m for m in a0.get('manualTranscripts',[a0['manualTranscript']]) if m['path']!=str(sp.relative_to(ROOT))]+[dict(path=str(sp.relative_to(ROOT)),sha256=sha(sp))],images=0,imageManifest=[],questions=[dict(question=int(id.split('-q')[1]),blocks=len(r['blocks']),examples=len(r['examples']),scores=[e['score'] for e in r['examples']]) for id,r in d['questions'].items()])
(ROOT/'docs/marking/dse2020-complete-reference-audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print(json.dumps(a['questions'],ensure_ascii=False))
