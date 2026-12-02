"""Append reviewed 2020 independent Q8 samples and complete score table, text only.
Usage: script SOURCE_DIR. The manual source transcription is versioned separately.
"""
from pathlib import Path
import copy,hashlib,json,sys
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads((ROOT/'docs/marking/transcripts/2020-batch8.json').read_text());a0=json.loads((ROOT/'docs/marking/dse2020-complete-reference-audit.json').read_text())
assert a0['completedQuestions']==list(range(8,24))
assert a0.get('verification',{}).get('independentSampleExamples',0) in [0,12],'Later supplementary batch exists; merge rather than overwrite'
sp=ROOT/'docs/marking/transcripts/2020-supplement1-source.json';source=json.loads(sp.read_text())
for s in source['sources']:assert sha(SRC/s['file'])==s['sha256']
r=d['questions']['dse2020-q8'];assert len(r['examples'])==18
r['notes'][-1]='本批已另收錄第二組獨立核卷樣本第8(iv)、(v)各A–F共12份及核分表全文。A–F與定稿a–i是不同來源，不互相替代；第10、13、16、17題樣本文字另待後批。'
r['notes'] += ['以下核卷樣本按掃描原卷逐字轉錄，分數依核分小組表照錄；沒有文字評語則明示，沒有自行編寫評語冒充原評語。','樣本(v)B兩處、D一處及F一處手寫內容未能確定，已以？？①至？？④逐處標示，沒有依文意補寫；分數仍按核分表保留。','樣本(iv)F及(v)F刪去文字以[刪去：…]明示，保留原刪改，刪去文字不作有效答案；其餘考生用字照錄，不擅改語病或錯別字。']
r['blocks'].append(dict(kind='paragraph',text='第二組獨立核卷樣本（與上方定稿原例分開）：第8(iv)、(v)各A–F；以下分數來自核分小組表。',bold=True,sourceFile='sample2.pdf',sourcePage=1))
for part in ['iv','v']:
 es=copy.deepcopy([e for e in source['examples'] if e['part']==part]);r['examples']+=es
 r['blocks'].append(dict(kind='table',rows=[],examples=es,sourceFile='sample2.pdf',sourcePage=1 if part=='iv' else 2))
d['supplementaryTables']=[source['scoreTable']];d['sources']+=source['sources']
d['scope']='乙部第8至23題定稿及客觀答案共63分，另收第8題12份核卷樣本及核分表；其餘樣本／會議補充待收錄'
v=d['verification'];v['method']='Native PDF extraction for final references; manual visual transcription for scanned independent samples and score table'
v.update(numberedLongExamples=174,finalReferenceExamples=162,independentSampleExamples=12,handwrittenUncertainties=4,handwrittenUncertaintyDetails=source['uncertainties'])
v['pendingSupplementSources']=['第二組第10、13、16、17題樣本文字（第8題12份及核分表全文已收錄）','早期評卷稿及其他會議補充／教師報告，待盤點差異']
for p in source['scanCoverage']:v['visuallyReviewedPages'].append(dict(file=p['file'],pages=p['pages']))
out=ROOT/'docs/marking/transcripts/2020-batch9.json';out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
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
a.update(transcript=dict(path=str(out.relative_to(ROOT)),sha256=sha(out)),coverage=old+coverage,scanCoverage=source['scanCoverage'],supplementaryTables=d['supplementaryTables'],manualTranscript=dict(path=str(sp.relative_to(ROOT)),sha256=sha(sp)),images=0,imageManifest=[],questions=[dict(question=int(id.split('-q')[1]),blocks=len(r['blocks']),examples=len(r['examples']),scores=[e['score'] for e in r['examples']]) for id,r in d['questions'].items()])
(ROOT/'docs/marking/dse2020-complete-reference-audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print(json.dumps(a['questions'],ensure_ascii=False))
