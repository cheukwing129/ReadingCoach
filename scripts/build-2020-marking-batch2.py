"""Merge Q11 final reference into reviewed 2020 batch one. Native PDF text only.
Usage: primary runtime Python scripts/build-2020-marking-batch2.py SOURCE_DIR
Requires final3.pdf plus sources already recorded in batch one.
"""
from pathlib import Path
import collections,hashlib,json,re,sys
import fitz
ROOT=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1]);D=fitz.open(SRC/'final3.pdf');coverage=[]
d=json.loads((ROOT/'docs/marking/transcripts/2020-batch1.json').read_text());a0=json.loads((ROOT/'docs/marking/dse2020-complete-reference-audit.json').read_text())
assert a0['completedQuestions'] in [[8,9,10],[8,9,10,11]],'Later batch exists; merge rather than overwrite'
CJK=lambda s:collections.Counter(re.findall(r'[\u3400-\u9fff\U00020000-\U0003134f]',s))
# Reuse reviewed native extraction helpers without running the first-batch builder.
s=(ROOT/'scripts/build-2020-marking-reference.py').read_text();helpers='def table_block'+s.split('def table_block',1)[1].split('refs=',1)[0];exec(helpers.replace("'final2.pdf'","'final3.pdf'"))
r=dict(group=3,blocks=[],examples=[],originalPages=[],meetingPages=[],teacherPages=[],objectiveAnswers=['D'])
r['blocks'].append(dict(kind='paragraph',text='第11(i)題：D（2分）。依原客觀題答案核對；(ii)①原因不同、②感覺相同各2分，共6分。',bold=False,sourceFile='objective.pdf',sourcePage=1))
r['blocks'].append(dict(kind='paragraph',text='第三組定稿一般原則（本題適用）：',bold=True,sourceFile='final3.pdf',sourcePage=2))
r['blocks'] += [b for _,b,_ in page_blocks(2)]
for n in [3,4]:r['blocks'] += [b for _,b,_ in page_blocks(n)]
cut=min(rect.y0 for rect in D[4].search_for('12.'))-1
r['blocks'] += [b for _,b,_ in page_blocks(5,cut)]
# Join the content-summary table across pages 3 and 4.
contexts=[b for b in r['blocks'] if b['kind']=='table' and (b['rows'][0][0]['text'] in ['人物','作者'])];assert len(contexts)==2
contexts[0]['rows'] += contexts[1]['rows'];contexts[0]['sourceContinuationPage']=4;r['blocks'].remove(contexts[1])
main=next(b for b in r['blocks'] if b['kind']=='table' and b['rows'][0][0]['text']=='分題')
cont=next(b for b in r['blocks'] if b['kind']=='table' and b['sourcePage']==5)
for i in range(4):main['rows'][2][i]['text']+='\n'+cont['rows'][0][i]['text']
main['sourceContinuationRows']=cont['rows'];main['sourceContinuationPage']=5;r['blocks'].remove(cont)
main['examples']=[];scores=[[2,2,2,2,1,1,1,0,0,0],[2,2,1,1,0,0,0]]
for ri,row in enumerate(main['rows'][1:]):
 part='ii-'+str(ri+1)
 for ci,cell in enumerate(row[1:],1):
  for m in re.finditer(r'(?ms)^([a-z])\.\s.*?(?=^[a-z]\.\s|\Z)',cell['text']):
   letter=m[1];score=scores[ri][ord(letter)-97];text=m[0].strip()
   e=dict(id=f'final3-q11-{part}-{letter}',index=f'{part}-{letter}',sourceIndex=letter,part=part,score=score,band=f'(ii)'+('①原因不同' if ri==0 else '②感覺相同')+' · '+main['rows'][0][ci]['text']+f'；本例{score}分',text=text,comment='原稿未另列評語；逐點給分與括註見例文。',sourceFile='final3.pdf',sourcePage=4,kind='long')
   if ri==1 and letter in 'df':e['sourcePages']=[4,5]
   if ri==1 and letter=='g':e['sourcePage']=5
   if ri==1 and letter=='b':e['sourceUnderlines']=['總在不經意間襲來','在往後幾年不斷地受「疼」折磨着','椎心刺骨','無法喘氣']
   if ri==1 and letter=='d':e['sourceUnderlines']=['讓他久久無法喘氣','折磨人的感覺']
   main['examples'].append(e);r['examples'].append(e)
