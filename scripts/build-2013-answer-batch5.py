"""Rebuild complete 2013 Q1–19 from the five reviewed text transcripts.

Refuses to overwrite any unexpected coverage. Does not require or save PDF pages.
"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
S = json.loads((ROOT/'docs/marking/2013-batch1-transcription.json').read_text())
R, A = S['reference'], S['analysis']
target = ROOT/'dist/marking/2013/reference-text.json'
if target.exists() and json.loads(target.read_text()).get('completedQuestions') not in [list(range(1, 16)), list(range(1, 20))]:
    raise SystemExit('Unexpected coverage; refuse overwrite')
for batch in [2, 3, 4, 5]:
    B = json.loads((ROOT/f'docs/marking/2013-batch{batch}-transcription.json').read_text())
    R['questions'].update(B['questions'])
    A['questions'].update(B['analyses'])
    R['sources'] += B['sources']
    R['verification'][f'batch{batch}'] = B['verification']
    for f, pages in B['verification']['scannedVisualPages'].items():
        R['verification']['scannedVisualPages'][f] = sorted(set(R['verification']['scannedVisualPages'].get(f, []) + pages))
R.update(status='complete', verifiedAt='2026-12-04', completedQuestions=list(range(1, 20)), pendingQuestions=[],
         scope='全年第1–19題19題92分完整整理（白話文59分、文言33分）；老師答案頁與整卷答案表同步')
A.update(scope=R['scope'], version='20261204-2013-answer-batch5')
R['verification'].update(completedMarks=92, pendingMarks=0, completedVernacular=True, completedClassical=True,
                         sourceRecords=sum(len(q['examples']) for q in R['questions'].values()))
assert set(R['questions']) == set(A['questions']) == {f'dse2013-q{n}' for n in range(1, 20)}
assert R['verification']['sourceRecords'] == 337
assert len({e['id'] for q in R['questions'].values() for e in q['examples']}) == 337
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(json.dumps(R, ensure_ascii=False, indent=2)+'\n')
for name, data, global_name in [('marking-reference', R, 'ReadingCoachMarking2013'), ('answer-analysis', A, 'ReadingCoachAnswerAnalysis2013')]:
    (ROOT/f'dist/dse2013-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data, ensure_ascii=False, separators=(',', ':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+global_name+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
