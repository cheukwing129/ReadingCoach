"""Rebuild the visually checked 2016 first batch; reject later batches."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
S=json.loads((ROOT/'docs/marking/2016-batch1-transcription.json').read_text())
R,A=S['reference'],S['analysis'];target=ROOT/'dist/marking/2016/reference-text.json'
if target.exists() and json.loads(target.read_text()).get('completedQuestions')!=[1,2,3,4]:raise SystemExit('Later batch exists; refuse overwrite')
target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
for name,data,g in [('marking-reference',R,'ReadingCoachMarking2016'),('answer-analysis',A,'ReadingCoachAnswerAnalysis2016')]:
 (ROOT/f'dist/dse2016-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+g+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
