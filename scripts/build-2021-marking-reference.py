"""Build text-only 2021 reviewed batches from visually verified scan transcription.
Usage: primary runtime Python scripts/build-2021-marking-reference.py SOURCE_DIR
No PDF text extraction is treated as reliable for mark2/mark3: both are scans.
The reviewed transcript is versioned alongside the audit; images stay local only.
"""
from pathlib import Path
import hashlib,json,sys
import fitz
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1]);T=max((ROOT/'docs/marking/transcripts').glob('2021-batch*.json'),key=lambda p:int(p.stem.split('batch')[-1]))
d=json.loads(T.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ids={'mark2.pdf':'1BhDr5zFCBUMi3IWv4KhKIfyzJugJrgC1','mark3.pdf':'1bvQVW59IBHw3WlsIYGpW-F2BQFYvgl4z','objective.pdf':'19VZWsDkoIVM3UH5YPusPnc9SjNN1-TwD','mark4.pdf':'1vn4LilqFokvCnR_FdrxD-8gWAYXHKn_u','q22extra.pdf':'16saUz42dNpxnpe65IAKpEpsbYpC-60hT'}
d['sources']=[{'file':name,'fileId':id,'url':f'https://drive.google.com/file/d/{id}/view','sha256':sha(SRC/name),'bytes':(SRC/name).stat().st_size,'pages':len(fitz.open(SRC/name))} for name,id in ids.items()]
d['generalPrinciples'].insert(0,'以下為第三組一般原則，本批適用第10(ii)、第14及第16題；第9題另按第二組的專題規則評閱，本題不扣冗餘答案分；第11題亦依第二組專題規則獨立評閱；第四組第19–22題一般原則另隨第19題收錄。')
assert [e['score'] for e in d['questions']['dse2021-q10']['examples']]==[3,3,2,2,2,1,1,0,0]
assert sum(len(r['examples']) for r in d['questions'].values())==d['verification']['numberedLongExamples']+d['verification'].get('unnumberedSupplementExamples',0)
assert sum(b['kind']=='table' for b in d['questions']['dse2021-q9']['blocks'])==4
p=ROOT/'dist/dse2021-marking-reference.js'
p.write_text('(function(root){const data='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root.ReadingCoachMarking2021=data;})(typeof window!=='undefined'?window:globalThis);\n")
lines=['2021年完整評分參考：'+d['scope'],*d['generalPrinciples']]
for id,r in d['questions'].items():
 lines.extend(['\n'+id,*r.get('notes',[])])
 for b in r['blocks']:
  if b['kind']=='paragraph':lines.append(b['text'])
  elif b.get('examples'):
   for e in b['examples']:
    lines.extend([e['band'],e['text'],e['comment']])
  else:lines.append('\n'.join('\t'.join(c['text'] for c in row) for row in b['rows']))
out=ROOT/'dist/marking/2021';out.mkdir(exist_ok=True,parents=True)
(out/'reference-text.txt').write_text('\n'.join(line.rstrip() for line in '\n'.join(lines).splitlines()).strip()+'\n')
a={k:d[k] for k in ['year','verifiedAt','scope','status','sourceFormat','wordAvailable','completedQuestions','pendingQuestions','sources','verification']}
a['transcript']={'path':str(T.relative_to(ROOT)),'sha256':sha(T)};a['images']=0;a['imageManifest']=[]
a['questions']=[{'question':n,'blocks':len(d['questions']['dse2021-q'+str(n)]['blocks']),'examples':len(d['questions']['dse2021-q'+str(n)]['examples']),'scores':[e['score'] for e in d['questions']['dse2021-q'+str(n)]['examples']]} for n in d['completedQuestions']]
(ROOT/'docs/marking/dse2021-complete-reference-audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'questions':a['questions'],'scannedPagesVisuallyReviewed':sum(len(p['pages']) for p in d['verification']['visuallyReviewedPages']),'images':0},ensure_ascii=False))
