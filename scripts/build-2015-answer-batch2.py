"""Rebuild the checked 2015 Q1–5 source transcript without overwriting later batches."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
S=json.loads((ROOT/'docs/marking/2015-batch1-transcription.json').read_text());R,A=S['reference'],S['analysis']
target=ROOT/'dist/marking/2015/reference-text.json'
if target.exists() and json.loads(target.read_text()).get('completedQuestions') not in [[1,2,3],[1,2,3,4,5]]:raise SystemExit('Later batch exists; refuse overwrite')
B=json.loads((ROOT/'docs/marking/2015-batch2-transcription.json').read_text());R['questions'].update(B['questions']);A['questions'].update(B['analyses'])
R.update(completedQuestions=[1,2,3,4,5],pendingQuestions=list(range(6,20)),scope='第1–5題5題24分已完整整理；第6–19題14題62分待整理');A.update(scope=R['scope'],version='20261203-2015-answer-batch2')
R['verification']['batch2']=B['verification'];R['verification']['excluded']=B['verification']['excluded']
for f,ps in B['verification']['scannedVisualPages'].items():R['verification']['scannedVisualPages'][f]=sorted(set(R['verification']['scannedVisualPages'].get(f,[])+ps))
target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
for name,data,g in [('marking-reference',R,'ReadingCoachMarking2015'),('answer-analysis',A,'ReadingCoachAnswerAnalysis2015')]:
 (ROOT/f'dist/dse2015-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+g+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
