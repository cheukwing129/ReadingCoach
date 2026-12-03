"""Rebuild the checked 2015 Q1–19 source transcript without overwriting later batches."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=json.loads((ROOT/'dist/marking/2015/reference-text.json').read_text());A=json.loads((ROOT/'dist/dse2015-answer-analysis.js').read_text().split('const data=',1)[1].split(';if(typeof module',1)[0])
target=ROOT/'dist/marking/2015/reference-text.json'
if target.exists() and json.loads(target.read_text()).get('completedQuestions') not in [list(range(1,14)),list(range(1,20))]:raise SystemExit('Later batch exists; refuse overwrite')
B=json.loads((ROOT/'docs/marking/2015-batch8-transcription.json').read_text());R['questions'].update(B['questions']);A['questions'].update(B['analyses'])
R.update(status="complete",completedQuestions=list(range(1,20)),pendingQuestions=[],scope='第1–19題19題86分已完整整理；白話53分、文言33分，全年完成');A.update(scope=R['scope'],version='20261203-2015-answer-batch8')
R['sources']=[s for s in R['sources'] if s['file'] not in {x['file'] for x in B['sources']}]+B['sources']
if B['generalPrinciplesScope'] not in R['generalPrinciples']:R['generalPrinciples'].insert(0,B['generalPrinciplesScope'])
R['verification']['batch8']=B['verification'];R['verification']['excluded']=B['verification']['excluded']
for f,ps in B['verification']['scannedVisualPages'].items():R['verification']['scannedVisualPages'][f]=sorted(set(R['verification']['scannedVisualPages'].get(f,[])+ps))
target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
for name,data,g in [('marking-reference',R,'ReadingCoachMarking2015'),('answer-analysis',A,'ReadingCoachAnswerAnalysis2015')]:
 (ROOT/f'dist/dse2015-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+g+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
