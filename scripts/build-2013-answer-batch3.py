"""Rebuild checked 2013 Q1–12 without overwriting later batches."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
S=json.loads((ROOT/'docs/marking/2013-batch1-transcription.json').read_text());R,A=S['reference'],S['analysis']
target=ROOT/'dist/marking/2013/reference-text.json'
if target.exists() and json.loads(target.read_text()).get('completedQuestions') not in [list(range(1,8)),list(range(1,13))]:raise SystemExit('Later batch exists; refuse overwrite')
for batch in [2,3]:
 B=json.loads((ROOT/f'docs/marking/2013-batch{batch}-transcription.json').read_text());R['questions'].update(B['questions']);A['questions'].update(B['analyses']);R['sources']+=B['sources'];R['verification'][f'batch{batch}']=B['verification']
 for f,ps in B['verification']['scannedVisualPages'].items():R['verification']['scannedVisualPages'][f]=sorted(set(R['verification']['scannedVisualPages'].get(f,[])+ps))
R.update(verifiedAt='2026-12-04',completedQuestions=list(range(1,13)),pendingQuestions=list(range(13,20)),scope='白話文第1–12題12題59分已完整整理；文言第13–19題7題33分待核對（全年19題92分）');A.update(scope=R['scope'],version='20261204-2013-answer-batch3');R['verification'].update(completedMarks=59,pendingMarks=33,completedVernacular=True,sourceRecords=sum(len(q['examples']) for q in R['questions'].values()))
target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
for name,data,g in [('marking-reference',R,'ReadingCoachMarking2013'),('answer-analysis',A,'ReadingCoachAnswerAnalysis2013')]:
 (ROOT/f'dist/dse2013-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+g+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
