"""Rebuild the checked 2015 Q1–11 source transcript without overwriting later batches."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=json.loads((ROOT/'dist/marking/2015/reference-text.json').read_text());A=json.loads((ROOT/'dist/dse2015-answer-analysis.js').read_text().split('const data=',1)[1].split(';if(typeof module',1)[0])
target=ROOT/'dist/marking/2015/reference-text.json'
if target.exists() and json.loads(target.read_text()).get('completedQuestions') not in [list(range(1,11)),list(range(1,12))]:raise SystemExit('Later batch exists; refuse overwrite')
B=json.loads((ROOT/'docs/marking/2015-batch6-transcription.json').read_text());R['questions'].update(B['questions']);A['questions'].update(B['analyses'])
R.update(completedQuestions=list(range(1,12)),pendingQuestions=list(range(12,20)),scope='第1–11題11題53分已完整整理；第12–19題8題33分待整理');A.update(scope=R['scope'],version='20261203-2015-answer-batch6')
R['sources']=[s for s in R['sources'] if s['file'] not in {x['file'] for x in B['sources']}]+B['sources']
R['verification']['batch6']=B['verification'];R['verification']['excluded']=B['verification']['excluded']
for f,ps in B['verification']['scannedVisualPages'].items():R['verification']['scannedVisualPages'][f]=sorted(set(R['verification']['scannedVisualPages'].get(f,[])+ps))
target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
for name,data,g in [('marking-reference',R,'ReadingCoachMarking2015'),('answer-analysis',A,'ReadingCoachAnswerAnalysis2015')]:
 (ROOT/f'dist/dse2015-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+g+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
