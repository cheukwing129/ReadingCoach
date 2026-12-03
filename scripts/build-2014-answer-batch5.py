"""Rebuild checked 2014 Q1–16 without overwriting later batches."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
S=json.loads((ROOT/'docs/marking/2014-batch1-transcription.json').read_text());R,A=S['reference'],S['analysis']
target=ROOT/'dist/marking/2014/reference-text.json'
if target.exists() and json.loads(target.read_text()).get('completedQuestions') not in [list(range(1,13)),list(range(1,17))]:raise SystemExit('Later batch exists; refuse overwrite')
for batch in [2,3,4,5]:
 B=json.loads((ROOT/f'docs/marking/2014-batch{batch}-transcription.json').read_text());R['questions'].update(B['questions']);A['questions'].update(B['analyses']);R['sources']+=B['sources'];R['verification'][f'batch{batch}']=B['verification']
 for f,ps in B['verification']['scannedVisualPages'].items():R['verification']['scannedVisualPages'][f]=sorted(set(R['verification']['scannedVisualPages'].get(f,[])+ps))
R.update(verifiedAt='2026-12-04',completedQuestions=list(range(1,17)),pendingQuestions=list(range(17,21)),scope='第1–16題16題72分已完整整理（白話文12題54分、文言已收4題18分）；第17–20題文言4題14分待整理');A.update(scope=R['scope'],version='20261204-2014-answer-batch5');R['verification'].update(completedMarks=72,pendingMarks=14,completedVernacular=True)
target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
for name,data,g in [('marking-reference',R,'ReadingCoachMarking2014'),('answer-analysis',A,'ReadingCoachAnswerAnalysis2014')]:
 (ROOT/f'dist/dse2014-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+g+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
