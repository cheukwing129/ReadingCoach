"""Append only 2020 Q8 G–J handwritten samples; retain null scores and explicit gaps."""
from pathlib import Path
import copy,hashlib,json,sys
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads((ROOT/'docs/marking/transcripts/2020-batch13.json').read_text());a0=json.loads((ROOT/'docs/marking/dse2020-complete-reference-audit.json').read_text())
assert a0['completedQuestions']==list(range(8,24))
assert a0['verification']['independentSampleExamples'] in [36,44], 'Later supplementary batch exists; merge rather than overwrite'
sp=ROOT/'docs/marking/transcripts/2020-supplement6-source.json';source=json.loads(sp.read_text())
for s in source['sources']:assert sha(SRC/s['file'])==s['sha256']
assert sha(SRC/'early2.pdf')==source['scoreSourceSearch']['sha256']
r=d['questions']['dse2020-q8'];assert len(r['examples'])==30
r['notes']+=['另收第8(iv)/(v)題G–J核卷用樣本各四份，共8份，與A–F及定稿小寫字母例分開。現有核分表只列A–F，早期稿第8題亦未提供G–J對應分數；本批不自行重評，所有分數均標為未核實，不當作0分。','新增6處手寫待辨，保留旁插與原(v)標籤；不能當作完整逐字稿。原有定稿18例及A–F十二例維持。']
r['blocks'].append(dict(kind='paragraph',text='第二組第8題額外G–J核卷用樣本（PDF第9頁；分數未核實；6處手寫待辨）：',bold=True,sourceFile='sample2.pdf',sourcePage=9))
for part in ['iv','v']:
 es=copy.deepcopy([e for e in source['examples'] if e['part']==part]);r['examples']+=es
 r['blocks'].append(dict(kind='table',rows=[],examples=es,sourceFile='sample2.pdf',sourcePage=9))
d['supplementaryTables'][0]['notes'][-1]='A–F為獨立核卷樣本，與定稿原例不同來源。已收第8、10、13、16、17題共36份A–F樣本（含部分轉錄及待辨）；第17.2列只屬(ii)，不包含(i)。另收第8(iv)/(v) G–J共8份，分數未核實，不屬本表；第10–13頁其餘G–J仍待收錄。'
d['scope']='乙部定稿及客觀答案63分；另收第二組A–F共36份及G–J第8題8份核卷樣本（含待辨），G–J分數未核實；其餘補充待收'
v=d['verification'];v.update(numberedLongExamples=206,independentSampleExamples=44,independentAFSamples=36,additionalGJSamples=8,unverifiedScoreSamples=[e['id'] for e in source['examples']],scoreSourceSearch=source['scoreSourceSearch'])
v['handwrittenUncertaintyDetails']+=source['uncertainties'];v['handwrittenUncertainties']=len(v['handwrittenUncertaintyDetails']);assert v['handwrittenUncertainties']==45
v['pendingSupplementSources']=['第8題原4處、第10題17處、第13題4處、第16題9處、第17題5處及第8題G–J新增6處手寫待辨，均保留原標示','第二組G–J第8題8份分數未核實；第10／13／16／17題G–J（PDF第10–13頁）文字及分數待核對','早期評卷稿其餘頁及其他會議補充／教師報告，待盤點差異']
v['partiallyTranscribedSamples'].append(dict(question=8,collection='additional-review-GJ',samples=['iv-G','iv-I','v-G','v-H','v-J'],unresolvedSpans=6));v['sourceInventory']=source['sourceInventory']
p=next(p for p in v['visuallyReviewedPages'] if p['file']=='sample2.pdf');p['pages']=list(range(1,10));p['scope']='第1–8頁A–F及第9頁第8題G–J已轉錄，含待辨與G–J未核實分數；第10–13頁僅盤點，第14頁空白'
out=ROOT/'docs/marking/transcripts/2020-batch14.json';out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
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
a.update(transcript=dict(path=str(out.relative_to(ROOT)),sha256=sha(out)),coverage=old+coverage,scanCoverage=[c for c in a0['scanCoverage'] if c.get('batch')!=14]+[dict(c,batch=14) for c in source['scanCoverage']],supplementaryTables=d['supplementaryTables'],sourceInventory=source['sourceInventory'],manualTranscript=dict(path=str(sp.relative_to(ROOT)),sha256=sha(sp)),manualTranscripts=[m for m in a0.get('manualTranscripts',[a0['manualTranscript']]) if m['path']!=str(sp.relative_to(ROOT))]+[dict(path=str(sp.relative_to(ROOT)),sha256=sha(sp))],images=0,imageManifest=[],questions=[dict(question=int(id.split('-q')[1]),blocks=len(r['blocks']),examples=len(r['examples']),scores=[e['score'] for e in r['examples']]) for id,r in d['questions'].items()])
(ROOT/'docs/marking/dse2020-complete-reference-audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print(json.dumps(a['questions'],ensure_ascii=False))
