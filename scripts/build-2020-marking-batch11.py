"""Append visually transcribed 2020 independent Q13 grid samples, preserving uncertainty and revisions.
Usage: script SOURCE_DIR. Manual source transcription is versioned separately.
"""
from pathlib import Path
import copy,hashlib,json,sys
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads((ROOT/'docs/marking/transcripts/2020-batch10.json').read_text());a0=json.loads((ROOT/'docs/marking/dse2020-complete-reference-audit.json').read_text())
assert a0['completedQuestions']==list(range(8,24))
assert a0.get('verification',{}).get('independentSampleExamples',0) in [18,24],'Later supplementary batch exists; merge rather than overwrite'
sp=ROOT/'docs/marking/transcripts/2020-supplement3-source.json';source=json.loads(sp.read_text())
for s in source['sources']:assert sha(SRC/s['file'])==s['sha256']
r=d['questions']['dse2020-q13'];assert len(r['examples'])==10
r['notes'][-1]='本批另收第13題核卷樣本A–F共6份，分數1、1、2、0、1、0依核分表照錄。C一字及E三處刪改仍待辨；原定稿a–j十例及原分數不變。'
r['notes'] += ['A–F兩行各10格的位置另存sourceAnswerGrid，空格及標點照原格保留；網頁以兩行文字呈現，沒有改學生題目表格。C的「落地歸根」、F的「又」等可辨原用字保留，不為語意通順擅改。','E保留首格刪字、第四至第五格跨格刪字及第九格改作「不」的覆寫；「息。」在20格外，另明示格外旁插。沒有依編者標記長度重算原答案字數，不自行改原1分。','F採核分小組表的手改0分，同時記原印1分與修訂0分；定稿小寫f例仍1分，兩者不是同一套樣本。原卷沒有另列文字評語即明說，沒有自行重評。','本題新增4處手寫待辨（C1處、E3處），均以？？13-樣本字母序號逐處明示，包含刪改原字；第16、17題核卷樣本及其他會議資料另待後批。']
r['blocks'].append(dict(kind='paragraph',text='第二組第13題獨立核卷樣本A–F（C一字及E三處刪改待辨；F依核分表手改0分）：',bold=True,sourceFile='sample2.pdf',sourcePage=4))
for page in [4,5]:
 es=copy.deepcopy([e for e in source['examples'] if e['sourcePage']==page]);r['examples']+=es
 r['blocks'].append(dict(kind='table',rows=[],examples=es,sourceFile='sample2.pdf',sourcePage=page))
d['supplementaryTables'][0]['notes'][-1]='A–F為獨立核卷樣本，與定稿a–j等編號並非同一套答案。第8題已收12份樣本，第10題已收6份可辨文字（17處待辨）；第13題已收6份格內文字及刪改（4處待辨），F採手改0分；第16、17題目前僅列核分表分數，例答仍待收錄。'
d['scope']='乙部定稿及客觀答案63分；另收第8、10、13題24份核卷樣本（含待辨）及核分表，其餘補充待收'
v=d['verification'];v.update(numberedLongExamples=186,independentSampleExamples=24)
v['handwrittenUncertaintyDetails']+=source['uncertainties'];v['handwrittenUncertainties']=len(v['handwrittenUncertaintyDetails'])
v['pendingSupplementSources']=['第8題4處、第10題17處、第13題4處手寫待辨，均保留原標示','第二組第16、17題樣本文字','早期評卷稿及其他會議補充／教師報告，待盤點差異']
v['partiallyTranscribedSamples'].append(dict(question=13,samples=['C','E'],unresolvedSpans=4))
p=next(p for p in v['visuallyReviewedPages'] if p['file']=='sample2.pdf');p['pages']=[1,2,3,4,5];p['scope']='第1–4頁及第5頁第13題D–F；第16題未轉錄'
out=ROOT/'docs/marking/transcripts/2020-batch11.json';out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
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
a.update(transcript=dict(path=str(out.relative_to(ROOT)),sha256=sha(out)),coverage=old+coverage,scanCoverage=[c for c in a0['scanCoverage'] if c.get('batch')!=11 and not(c['file']=='sample2.pdf' and c['pages']==[4,5])]+[dict(c,batch=11) for c in source['scanCoverage']],supplementaryTables=d['supplementaryTables'],manualTranscript=dict(path=str(sp.relative_to(ROOT)),sha256=sha(sp)),manualTranscripts=[m for m in a0.get('manualTranscripts',[a0['manualTranscript']]) if m['path']!=str(sp.relative_to(ROOT))]+[dict(path=str(sp.relative_to(ROOT)),sha256=sha(sp))],images=0,imageManifest=[],questions=[dict(question=int(id.split('-q')[1]),blocks=len(r['blocks']),examples=len(r['examples']),scores=[e['score'] for e in r['examples']]) for id,r in d['questions'].items()])
(ROOT/'docs/marking/dse2020-complete-reference-audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print(json.dumps(a['questions'],ensure_ascii=False))
