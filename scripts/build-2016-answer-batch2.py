"""Rebuild Q1–7 from checked transcripts; reject any later batch."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
first=json.loads((ROOT/'docs/marking/2016-batch1-transcription.json').read_text());S=json.loads((ROOT/'docs/marking/2016-batch2-transcription.json').read_text());R,A=first['reference'],first['analysis'];target=ROOT/'dist/marking/2016/reference-text.json'
if target.exists() and json.loads(target.read_text()).get('completedQuestions') not in [[1,2,3,4],list(range(1,8))]:raise SystemExit('Later batch exists; refuse overwrite')
R['questions'].update(S['questions']);A['questions'].update(S['analyses'])
R.update(completedQuestions=list(range(1,8)),pendingQuestions=list(range(8,21)),scope='第一篇〈紅心番薯〉第1–7題7題31分；第8–20題待整理')
A.update(scope=R['scope'],version='20261203-2016-answer-batch2')
R['verification']['batch2']=S['verification']
for f,ps in S['verification']['scannedVisualPages'].items():R['verification']['scannedVisualPages'][f]=sorted(set(R['verification']['scannedVisualPages'].get(f,[])+ps))
R['verification']['excluded']=S['verification']['excluded']
target.write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
for name,data,g in [('marking-reference',R,'ReadingCoachMarking2016'),('answer-analysis',A,'ReadingCoachAnswerAnalysis2016')]:
 (ROOT/f'dist/dse2016-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+g+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
