"""Add the final six answer pages and teaching notes without replacing earlier years."""
import json,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[1];f=ROOT/'dist/dse2019-answer-analysis.js';s=f.read_text();A=json.loads(s[s.index('const data=')+11:s.index(';if(typeof module')]);assert len(A['questions']) in [10,16]
R=json.loads((ROOT/'dist/marking/2019/reference-text.json').read_text());D=json.loads(subprocess.check_output(['node','-e',"const fs=require('fs'),vm=require('vm'),c={window:{}};vm.createContext(c);vm.runInContext(fs.readFileSync('dist/dse2019-classical-data.js','utf8'),c);console.log(JSON.stringify(c.window.COACH_DSE2019_CLASSICAL_DATA));"],cwd=ROOT,text=True))
def Q(n,focus,answer):
 a={'focus':focus,'answer':answer,'examples':{},'shortAnswers':[],'choices':{}};A['questions']['dse2019-q'+str(n)]=a;return a
a=Q(17,'兩小題各2分，合共4分。概念或表達欠準確1分；錯誤0分。混有錯誤答案全分題0分；每分題最多扣一個錯別字1分。','(i)是：這件事／此事。\n(ii)喻：明白／瞭解／理解／知曉／懂得。')
a['notices']=['原評卷參考題幹誤印6分；依原QAB及每小題2分，本題實際4分。來源誤植照錄，題目分值不隨誤植更動。']
reasons={'i-1':'這事、這件事準確指出代詞所指的事情，原2分；不能把它當現代判斷詞「是」。','i-2':'此事能準確解釋是的指示意思，原2分，與這件事屬相同接受方向。','i-3':'這樣或這個情況只概括狀態，指涉表達稍欠清晰，原不完備1分。','i-4':'決定、給、因此、那都未準確譯出這件事的指示義，原錯誤0分。','ii-1':'明白、瞭解、理解、知曉、懂得均合巷燕當時不明白而離開的文意，原2分。','ii-2':'單寫明、解、知的現代語意不夠完整清晰，原不完備1分，不能按近義自動升分。','ii-3':'清楚接近理解，但概念表述仍欠準確，原1分。','ii-4':'說話、回答把喻誤解為言說或回應，不是本句明白的意思，原0分。','ii-5':'理會、愉悅都不是本句理解的確切詞義，原列錯誤0分；不能因理會與瞭解字面相近便判同分。'}
for e in R['questions']['dse2019-q17']['examples']:
 a['shortAnswers'].append({'part':e['part'],'text':e['text'],'score':e['score'],'analysis':reasons[e['index']],'improve':'依本句詞性及文意選一個明確現代義，避免並列錯義；字形亦按本題錯別字規定評分。','sourceId':e['id'],'sourceText':e['text'],'sourceCategory':e['band'].split('（')[0],'sourceNote':'原表未編號；近義表述按原組照錄。'})
for n in [18,19]:
 q=next(q for q in D['questions'] if q['number']==n)
 a=Q(n,'分清兩隻鳥及說話者的判斷標準；病在此指處境的毛病，不是生理疾病。','B：生活困苦。' if n==18 else 'A：生活安穩。')
 for o in q['optionAnalysis']:a['choices'].setdefault(o['part'],{})[o['value']]=o['reason']
