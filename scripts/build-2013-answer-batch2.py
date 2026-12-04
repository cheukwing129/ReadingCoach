"""Rebuild checked 2013 Q1–7 without overwriting later batches."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
S=json.loads((ROOT/'docs/marking/2013-batch1-transcription.json').read_text());R,A=S['reference'],S['analysis']
target=ROOT/'dist/marking/2013/reference-text.json'
if target.exists() and json.loads(target.read_text()).get('completedQuestions') not in [[1,2,3],list(range(1,8))]:raise SystemExit('Later batch exists; refuse overwrite')
B=json.loads((ROOT/'docs/marking/2013-batch2-transcription.json').read_text());R['questions'].update(B['questions']);A['questions'].update(B['analyses']);R['sources']+=B['sources'];R['verification']['batch2']=B['verification']
for f,ps in B['verification']['scannedVisualPages'].items():R['verification']['scannedVisualPages'][f]=sorted(set(R['verification']['scannedVisualPages'].get(f,[])+ps))
R.update(verifiedAt='2026-12-04',completedQuestions=list(range(1,8)),pendingQuestions=list(range(8,20)),scope='第1–7題7題40分已完整整理；第8–19題12題52分待核對（全年19題92分）');A.update(scope=R['scope'],version='20261204-2013-answer-batch2');R['verification'].update(completedMarks=40,pendingMarks=52,sourceRecords=sum(len(q['examples']) for q in R['questions'].values()))
target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
for name,data,g in [('marking-reference',R,'ReadingCoachMarking2013'),('answer-analysis',A,'ReadingCoachAnswerAnalysis2013')]:
 (ROOT/f'dist/dse2013-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+g+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
