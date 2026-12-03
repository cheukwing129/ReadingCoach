"""Rebuild checked 2014 Q1–10 without overwriting later batches."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
S=json.loads((ROOT/'docs/marking/2014-batch1-transcription.json').read_text());R,A=S['reference'],S['analysis']
target=ROOT/'dist/marking/2014/reference-text.json'
if target.exists() and json.loads(target.read_text()).get('completedQuestions') not in [list(range(1,7)),list(range(1,11))]:raise SystemExit('Later batch exists; refuse overwrite')
for batch in [2,3]:
 B=json.loads((ROOT/f'docs/marking/2014-batch{batch}-transcription.json').read_text());R['questions'].update(B['questions']);A['questions'].update(B['analyses']);R['sources']+=B['sources'];R['verification'][f'batch{batch}']=B['verification']
 for f,ps in B['verification']['scannedVisualPages'].items():R['verification']['scannedVisualPages'][f]=sorted(set(R['verification']['scannedVisualPages'].get(f,[])+ps))
R.update(completedQuestions=list(range(1,11)),pendingQuestions=list(range(11,21)),scope='第1–10題10題42分已完整整理；第11–20題10題44分待整理');A.update(scope=R['scope'],version='20261203-2014-answer-batch3');R['verification'].update(completedMarks=42,pendingMarks=44)
target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
for name,data,g in [('marking-reference',R,'ReadingCoachMarking2014'),('answer-analysis',A,'ReadingCoachAnswerAnalysis2014')]:
 (ROOT/f'dist/dse2014-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+g+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