Q(20,'弄髒湯／食物、巷人生氣、趕走燕子各1分。羹不是容器或地方；須用自己的文句，冗文若破壞被逐因果扣1分。','燕子帶來的泥弄髒巷人的湯，巷人因此生氣，把燕子趕走。')
Q(21,'綜合愛憎相對、無待逍遙或自主獨立的寓意，並以兩鳥處境說明；只說生活自立未必達深層。原第7例是1分再扣1分，總分0分。','別人的愛也可能變成憎恨，依附外物的安穩並不可靠；如海鷗不把自身價值寄託他人愛憎，依本性生活，才能自主、不受外物拘束。')
Q(22,'任擇一思想，可論有或沒有相通；須同時準確理解《海鷗》及所選思想，再提出共同的比較原則。求諸己不只指生活自立，無用之用不等於把東西變成世俗有用。','例如與「君子求諸己」相通：君子的價值由修德、自我要求建立，不取決他人認同；海鷗亦依本性生活，自身價值不受人愛憎控制，兩者都重自我主宰。亦可比較「無用之用」突破世俗有用無用之分，與海鷗突破愛憎限制而逍遙的相通之處。')
A['questions']['dse2019-q21']['notices']=['第7例原前半獲1分，後半「得到愛亦要珍惜，不要自滿」理解錯誤，原扣1分，合計0分；保留行內兩個評分標記。']
A['questions']['dse2019-q22']['notices']=['第10、11例原例表題印「中品1分」，前文入品表卻列「下品1分」；兩處標籤照錄，示例實際分數均維持1分。','第1例「無用之大用」、第9例「老燕」為原例用字，保留原文，不據此改變題目所選思想及人物名稱。']
strengths={20:['完整交代弄髒湯、巷人生氣及被趕走三層。','有弄髒湯及引起巷人生氣的因果。','有弄髒湯、被趕走等本來相關的事件。','仍交代燕子被驅逐、因此想起海鷗的話。','準確指出燕子被趕出巷的結果。','有燕泥弄髒巷人物件的情節方向。','知道燕子做了事而招致後果的方向。','知道燕泥、食物及逐走有關連。'],21:['把可愛亦可憎說清，並比較兩鳥是否受愛憎所限。','以無待外物對照巷燕依人失所的風險。','有自食其力的概括及兩鳥依賴方式的對比。','指出依賴人類、被逐便無處容身的問題。','留意眼前安穩可能帶來將來風險。','嘗試從不求別人愛憎及不被驅逐理解故事。','前半有不受拘束及不要過度看重外在愛憎的方向。'],22:['從兩者均突破相對主義說相通，角度深入。','連結君子修德、不假外求與海鷗依本性而自主。','以樗樹免遭砍伐與海鷗不受外物束縛作具體比較。','以海鷗發揮本性、君子行仁反省說自我要求。','以不跟從世俗眼光、依事物本性判斷說相通。','提出君子修身立德與海鷗對自己要求的共同點。','用樗樹保全及海鷗不受拘束比較無用的大用。','能以世俗眼光無用而保全生命的角度嘗試比較。','同時說君子反省及海鷗凡事靠自己。','兩方都有靠自己、要求自己的基本表述。','嘗試以不同角度思考作為共同原則。','有嘗試連結自身能力與《海鷗》的生活方式。','有嘗試從世俗無用與有用的關係立論。','知道君子反省自身、小人責人的對比。']}
improve={20:'分清已經發生的事件與預測；用湯／食物、生氣、趕走交代因果，不添偷食或未發生的可能性。',21:'由事件推到自身價值及外在愛憎的關係，以兩鳥作依據；補充句也須與所提寓意一致。',22:'選定一思想，用同一原則比較兩方，解釋修德或突破外物限制的含義；不以一般自立或轉換用途替代。'}
for n in [20,21,22]:
 a=A['questions']['dse2019-q'+str(n)];old=D['samples']['dse2019-q'+str(n)]['answer']
 for i,(e,s) in enumerate(zip(R['questions']['dse2019-q'+str(n)]['examples'],old)):
  judgement=s['analysis']
  if n==21 and i==6:judgement='前半寓意尚準確但粗疏，原1分；後半得到愛要珍惜的冗文理解錯誤，扣1分，原1−1=0分，不是前半完全無可取。'
  a['examples'][e['index']]={'strength':strengths[n][i],'judgement':judgement,'improve':improve[n]}
A.update(version='2026-12-03-batch3',scope='乙部三篇第7–22題；16題63分；不含甲部指定篇章')
f.write_text("(function(root){'use strict';const data="+json.dumps(A,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root.ReadingCoachAnswerAnalysis2019=data;})(typeof window!=='undefined'?window:globalThis);\n")
print('All 16 answer pages complete; 77 long analyses and 55 short groups')
