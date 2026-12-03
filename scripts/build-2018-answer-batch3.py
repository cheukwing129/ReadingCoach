"""Add Q17–20, preserving prior batches and the objective-source limitation.

The native-text Q19 transcription is visually checked against group 2 pp12–16.
No independent scripts or source page images are included.
"""
import json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=json.loads((ROOT/'dist/marking/2018/reference-text.json').read_text())
assert R['completedQuestions'] in [list(range(9,17)),list(range(9,21))], 'Later batch exists; merge instead of overwriting'
S=json.loads((ROOT/'docs/marking/2018-batch3-transcription.json').read_text())
R['questions'].update(S['questions'])
R.update(completedQuestions=list(range(9,21)),pendingQuestions=list(range(21,27)),scope='乙部第一篇第9–20題；12題50分；第二篇第21–26題待整理',verifiedAt='2026-12-03')
R['verification']['nativeTextAndVisualPages']['mark2.pdf']=list(range(2,17))
R['verification']['excluded']='甲部、獨立樣本試卷、原頁圖片；第二篇第21–26題尚未整理。'
R['verification']['objectiveKey']='Retained prior indexed-source provenance; current Drive folder has no objective-key original. Public mirror and official briefing inaccessible in this session.'
raw=(ROOT/'dist/dse2018-answer-analysis.js').read_text();A=json.loads(raw.split('const data=',1)[1].split(';if(typeof module=',1)[0])
A.update(version='20261203-2018-answer-batch3',scope=R['scope'],source='第二組修訂版PDF第2–16頁及第三組修訂版PDF第2–10頁；客觀題鍵沿用既有搜尋索引，未聲稱本輪核看客觀題原頁；逐例分析為編者撰寫。')
def Q(n,focus,answer,notices):
 a=dict(focus=focus,answer=answer,examples={},shortAnswers=[],choices={},notices=notices);A['questions'][f'dse2018-q{n}']=a;return a
notice='客觀題答案沿用既有正式評卷參考搜尋索引；本輪檢視Drive年份資料夾及公開來源，仍未能取得客觀題答案原頁，不宣稱已重新核看原頁。逐選項分析為編者撰寫。'
# Read actual index-loaded original options and existing reviewed explanations.
code="""const fs=require('fs'),vm=require('vm'),c={window:{}};vm.createContext(c);for(const m of fs.readFileSync('index.html','utf8').matchAll(/src=\"dist\\/([^\"?]+)\\?/g)){if(m[1]==='self-study-core.js')break;if(!m[1].startsWith('vendor/'))vm.runInContext(fs.readFileSync('dist/'+m[1],'utf8'),c);}process.stdout.write(JSON.stringify(c.window.SelfStudyData.questions.filter(q=>q.year===2018)));"""
questions=json.loads(subprocess.check_output(['node','-e',code],cwd=ROOT))
for n,answer,focus,page in [
 (17,'(i)行為描寫；(ii)行為描寫；(iii)肖像描寫；(iv)心理描寫。','依整段引文的主要描寫內容辨識；出現「表情」不一定就是肖像，末句有「希冀」也不必改選心理。',10),
 (18,'(i)錯誤；(ii)正確。','第一人稱直接自述不等於全知；本題比較直接表達內心的作用，不是否定第二人稱也能呈現感受。',10),
 (20,'C：關懷讓人可承受人生的孤獨。','主題須統攝全篇，尤其後半的探訪、散步、表達在意與末段握手；不能只摘取孤獨宿命一句。',12)]:
 q=next(q for q in questions if q['number']==n)
 answers=[p['answer'] for p in q['answerParts']]
 r=dict(group='objective',blocks=[dict(kind='paragraph',text=f'第{n}題答案：'+answer,sourceFile='publicObjectiveKey',sourcePage=page),dict(kind='paragraph',text=notice,sourceFile='provenance-note',sourcePage=None)],examples=[],originalPages=[],meetingPages=[],teacherPages=[],notes=[notice],objectiveAnswers=answers)
 R['questions'][q['id']]=r
 a=Q(n,focus,answer,[notice])
 for p in q['answerParts']:
  a['choices'][p['key']]={o['value']:o['reason'] for o in q['optionAnalysis'] if o['part']==p['key']}
  assert set(a['choices'][p['key']])==set(c['value'] for c in p['choices'])
