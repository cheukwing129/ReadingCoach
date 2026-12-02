"""Append 2020 independent Q17 A–F choices and essays; score applies to ii only.
Usage: script SOURCE_DIR. Preserve handwritten uncertainty and inventory G–J separately.
"""
from pathlib import Path
import copy,hashlib,json,sys
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads((ROOT/'docs/marking/transcripts/2020-batch12.json').read_text());a0=json.loads((ROOT/'docs/marking/dse2020-complete-reference-audit.json').read_text())
assert a0['completedQuestions']==list(range(8,24))
assert a0.get('verification',{}).get('independentSampleExamples',0) in [30,36],'Later supplementary batch exists; merge rather than overwrite'
sp=ROOT/'docs/marking/transcripts/2020-supplement5-source.json';source=json.loads(sp.read_text())
for s in source['sources']:assert sha(SRC/s['file'])==s['sha256']
r=d['questions']['dse2020-q17'];assert len(r['examples'])==24
r['notes'][-1]='本批另收第二組第17題核卷樣本A–F六份，保留原(i)選項及(ii)論述；本卡分數2、3、3、1、2、4只屬(ii)，依核分表17.2列照錄。5處手寫待辨，原定稿a–x二十四份及正式客觀答案不變。'
r['notes'] += ['原樣本(i)選錯仍可能有(ii)分數，兩部分分開；不能因選項錯誤把論述改成0分。本次不自行推算(i)分數或總分。A的原印心定所安處照錄，正式客觀答案仍為心之所安處，不把原樣本當作正答。','A、B、C各1處及F2處手寫待辨，共5處以？？17-樣本序號逐處明示。C/E/F旁插保留，F密集覆寫處不強行還原成完整流暢答案，以上四份屬部分轉錄。','核卷樣本A–F與定稿a–x不同來源；沒有獨立文字評語即明說，不創作評語、不按現有準則重評。','樣本PDF第9–13頁另有核卷用G–J，第14頁視讀為空白；已盤點但G–J文字與分數均未完成核對，不能把A–F分數套到G–J或把整份14頁當作已完成。']
r['blocks'].append(dict(kind='paragraph',text='第二組第17題獨立核卷樣本A–F（保留原(i)選項；分數只屬(ii)；5處手寫待辨）：',bold=True,sourceFile='sample2.pdf',sourcePage=7))
for page in [7,8]:
 es=copy.deepcopy([e for e in source['examples'] if e['sourcePage']==page]);r['examples']+=es
 r['blocks'].append(dict(kind='table',rows=[],examples=es,sourceFile='sample2.pdf',sourcePage=page))
d['supplementaryTables'][0]['notes'][-1]='A–F為獨立核卷樣本，與定稿原例不同來源。已收第8、10、13、16、17題共36份樣本（含部分轉錄及待辨）；第17.2列只屬(ii)，不包含(i)。第9–13頁另有G–J核卷用樣本，文字與分數仍待核對。'
d['scope']='乙部定稿及客觀答案63分；另收第二組A–F共36份核卷樣本（含待辨）及核分表，G–J及其餘補充待收'
v=d['verification'];v.update(numberedLongExamples=198,independentSampleExamples=36)
v['handwrittenUncertaintyDetails']+=source['uncertainties'];v['handwrittenUncertainties']=len(v['handwrittenUncertaintyDetails'])
v['pendingSupplementSources']=['第8題4處、第10題17處、第13題4處、第16題9處、第17題5處手寫待辨，均保留原標示','第二組G–J核卷用樣本（PDF第9–13頁），分數亦待核對','早期評卷稿及其他會議補充／教師報告，待盤點差異']
v['partiallyTranscribedSamples'].append(dict(question=17,samples=['A','B','C','F'],unresolvedSpans=5));v['sourceInventory']=source['sourceInventory']
p=next(p for p in v['visuallyReviewedPages'] if p['file']=='sample2.pdf');p['pages']=list(range(1,9));p['scope']='第1–8頁A–F已按題目轉錄，含待辨；第9–13頁G–J僅盤點，第14頁視讀空白'
out=ROOT/'docs/marking/transcripts/2020-batch13.json';out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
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
a.update(transcript=dict(path=str(out.relative_to(ROOT)),sha256=sha(out)),coverage=old+coverage,scanCoverage=[c for c in a0['scanCoverage'] if c.get('batch')!=13 and not(c['file']=='sample2.pdf' and c['pages']==[7,8])]+[dict(c,batch=13) for c in source['scanCoverage']],supplementaryTables=d['supplementaryTables'],sourceInventory=source['sourceInventory'],manualTranscript=dict(path=str(sp.relative_to(ROOT)),sha256=sha(sp)),manualTranscripts=[m for m in a0.get('manualTranscripts',[a0['manualTranscript']]) if m['path']!=str(sp.relative_to(ROOT))]+[dict(path=str(sp.relative_to(ROOT)),sha256=sha(sp))],images=0,imageManifest=[],questions=[dict(question=int(id.split('-q')[1]),blocks=len(r['blocks']),examples=len(r['examples']),scores=[e['score'] for e in r['examples']]) for id,r in d['questions'].items()])
(ROOT/'docs/marking/dse2020-complete-reference-audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print(json.dumps(a['questions'],ensure_ascii=False))
