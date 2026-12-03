"""Complete Q11–13 from checked native text; keep earlier snapshots and reject later batches."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
first=json.loads((ROOT/'docs/marking/2017-batch1-transcription.json').read_text());second=json.loads((ROOT/'docs/marking/2017-batch2-transcription.json').read_text());S=json.loads((ROOT/'docs/marking/2017-batch3-transcription.json').read_text())
R,A=first['reference'],first['analysis']
target=ROOT/'dist/marking/2017/reference-text.json'
if target.exists() and json.loads(target.read_text()).get('completedQuestions') not in [list(range(1,11)),list(range(1,14))]:
    raise SystemExit('Later batch exists; refuse overwrite')
for batch in [second,S]:R['questions'].update(batch['questions']);A['questions'].update(batch['analyses'])
R.update(completedQuestions=list(range(1,14)),pendingQuestions=list(range(14,22)),scope='第一篇〈跑道〉第1–13題；13題57分已完成；第14–21題文言33分待整理')
A.update(scope=R['scope'],version='20261203-2017-answer-batch3')
R['verification']['scannedVisualPages']['mark2.pdf']=list(range(3,18));R['verification']['batch2']=second['verification'];R['verification']['batch3']=S['verification'];R['verification']['nativeTextAndVisualPages']['mark1.pdf']=list(range(2,19));R['verification']['excluded']=S['verification']['excluded']
target.write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
for name,data,global_name in [('marking-reference',R,'ReadingCoachMarking2017'),('answer-analysis',A,'ReadingCoachAnswerAnalysis2017')]:
    (ROOT/f'dist/dse2017-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+global_name+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
