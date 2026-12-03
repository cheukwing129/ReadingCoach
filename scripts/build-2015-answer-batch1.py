"""Rebuild the checked 2015 Q1–3 source transcript without overwriting later batches."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
S=json.loads((ROOT/'docs/marking/2015-batch1-transcription.json').read_text());R,A=S['reference'],S['analysis']
target=ROOT/'dist/marking/2015/reference-text.json'
if target.exists() and json.loads(target.read_text()).get('completedQuestions')!=[1,2,3]:raise SystemExit('Later batch exists; refuse overwrite')
target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
for name,data,g in [('marking-reference',R,'ReadingCoachMarking2015'),('answer-analysis',A,'ReadingCoachAnswerAnalysis2015')]:
 (ROOT/f'dist/dse2015-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+g+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
