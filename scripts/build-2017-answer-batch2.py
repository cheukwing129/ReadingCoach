"""Add visually checked Q7–10 without altering first-batch records or later batches."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
S=json.loads((ROOT/'docs/marking/2017-batch2-transcription.json').read_text())
first=json.loads((ROOT/'docs/marking/2017-batch1-transcription.json').read_text())
R,A=first['reference'],first['analysis']
target=ROOT/'dist/marking/2017/reference-text.json'
if target.exists() and json.loads(target.read_text()).get('completedQuestions') not in [list(range(1,7)),list(range(1,11))]:
    raise SystemExit('Later batch exists; refuse overwrite')
R['questions'].update(S['questions']);A['questions'].update(S['analyses'])
R.update(completedQuestions=list(range(1,11)),pendingQuestions=list(range(11,22)),scope='第一篇〈跑道〉第1–10題；10題45分；第11–21題待整理')
A.update(scope=R['scope'],version='20261203-2017-answer-batch2')
R['verification']['scannedVisualPages']['mark2.pdf']=list(range(3,18))
R['verification']['batch2']=S['verification']
R['verification']['excluded']='獨立考生樣本、原頁圖片；第11–21題尚待整理。'
target.write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
for name,data,global_name in [('marking-reference',R,'ReadingCoachMarking2017'),('answer-analysis',A,'ReadingCoachAnswerAnalysis2017')]:
    (ROOT/f'dist/dse2017-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+global_name+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