a=Q(19,'說出一個最主要理由，再用對應事例解釋如何形成孤獨：性情孤僻、不擅表達；或自尊受挫、不能承受人生目標失落。只談際遇或處境最高2分。','可從性情分析：他雖在意媳婦，卻不擅表達，初次見面仍只看電視，不作招呼，令人覺得他冷淡難以接近，自然難以建立親密關係。也可從人生目標失落分析：完成照顧弟妹的責任後，以創業證明能力卻失敗，反需弟弟照顧，自尊受挫，於是把自己封閉起來。',['本題不扣冗文分，須按理由、事例及闡述整體入品；但核心解釋與文意矛盾、沒有提出理由，仍可不入品。不能把第13題1−1的扣分方法移到本題。','只需一個具體對應的事例即可滿分，多例可質量互補；不是列越多往事就越高分。','原a例「木無表情」、e例「「他」早年他」、n例「家人都向自有自己的家庭」照錄。這些原稿字樣不代表推薦表述；原分及原評語保留。'])
rows='''a|以性情內斂、不擅表達作理由，具體描述初見只看電視、不打招呼。|從言行說明媳婦感到他拒人千里、難以接近，清楚連到人際疏離，原4分；一個具體對應的例子已足上品。
b|把想赴婚禮卻中途折返的矛盾，扣連沉默寡言及不知如何面對親人。|不只重述缺席，還解釋其表現令人覺得冷漠、不易親近，理由、事例及孤獨的因果清晰，原4分。
c|從散步時內心高興卻沉默，指出他不懂相處、不擅表達。|具體說明媳婦緊張不自在、想早回程，並連到難以交流感情，原4分；與第16題感受詞的精確評分屬不同要求。
d|由不招呼來客及單調獨居生活，概括性情孤僻、不擅社交。|不只列處境，還點明性情使他難與身邊人建立親密關係，事例與理由具體對應，原4分。
e|交代照顧弟妹後以創業證明能力，卻需弟妹接濟及自尊受挫。|具體說出無法承受失敗、失落消沉而把自己封閉，已將人生目標受挫連到孤獨，原4分，並非單寫事業失敗即可滿分。
f|不擅表達情感的理由準確，也有看電視、不打招呼的例子。|只說令媳婦詫異，未充分闡明難以接近或建立關係如何造成孤獨，原評闡述一般，3分；與a例比較可見因果說明的差別。
g|雖以事業失敗起句，後文仍指出自尊不能承受，具有性情層面的解釋。|原列3分，並非只談際遇；有相關事例，卻未說明自尊受挫後如何封閉自己、活在孤獨中，因果一環未展開。
h|個性內向、不懂相處的理由相關，兼舉婚禮、媳婦及事業等多件往事。|多例質量互補，原3分；各例與性情及孤獨的關係說得較一般，多列事件不能自動成4分。
i|指出不懂相處、不知表達感受，並略提初訪不理不睬。|事例簡略，沒有解釋冷淡表現怎樣令他難與人親近，原2分；比f例更欠展開。
j|有務農照顧弟妹、後來事業失敗而受幫助的相關經歷。|只從人生際遇和慚愧難過說明，未深入自尊或不能承受目標失落如何令他封閉自己，原2分，受處境分析上限限制。
k|具體列出家人離去、獨居農村、外賣便當及舊電視等處境。|原評事例具體、闡述清晰，但只有人生際遇和個人處境，未從性情或目標失落分析，仍只2分；文字詳盡不等於抓準高分方向。
l|不懂表達、不擅交際的理由準確，方向與本文相符。|完全沒有事例支持，原1分；不是理由正確便可取得大部分分數。
m|有個性內向的相關理由，也列出家人搬走、事業失敗及受接濟。|這些事例未具體表現內向或不擅交際，理由與事例不對應，原1分；不能把任何往事接到性格詞後便算證明。
n|知道家人各有生活、他獨自居住的處境，與孤單相關。|只從個人處境略舉事例，未分析性情或失去寄託如何形成孤獨，原1分；原稿重字照錄。
o|嘗試從交往和性格說明原因，表面上接近性情角度。|把不擅表達寫成不喜歡交往、令人難以捉摸，偏離他其實在意親人的文本，原0分；不能只因有性格詞便入品。
p|留意他沉思、彷彿活在回憶中的表現。|只以年老及回憶作主因，未按全文性情或人生目標的失落分析，原判理解偏差0分。
q|列照顧弟妹、不想麻煩別人及婚禮的相關經歷，嘗試歸納為人設想。|為人設想並非原文最主要孤獨理由，把難以表達及自尊受挫改寫成單純體諒他人，因果偏差，原0分。
r|列出犧牲學業、事業失敗、妻子離去及兒子成家，材料與本文相關。|只有事件清單，未明確提出或解釋孤獨的理由，原評沒有提出理由0分；不能把相關事件自動補成分析。
s|注意第17段列出多種孤獨的可能，嘗試摘取作答。|只抄心比天高、沉潛自求、眾叛親離等設問中的可能，沒有判斷哪項適用及解釋，原0分；原文有寫不等於作者已認定。
t|知道妻子離去和獨自生活與他的孤單處境有關。|把妻子離開改成死亡、承受喪妻之痛，曲解核心事實，原0分；這是整體理解錯誤，不是另行扣冗文分。'''
for line in rows.split('\n'):
 label,strength,judgement=line.split('|')
 a['examples']['answer-'+label]=dict(strength=strength,judgement=judgement,improve='先用性情或不能承受目標失落作主因，再選能證明這個主因的事例，說明如何使他封閉自己或難以建立親密關係；不只列人生遭遇。')
assert len(a['examples'])==len(R['questions']['dse2018-q19']['examples'])==20
assert sum(len(x['examples']) for x in A['questions'].values())==47
assert sum(len(x['shortAnswers']) for x in A['questions'].values())==51
(ROOT/'dist/marking/2018/reference-text.json').write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
for name,data,glob in [('marking-reference',R,'ReadingCoachMarking2018'),('answer-analysis',A,'ReadingCoachAnswerAnalysis2018')]:
 (ROOT/f'dist/dse2018-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+glob+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
