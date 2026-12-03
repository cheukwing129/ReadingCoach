"""Rebuild Q1–12 from versioned checked transcripts, refusing later batches."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
first=json.loads((ROOT/'docs/marking/2016-batch1-transcription.json').read_text());R,A=first['reference'],first['analysis'];target=ROOT/'dist/marking/2016/reference-text.json'
if target.exists() and json.loads(target.read_text()).get('completedQuestions') not in [list(range(1,10)),list(range(1,13))]:raise SystemExit('Later batch exists; refuse overwrite')
for n in [2,3,4]:
 S=json.loads((ROOT/f'docs/marking/2016-batch{n}-transcription.json').read_text());R['questions'].update(S['questions']);A['questions'].update(S['analyses']);R['verification'][f'batch{n}']=S['verification']
 for f,ps in S['verification']['scannedVisualPages'].items():R['verification']['scannedVisualPages'][f]=sorted(set(R['verification']['scannedVisualPages'].get(f,[])+ps))
R.update(completedQuestions=list(range(1,13)),pendingQuestions=list(range(13,21)),scope='第一篇〈紅心番薯〉第1–12題12題51分已完整整理；文言第13–20題8題33分待整理');A.update(scope=R['scope'],version='20261203-2016-answer-batch4');R['verification']['excluded']=S['verification']['excluded']
target.write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
for name,data,g in [('marking-reference',R,'ReadingCoachMarking2016'),('answer-analysis',A,'ReadingCoachAnswerAnalysis2016')]:
 (ROOT/f'dist/dse2016-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+g+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
