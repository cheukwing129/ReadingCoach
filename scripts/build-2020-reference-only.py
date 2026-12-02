"""Publish only final marking references; retain prior sample transcripts as history."""
from pathlib import Path
import json,hashlib,re
ROOT=Path(__file__).resolve().parent.parent
p=ROOT/'docs/marking/transcripts'
d=json.loads((p/'2020-batch8.json').read_text())
old=json.loads((p/'2020-batch16.json').read_text())
a0=json.loads((ROOT/'docs/marking/dse2020-complete-reference-audit.json').read_text())
for key,r in d['questions'].items():
 assert r['examples']==[e for e in old['questions'][key]['examples'] if not e.get('sourceCollection')],key
 r['notes']=[note.replace('定稿及客觀答案為已核對範圍，獨立核卷樣本與補充資料仍待收錄，Word排版延後。','定稿及客觀答案已核對；Word排版延後。').replace('獨立核卷樣本與補充資料另待收錄，Word排版延後。','Word排版延後。') for note in r.get('notes',[])]
for r in d['questions'].values():
 r['notes']=['。'.join(part for part in note.split('。') if not re.search(r'獨立.*樣本|樣本.*核分|核分.*樣本|另套.*核分',part)) for note in r['notes']]
 r['notes']=[note for note in r['notes'] if note.strip('。')]
d.update(status='complete',scope='乙部第8至23題，共63分；只收錄定稿評分參考內各分數示例、評語及給分準則',collectionPolicy='只收錄評分參考中的示例及準則，不收錄獨立試卷樣本。')
v=d['verification'];v['pendingSupplementSources']=[];v['finalReferenceExamples']=162
assert sum(len(r['examples']) for r in d['questions'].values())==162
# Each page below is retained from the existing final-reference audit, not a new PDF review.
v['visuallyReviewedPages']=[row for row in v['visuallyReviewedPages'] if row['file'] in ('final2.pdf','final3.pdf','objective.pdf')]
out=p/'2020-reference-only.json';out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
(ROOT/'dist/dse2020-marking-reference.js').write_text('(function(root){const data='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root.ReadingCoachMarking2020=data;})(typeof window!=='undefined'?window:globalThis);\n")
lines=['2020完整教師評分參考：'+d['scope'],*d['generalPrinciples']]
for key,r in d['questions'].items():
 lines+=['\n'+key,*r.get('notes',[])]
 for b in r['blocks']:
  if b['kind']=='paragraph':lines.append(b['text'])
  elif b.get('examples'):
   for e in b['examples']:lines.extend([e['band'],e['text'],e['comment']])
  else:lines.append('\n'.join('\t'.join(c['text'] for c in row) for row in b['rows']))
(ROOT/'dist/marking/2020/reference-text.txt').write_text('\n'.join(line.rstrip() for line in '\n'.join(lines).splitlines())+'\n')
a={k:d[k] for k in ['year','verifiedAt','scope','status','sourceFormat','wordAvailable','completedQuestions','pendingQuestions','sources','verification','collectionPolicy']}
a.update(transcript=dict(path=str(out.relative_to(ROOT)),sha256=hashlib.sha256(out.read_bytes()).hexdigest()),coverage=a0['coverage'],images=0,imageManifest=[],questions=[dict(question=int(key.split('-q')[1]),blocks=len(r['blocks']),examples=len(r['examples']),scores=[e['score'] for e in r['examples']]) for key,r in d['questions'].items()],supersedes='2020-batch16.json; independent samples excluded by user instruction 2026-12-02')
(ROOT/'docs/marking/dse2020-complete-reference-audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
