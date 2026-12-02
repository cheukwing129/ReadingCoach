"""Append manual transcription of 2020 independent Q16 samples, with explicit gaps.
Usage: script SOURCE_DIR. No native-text equality claim for scanned handwriting.
"""
from pathlib import Path
import copy,hashlib,json,sys
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads((ROOT/'docs/marking/transcripts/2020-batch11.json').read_text());a0=json.loads((ROOT/'docs/marking/dse2020-complete-reference-audit.json').read_text())
assert a0['completedQuestions']==list(range(8,24))
assert a0.get('verification',{}).get('independentSampleExamples',0) in [24,30],'Later supplementary batch exists; merge rather than overwrite'
sp=ROOT/'docs/marking/transcripts/2020-supplement4-source.json';source=json.loads(sp.read_text())
for s in source['sources']:assert sha(SRC/s['file'])==s['sha256']
r=d['questions']['dse2020-q16'];assert len(r['examples'])==14
r['notes'][-1]='本批另收第二組第16題核卷樣本A–F共6份，分數4、1、2、4、1、2依核分表照錄；9處手寫仍待辨，原定稿a–n十四份不變。'
r['notes'] += ['核卷樣本與定稿原例為不同來源，不能因分析方向看似相近而混同分數；所有分數據核分小組表，不自行重評。原卷未另列文字評語即明說，不創作評語冒充原評語。','本題手寫待辨A2處、B1處、D2處、E3處、F1處，共9處，以？？16-樣本序號明示；以上五份為partial，C僅表示已視讀轉錄，並非原生文字等同比對。','A旁插主旨、E旁插及刪去母親、F旁插作者與另一待辨動詞均保留。原用字與語病照錄，不將低分例答改寫成完整答案。','本批只含第5頁下半A–B及第6頁C–F；第13題舊範圍與第7頁起第17題不重複收入。其餘會議資料及Word排版延後。']
r['blocks'].append(dict(kind='paragraph',text='第二組第16題獨立核卷樣本A–F（9處手寫待辨；原分數依核分表照錄）：',bold=True,sourceFile='sample2.pdf',sourcePage=5))
for page in [5,6]:
 es=copy.deepcopy([e for e in source['examples'] if e['sourcePage']==page]);r['examples']+=es
 r['blocks'].append(dict(kind='table',rows=[],examples=es,sourceFile='sample2.pdf',sourcePage=page))
d['supplementaryTables'][0]['notes'][-1]='A–F為獨立核卷樣本，與定稿原例並非同一套答案。已收第8、10、13、16題30份樣本（含部分轉錄及待辨）；第17題目前僅列核分表分數，例答仍待收錄。'
d['scope']='乙部定稿及客觀答案63分；另收第8、10、13、16題30份核卷樣本（含待辨）及核分表，其餘補充待收'
v=d['verification'];v.update(numberedLongExamples=192,independentSampleExamples=30)
v['handwrittenUncertaintyDetails']+=source['uncertainties'];v['handwrittenUncertainties']=len(v['handwrittenUncertaintyDetails'])
v['pendingSupplementSources']=['第8題4處、第10題17處、第13題4處、第16題9處手寫待辨，均保留原標示','第二組第17題樣本文字','早期評卷稿及其他會議補充／教師報告，待盤點差異']
v['partiallyTranscribedSamples'].append(dict(question=16,samples=['A','B','D','E','F'],unresolvedSpans=9))
p=next(p for p in v['visuallyReviewedPages'] if p['file']=='sample2.pdf');p['pages']=[1,2,3,4,5,6];p['scope']='第1–6頁已按題目分批轉錄，含待辨；第17題未收錄'
out=ROOT/'docs/marking/transcripts/2020-batch12.json';out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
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
a.update(transcript=dict(path=str(out.relative_to(ROOT)),sha256=sha(out)),coverage=old+coverage,scanCoverage=[c for c in a0['scanCoverage'] if c.get('batch')!=12 and not(c['file']=='sample2.pdf' and c['pages']==[5,6])]+[dict(c,batch=12) for c in source['scanCoverage']],supplementaryTables=d['supplementaryTables'],manualTranscript=dict(path=str(sp.relative_to(ROOT)),sha256=sha(sp)),manualTranscripts=[m for m in a0.get('manualTranscripts',[a0['manualTranscript']]) if m['path']!=str(sp.relative_to(ROOT))]+[dict(path=str(sp.relative_to(ROOT)),sha256=sha(sp))],images=0,imageManifest=[],questions=[dict(question=int(id.split('-q')[1]),blocks=len(r['blocks']),examples=len(r['examples']),scores=[e['score'] for e in r['examples']]) for id,r in d['questions'].items()])
(ROOT/'docs/marking/dse2020-complete-reference-audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print(json.dumps(a['questions'],ensure_ascii=False))
