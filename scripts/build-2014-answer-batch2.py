"""Rebuild checked 2014 Q1–6 without overwriting later batches."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
S=json.loads((ROOT/'docs/marking/2014-batch1-transcription.json').read_text());R,A=S['reference'],S['analysis']
target=ROOT/'dist/marking/2014/reference-text.json'
if target.exists() and json.loads(target.read_text()).get('completedQuestions') not in [list(range(1,4)),list(range(1,7))]:raise SystemExit('Later batch exists; refuse overwrite')
B=json.loads((ROOT/'docs/marking/2014-batch2-transcription.json').read_text());R['questions'].update(B['questions']);A['questions'].update(B['analyses']);R['sources']+=B['sources']
R.update(completedQuestions=list(range(1,7)),pendingQuestions=list(range(7,21)),scope='第1–6題6題34分已完整整理；第7–20題14題52分待整理');A.update(scope=R['scope'],version='20261203-2014-answer-batch2')
R['verification']['batch2']=B['verification'];R['verification'].update(completedMarks=34,pendingMarks=52)
for f,ps in B['verification']['scannedVisualPages'].items():R['verification']['scannedVisualPages'][f]=sorted(set(R['verification']['scannedVisualPages'].get(f,[])+ps))
target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
for name,data,g in [('marking-reference',R,'ReadingCoachMarking2014'),('answer-analysis',A,'ReadingCoachAnswerAnalysis2014')]:
 (ROOT/f'dist/dse2014-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+g+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
