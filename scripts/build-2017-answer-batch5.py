"""Rebuild all Q1–21 from versioned transcriptions; refuse to overwrite later batches."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
first=json.loads((ROOT/'docs/marking/2017-batch1-transcription.json').read_text())
R,A=first['reference'],first['analysis']
target=ROOT/'dist/marking/2017/reference-text.json'
if target.exists() and json.loads(target.read_text()).get('completedQuestions') not in [list(range(1,19)),list(range(1,22))]:
    raise SystemExit('Later batch exists; refuse overwrite')
for n in [2,3,4,5]:
    S=json.loads((ROOT/f'docs/marking/2017-batch{n}-transcription.json').read_text())
    R['questions'].update(S['questions']);A['questions'].update(S['analyses']);R['verification'][f'batch{n}']=S['verification']
R.update(completedQuestions=list(range(1,22)),pendingQuestions=[],status='complete',scope='2017兩篇第1–21題21題90分；完整評分參考與逐例分析已完成')
A.update(scope=R['scope'],version='20261203-2017-answer-batch5',source='第一、二組16/04/2017、第三組17/04/2017修訂本及原客觀答案頁；逐例分析為編者撰寫。')
R['verification']['scannedVisualPages']['mark2.pdf']=list(range(3,18))
R['verification']['nativeTextAndVisualPages']['mark1.pdf']=list(range(2,19))
R['verification']['nativeTextAndVisualPages']['mark3.pdf']=list(range(2,15))
R['verification']['excluded']=S['verification']['excluded']
R['sources'].append(dict(file='mark3.pdf',driveId='1iJceR9S94Gy-sSgygM9j-gcF_PEwdjZ3',title='第三組（第14、15、18、19、21題）17/04/2017修訂本',sha256=S['verification']['sourceHashes']['mark3.pdf'],pdfPages=14))
R['generalPrinciples'][0]='【第一、二組第1–13題】'+R['generalPrinciples'][0]
R['generalPrinciples'].append('【第三組第14–21題】第14及15題每個錯別字扣1分，每道分題最多扣1分；每組同一錯別字只扣一次分。如僅抄錄原文，不給分。其餘第三組一般原則及各題特例見各題原文。第18(ii)另規定錯別字嚴重影響答案準確度可扣1分。')
target.write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
for name,data,global_name in [('marking-reference',R,'ReadingCoachMarking2017'),('answer-analysis',A,'ReadingCoachAnswerAnalysis2017')]:
    (ROOT/f'dist/dse2017-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+global_name+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
