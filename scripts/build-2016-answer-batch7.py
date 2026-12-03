"""Rebuild Q1–20 from versioned checked transcripts, refusing later batches."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
first=json.loads((ROOT/'docs/marking/2016-batch1-transcription.json').read_text());R,A=first['reference'],first['analysis'];target=ROOT/'dist/marking/2016/reference-text.json'
if target.exists() and json.loads(target.read_text()).get('completedQuestions') not in [list(range(1,20)),list(range(1,21))]:raise SystemExit('Later batch exists; refuse overwrite')
for n in [2,3,4,5,6,7]:
 S=json.loads((ROOT/f'docs/marking/2016-batch{n}-transcription.json').read_text());R['questions'].update(S['questions']);A['questions'].update(S['analyses']);R['verification'][f'batch{n}']=S['verification']
 for f,ps in S['verification']['scannedVisualPages'].items():R['verification']['scannedVisualPages'][f]=sorted(set(R['verification']['scannedVisualPages'].get(f,[])+ps))
R.update(status='complete',completedQuestions=list(range(1,21)),pendingQuestions=[],scope='第1–20題全年20題84分完整收錄；白話51分、文言33分');A.update(scope=R['scope'],version='20261203-2016-answer-batch7');R['verification']['excluded']=S['verification']['excluded']
R['sources'].append(dict(file='mark3.pdf',driveId='1ThwUymrPovKGKj4vEmYPIB7pIJuW8UjI',title='第三組19/4/2016修訂本',sha256='552ad28d6cfb6f7b28606d07819badbf315ec7567b35b3e4a983f07add8ab699'))
R['generalPrinciples'][0]='第一、二組（第1–12題）：'+R['generalPrinciples'][0]
R['generalPrinciples'].append('第三組（第13–20題）：第13及14題錯別字扣分，每個錯字扣1分，每道分題最多扣1分；每組同一錯別字只扣一次分。Q14錯別字與文句不通合共最多只扣1分。')
target.write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
for name,data,g in [('marking-reference',R,'ReadingCoachMarking2016'),('answer-analysis',A,'ReadingCoachAnswerAnalysis2016')]:
 (ROOT/f'dist/dse2016-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+g+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
