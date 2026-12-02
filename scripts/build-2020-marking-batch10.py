"""Append partial visual transcription of 2020 independent Q10 samples, preserving uncertainty.
Usage: script SOURCE_DIR. No native-text completeness claim for handwritten scans.
"""
from pathlib import Path
import copy,hashlib,json,sys
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads((ROOT/'docs/marking/transcripts/2020-batch9.json').read_text());a0=json.loads((ROOT/'docs/marking/dse2020-complete-reference-audit.json').read_text())
assert a0['completedQuestions']==list(range(8,24))
assert a0.get('verification',{}).get('independentSampleExamples',0) in [12,18],'Later supplementary batch exists; merge rather than overwrite'
sp=ROOT/'docs/marking/transcripts/2020-supplement2-source.json';source=json.loads(sp.read_text())
for s in source['sources']:assert sha(SRC/s['file'])==s['sha256']
r=d['questions']['dse2020-q10'];assert len(r['examples'])==10
r['notes'][-1]='本批另加入第二組第10題核卷樣本A–F六份的可辨文字及核分表分數。17處手寫尚待辨明，屬部分轉錄，不能當作完整逐字稿；其他題目核卷樣本及會議補充仍待後批。'
r['notes'] += ['核卷樣本A–F分數為3、2、2、2、2、1，依核分小組表第10題列照錄，不是自行評分。原卷未另列文字評語，不創作評語冒充原稿。','A樣本密集覆寫、旁插及刪改最多，以原可辨行序保留，旁插另以[旁插：…]明示，不擅自整合為流暢新答案；未辨部分以？？10-樣本字母序號逐處標記。','本題新增17處手寫待辨：A七處、B三處、C四處、D一處、E一處、F一處，包含難辨的刪字及旁插；這是轉錄範圍的實際限制，不代表原答案只有已辨文字。','樣本PDF第3頁為A–D，第4頁上半為E–F；第4頁下方第13題未納入此批。定稿a–j十份原例及原分數完全保留，與核卷樣本A–F不是同一套答案。']
r['blocks'].append(dict(kind='paragraph',text='第二組第10題獨立核卷樣本A–F（部分轉錄，17處手寫待辨；分數已依核分表核對）：',bold=True,sourceFile='sample2.pdf',sourcePage=3))
for page in [3,4]:
 es=copy.deepcopy([e for e in source['examples'] if e['sourcePage']==page]);r['examples']+=es
 r['blocks'].append(dict(kind='table',rows=[],examples=es,sourceFile='sample2.pdf',sourcePage=page))
d['supplementaryTables'][0]['notes'][-1]='A–F為獨立核卷樣本，與定稿a–j等編號並非同一套答案。第8題已收12份樣本，第10題已收6份可辨文字（17處待辨，屬部分轉錄）；其餘題目目前僅列核分表分數，未當作例答已收錄。'
d['scope']='乙部第8至23題定稿及客觀答案共63分；第8題12份核卷樣本、第10題6份部分轉錄及核分表已收，難辨文字與其餘補充待完成'
v=d['verification'];v.update(numberedLongExamples=180,independentSampleExamples=18)
v['handwrittenUncertaintyDetails']+=source['uncertainties'];v['handwrittenUncertainties']=len(v['handwrittenUncertaintyDetails'])
v['pendingSupplementSources']=['第10題核卷樣本17處手寫待辨（6份可辨文字及原分數已收）','第二組第13、16、17題樣本文字（第8題12份及核分表全文已收錄）','早期評卷稿及其他會議補充／教師報告，待盤點差異']
v['partiallyTranscribedSamples']=[dict(question=10,samples=list('ABCDEF'),unresolvedSpans=17)]
p=next(p for p in v['visuallyReviewedPages'] if p['file']=='sample2.pdf');p['pages']=[1,2,3,4];p['scope']='第1–3頁及第4頁第10題E–F；第13題未轉錄'
out=ROOT/'docs/marking/transcripts/2020-batch10.json';out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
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
a.update(transcript=dict(path=str(out.relative_to(ROOT)),sha256=sha(out)),coverage=old+coverage,scanCoverage=[c for c in a0['scanCoverage'] if c.get('batch')!=10 and not(c['file']=='sample2.pdf' and c['pages']==[3,4])]+[dict(c,batch=10) for c in source['scanCoverage']],supplementaryTables=d['supplementaryTables'],manualTranscript=dict(path=str(sp.relative_to(ROOT)),sha256=sha(sp)),manualTranscripts=[m for m in a0.get('manualTranscripts',[a0['manualTranscript']]) if m['path']!=str(sp.relative_to(ROOT))]+[dict(path=str(sp.relative_to(ROOT)),sha256=sha(sp))],images=0,imageManifest=[],questions=[dict(question=int(id.split('-q')[1]),blocks=len(r['blocks']),examples=len(r['examples']),scores=[e['score'] for e in r['examples']]) for id,r in d['questions'].items()])
(ROOT/'docs/marking/dse2020-complete-reference-audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print(json.dumps(a['questions'],ensure_ascii=False))
