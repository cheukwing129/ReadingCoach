"""Reproduce visually checked 2017 Q1–6 from versioned transcription, without source page images."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
S=json.loads((ROOT/'docs/marking/2017-batch1-transcription.json').read_text())
R,A=S['reference'],S['analysis']
target=ROOT/'dist/marking/2017/reference-text.json'
if target.exists() and json.loads(target.read_text()).get('completedQuestions')!=R['completedQuestions']:
    raise SystemExit('Later batch exists; refuse overwrite')
target.parent.mkdir(parents=True,exist_ok=True)
target.write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
for name,data,global_name in [('marking-reference',R,'ReadingCoachMarking2017'),('answer-analysis',A,'ReadingCoachAnswerAnalysis2017')]:
    (ROOT/f'dist/dse2017-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+global_name+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
