"""2018 Q9–12: visually checked group 2 pp2–4; no independent sample scripts.

Canonical converted source is versioned JSON. Re-running refuses to overwrite
later batches. Objective keys retain the prior indexed-source provenance.
"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
target = ROOT/'dist/marking/2018/reference-text.json'
if target.exists() and json.loads(target.read_text()).get('completedQuestions') != [9,10,11,12]:
    raise SystemExit('Later batch exists; refuse overwrite')
R = dict(year=2018,verifiedAt='2026-12-03',scope='乙部第9–12題；首批4題12分；其餘第13–26題待整理',status='partial',sourceFormat='text-only',wordAvailable=False,completedQuestions=[9,10,11,12],pendingQuestions=list(range(13,27)),questions={},generalPrinciples=[])
general = ['本組考題答卷的錯別字不扣分；如錯別字過多或於關鍵處寫錯別字而影響文意者，視為文句不通處理。','文句不通而嚴重影響答案的準確度，可扣1分；行文稍欠通順而不影響文意者，不必扣分。','冗文與答案相矛盾，給0分；除正確答案外，尚列舉其他不相干冗文，而嚴重影響答案的準確度，扣1分；冗文若與答案相包容，不必扣分。','上述文句不通及冗餘答案，每道分題最多只扣1分；請以單橫線標示扣分文句。']
R['generalPrinciples']=general
def para(text,page=3,bold=False):
    return dict(kind='paragraph',text=text,bold=bold,sourceFile='mark2.pdf',sourcePage=page)
def question(n,lines,page=3):
    r=dict(group=2,blocks=[para(t,page) for t in lines],examples=[],originalPages=[],meetingPages=[],teacherPages=[],notes=[])
    R['questions'][f'dse2018-q{n}']=r
    return r
q=question(9,['9. 第一篇共有20個段落，假若把結構分成四個部分，試指出各部分由哪些段落組成。(4分)','答案：','第一部分：第1至7段','第二部分：第8至10段','第三部分：第11至12／13段','第四部分：第13／14至20段','評分原則：','每道分題答對給1分。','除上述區分外，下述分段也可以給分：','第一部分：第1至6段；第二部分：第7至任何段落；合共1分。'])
q['blocks'][-1]['bold']=True
notice='客觀題答案沿用已收錄的正式評卷參考搜尋索引：第10題D、第11題C。本輪未能重新下載該公開鏡像，不宣稱已核看其原頁；逐選項分析由編者撰寫。'
for n,key in [(10,'D'),(11,'C')]:
    q=question(n,[]);q['blocks']=[dict(kind='paragraph',text=f'第{n}題答案：{key}（2分）。',sourceFile='publicObjectiveKey',sourcePage=6),dict(kind='paragraph',text=notice,sourceFile='provenance-note',sourcePage=None)];q['objectiveAnswers']=[key]
q=question(12,['12. 「你」結婚當天，「他」趕火車北上出席婚禮，可是中途放棄，南下回家。「他」北上時的心情如何？(2分)為什麼他中途又再次決定不出席婚禮？(2分)','一般原則：']+general+['(i) 北上的心情','評分原則：','答案須能反映「他」心中焦急／盼望出席婚禮。','答案準確給2分；答案欠準確給1分。','答案多於一項，如其中一項錯誤，給0分。','答案多於一項，如沒有錯誤答案，選取高分的答案。'])
# General-principle paragraphs occur on PDF p2, rather than the question p3.
for b in q['blocks'][1:6]:b['sourcePage']=2
for t in ['12.(ii) 南下的原因','評分原則：','能就「他」（家翁）「中途再次決定不出席婚禮」的心理交代原因，最高給2分：','習慣孤獨：慣於獨自一人守著一成不變的生活，對即將面臨的熱鬧環境（親人）感到憂慮／畏懼／抗拒；','內心矛盾：雖然重視兒子的婚禮，但無法突破心裡的孤獨感，自覺與婚禮格格不入，於是決定回到原來的世界；','甘於寂寞：寧可獨自承受內心的寂寞，不打擾婚禮。','只就「他」（家翁）「中途再次決定不出席婚禮」的情節推敲原因，未有分析其內心感受，最高給1分：','顧及婚禮氣氛：與前妻同場／與前妻的不和，會令兒子／親友尷尬，破壞婚禮氣氛；','醒悟自身的處境：清醒過來，明白他人其實不希望自己出席婚禮。']:
    q['blocks'].append(para(t,4,bold=t.startswith(('能就','只就'))))
A=dict(year=2018,version='20261203-2018-answer-batch1',scope=R['scope'],source='第二組修訂版PDF第2–4頁；客觀題鍵沿用既有搜尋索引，分析為編者撰寫。',questions={})
def analysis(n,focus,answer):
    a=dict(focus=focus,answer=answer,examples={},shortAnswers=[],choices={});A['questions'][f'dse2018-q{n}']=a;return a
a=analysis(9,'按時序及敘事重心分四部分；兩種末段界線均接受。首兩部分另有合共1分的例外。','第一部分：第1至7段；第二部分：第8至10段；第三部分：第11至12段，第四部分：第13至20段。第三部分第11至13段、第四部分第14至20段亦接受。')
a['notices']=['第一部分1–6段、第二部分7至任何段落，兩欄合共只得1分。這是原稿特別接受的分法，不可當作每欄各1分。','初訪、婚禮當天、回顧往事及婚後相處依次轉換敘事重心。第13段承接回憶並引向後文，故原稿容許兩種界線；不要平均分配段數。']
# Objective explanations reuse the already reviewed original-option analysis.
data_path=ROOT/'dist/dse2018-data.js'
import subprocess
questions=json.loads(subprocess.check_output(['node','-e',"const fs=require('fs'),vm=require('vm'),c={window:{}};vm.createContext(c);for(const m of fs.readFileSync('index.html','utf8').matchAll(/src=\"dist\\/([^\"?]+)\\?/g)){if(m[1]==='self-study-core.js')break;if(!m[1].startsWith('vendor/'))vm.runInContext(fs.readFileSync('dist/'+m[1],'utf8'),c);}process.stdout.write(JSON.stringify(c.window.SelfStudyData.questions.filter(q=>q.year===2018)));"],cwd=ROOT))
for n in [10,11]:
    orig=next(q for q in questions if q['number']==n)
    a=analysis(n,'先核對材料在篇章中的作用，再判斷原選項。' if n==10 else '分清對比和反襯：婚宴熱鬧作陪襯，凸顯家翁孤寂，重點有主次。',orig['answerParts'][0]['answer'])
    a['choices']={'answer':{o['value']:o['reason'] for o in orig['optionAnalysis']}}
    a['notices']=[notice]
a=analysis(12,'分開北上心情及南下原因。(i)多答含錯誤答案整小題0分；(ii)心理原因最高2分，只從情節推敲最高1分。','(i) 焦急／盼望出席婚禮。\n(ii) 習慣孤獨，沒有勇氣面對熱鬧的環境；或內心矛盾，無法突破心裡的孤獨感；或寧願自己承受寂寞，也不打擾婚禮。')
a['notices']=['(i)「興奮期待」原表列0分，不能拆出「期待」便改給2分；多答沒有錯誤時取高分，有錯誤時給0分。','(ii) j例含「時間已經來不及」，原稿仍給1分，括註「遲到不準確，但不扣分」；l例只用怕遲到作原因則0分。須比較整體內容，不能見到「遲到」便一律扣分。']
def example(part,label,text,score,reason,comment='',numbered=True):
    seq=sum(e['part']==part for e in q['examples'])+1
    e=dict(id=f'mark2-q12-{part}-{seq}',index=f'{part}-{seq}',sourceIndex=label if numbered else seq,part=part,score=score,band=('滿分答案' if score==2 else '不完備答案' if score==1 else '錯誤答案')+f'（{score}分）',text=(label+'. ' if numbered else '')+text,comment=comment,sourceFile='mark2.pdf',sourcePage=3 if part=='i' else 4,kind='short',sourceNumbered=numbered)
    if part=='i' and score==0:e['band']='0分答案'
    if comment in ['氣氛','處境']:e['comment']='('+comment+')'
    elif label=='j':e['comment']='(處境)（「遲到」不準確，但不扣分。）'
    elif label=='l':e['comment']='';e['sourceStyle']='red-bold'
    q['examples'].append(e)
    a['shortAnswers'].append(dict(part=part,text=text,score=score,sourceId=e['id'],sourceIndex=e['sourceIndex'],sourceText=e['text'],sourceCategory=e['band'],sourceNote=(('原例 '+label+('；原修訂版以紅色粗體列示。' if label=='l' else '')) if numbered else '原表未編號；斜線連接可替代表述，保留原組別。'),sourceComment=e['comment'],analysis=reason,improve='先對準北上趕赴婚禮的急切或期盼；多答時逐項檢查，避免混入不符情境的情緒。' if part=='i' else '解釋孤獨、畏懼或內心矛盾如何促使他折返；只談婚禮氣氛或不受歡迎，未足滿分。'))
for text,score,reason in [
('焦急／心急／心急如焚／急切',2,'起早趕車、擔心誤點，直接反映急於出席兒子婚禮的心理，表述準確，原表2分。'),
('盼望／期待／冀盼／希冀',2,'雖然平日外冷，卻重視婚禮並急於趕到；準確說出盼望出席，原表2分。'),
('擔心／焦慮／忐忑不安／擔憂／害怕／迫切／急趕／趕急／緊張',1,'原表列為欠準確：與趕赴婚禮的緊張或急迫有關，卻未準確點明焦急或盼望，故只1分；近義不能自行升分。'),
('快樂／興奮／幸福／欣慰',0,'這些偏向喜悅或滿足，未切合北上趕車時的焦急、期盼，原表列0分。'),
('急躁／浮躁',0,'急躁、浮躁偏性情不耐煩或心神不定，與急切想出席婚禮的心情不同，原表0分。'),
('彷徨／惶恐',0,'兩詞偏徬徨失措或驚懼，未準確反映他北上盼赴婚禮的心情，原表0分。'),
('尷尬／孤獨／矛盾／在意／興奮期待',0,'不能把南下的落寞或折返時的矛盾移到北上；「在意」也未具體指出心情，「興奮期待」含不符的興奮，整組原列0分。')]:example('i','',text,score,reason,numbered=False)
rows=[
('a','習慣孤獨，沒有勇氣面對熱鬧的環境。',2,'說出長期孤獨導致畏懼熱鬧，解釋了為何在中途退縮，觸及心理原因，原2分。',''),
('b','內心矛盾，無法突破心裡的孤獨感。',2,'不只說孤獨，而指出想赴宴卻無法突破孤獨的內心拉扯，符合心理原因，原2分。',''),
('c','寧願自己承受內心寂寞，也不想破壞婚禮的氣氛。',2,'把不願打擾婚禮連到寧願獨自承受寂寞的心理選擇，超越只說氣氛，原2分。',''),
('d','不希望為兒子的婚禮帶來不愉快，獨自承受寂寞。',2,'既交代顧及婚禮，亦寫出獨自承受寂寞的心理，因而原列滿分2分。',''),
('e','他不想看到熱鬧場面，襯托出自己孤單。',2,'說明熱鬧會使他更感孤單，因而抗拒參與，已把感受連到放棄的原因，原2分。',''),
('f','明白兒子的感受，不想破壞婚禮的氣氛。',1,'只從不想破壞婚宴氣氛推敲情節，未分析孤獨、畏懼或矛盾的內心原因，原1分。','氣氛'),
('g','為人著想，想起自己出席可能令兒子尷尬。',1,'顧及兒子尷尬屬情節層面，仍未說明自身難以面對人群的心理，原1分。','氣氛'),
('h','他感覺到兒子其實並不想他出現。',1,'指出他認為不受兒子歡迎的處境，原稿容許1分；沒有進一步分析孤獨的內心，未足2分。','處境'),
('i','認為自己不會受歡迎，所以不出席。',1,'屬原稿接受的處境推敲，可得1分，但只說不受歡迎，未深入心理原因。','處境'),
('j','時間已經來不及出席婚禮，其他人也怕氣氛不好而不想他出席，他並不受重視。',1,'不受重視、不受歡迎的處境可得1分；開頭來不及出席並不準確，但原稿特註不扣分，不能據此把遲到當作正確原因。','處境；「遲到」不準確，但不扣分。'),
('k','因為孤單寂寞。',0,'只是重述題表已提供的南下心情，沒有交代孤獨如何令他中途放棄赴宴，原0分。',''),
('l','害怕因遲到破壞婚宴氣氛。',0,'把折返歸因於遲到，並非原文所示的孤獨心理或原稿接受的處境，原修訂紅字列0分。','原修訂版以紅色粗體列示。'),
('m','想起自己一事無成，不想看到曾經接濟自己的親友。',0,'一事無成、曾受親友接濟均不是本文提供的折返原因，加入無據背景，原0分。',''),
('n','出身農村，怕令兒子尷尬。',0,'把出身農村臆解為羞恥，缺少文本依據；不能只憑尷尬一詞套用1分氣氛類，原0分。',''),
('o','想到婚禮過後的落寞，且自己總是孤單，沒有兒子關心。',0,'推想婚後落寞及斷言沒有兒子關心，沒有解釋他面對當下熱鬧的抗拒，原0分。',''),
('p','兒子只顧與朋友飲酒而忽略了他。',0,'他並未出席婚禮，不能以已遭兒子在婚宴中忽略來解釋中途折返，情節錯誤，原0分。',''),
('q','婚禮的熱鬧讓他想起妻子離去的傷心回憶。',0,'把婚禮熱鬧與妻子離去的回憶建立因果，原文未有相應交代，屬無據推論，原0分。','')]
for row in rows:example('ii',*row)
q['blocks'].append(dict(kind='table',rows=[[{'text':t} for t in ['品第／分類','答案舉隅','說明']]],examples=q['examples'],sourceFile='mark2.pdf',sourcePage=3))
manifest=json.loads((ROOT/'docs/dse2018-source-manifest.json').read_text())
R['sources']=[manifest['files'][2],manifest['publicObjectiveKey']]
R['verification']={'nativeTextAndVisualPages':{'mark2.pdf':[2,3,4]},'objectiveKey':'Retained prior indexed-source provenance; mirror inaccessible this session.','excluded':'甲部、獨立樣本試卷、原頁圖片；第13–26題尚未整理。'}
assert len(q['examples'])==24
target.parent.mkdir(exist_ok=True,parents=True)
target.write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
for name,data,global_name in [('marking-reference',R,'ReadingCoachMarking2018'),('answer-analysis',A,'ReadingCoachAnswerAnalysis2018')]:
    (ROOT/f'dist/dse2018-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+global_name+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