assert len(r['examples'])==17
r['notes']=['(i)選擇題2分，(ii)①原因不同及②感覺相同各2分；完整保留10份原因比較及7份感覺比較原例。','①須有比較意識；只寫父親或作者一方全題不給分。有比較但原因不準確／錯誤仍可給分，原f例雙方原因均欠準確仍列1分；原j例一方欠準確、另一方錯誤列0分，均照錄原分類，不以簡化規則改分。','②兩個重點分別為持久及難受，須就同一重點對舉兩人；原f例分別只寫父親持久、作者難受，列0分。d例只對舉難受列1分，跨頁括註已接合。','內容重點表由PDF第3–4頁接合；②d及f例的括註由第4–5頁接合，g例在第5頁。所有原文及逐點分數保留，不改寫低分原例。原稿用錐心刺骨／椎心刺骨兩種字形亦照錄。','第三組一般原則另隨本題按定稿第2頁保留，其中「除第18題外」指後續詞解題，不影響第11題。獨立樣本試卷及核分補充仍待另批，未當作本批全部材料已完成。']
d['questions']['dse2020-q11']=r;d.update(scope='乙部第8至11題，共23分；第12至23題待後續批次',completedQuestions=[8,9,10,11],pendingQuestions=list(range(12,24)))
id='1M2LBiIe_N21E_m4JNj1Zx8wfuSpOSSGS';p=SRC/'final3.pdf';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d['sources'].append(dict(file='final3.pdf',fileId=id,url=f'https://drive.google.com/file/d/{id}/view',sha256=sha(p),bytes=p.stat().st_size,pages=len(D)))
d['verification']['visuallyReviewedPages'].append(dict(file='final3.pdf',pages=[2,3,4,5]));d['verification']['numberedLongExamples']=45
out=ROOT/'docs/marking/transcripts/2020-batch2.json';out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
(ROOT/'dist/dse2020-marking-reference.js').write_text('(function(root){const data='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root.ReadingCoachMarking2020=data;})(typeof window!=='undefined'?window:globalThis);\n")
lines=['2020完整教師評分參考：'+d['scope'],*d['generalPrinciples']]
for id,r in d['questions'].items():
 lines+=['\n'+id,*r.get('notes',[])]
 for b in r['blocks']:
  if b['kind']=='paragraph':lines.append(b['text'])
  elif b.get('examples'):
   for e in b['examples']:lines.extend([e['band'],e['text'],e['comment']])
  else:lines.append('\n'.join('\t'.join(c['text'] for c in row) for row in b['rows']))
(ROOT/'dist/marking/2020/reference-text.txt').write_text('\n'.join(line.rstrip() for line in '\n'.join(lines).splitlines())+'\n')
a={k:d[k] for k in ['year','verifiedAt','scope','status','sourceFormat','wordAvailable','completedQuestions','pendingQuestions','sources','verification']}
a.update(transcript=dict(path=str(out.relative_to(ROOT)),sha256=sha(out)),coverage=[c for c in a0['coverage'] if c['file']!='final3.pdf']+coverage,images=0,imageManifest=[],questions=[dict(question=int(id.split('-q')[1]),blocks=len(r['blocks']),examples=len(r['examples']),scores=[e['score'] for e in r['examples']]) for id,r in d['questions'].items()])
(ROOT/'docs/marking/dse2020-complete-reference-audit.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');print(json.dumps(a['questions'],ensure_ascii=False))
