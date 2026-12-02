"""Complete 2019 non-prescribed reading Q17–22; visually verified group 4.
Q2 in this PDF is prescribed-text translation and is intentionally excluded.
"""
import json,pathlib,copy,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[1];R=json.loads((ROOT/'dist/marking/2019/reference-text.json').read_text())
assert R['completedQuestions'] in [list(range(7,17)),list(range(7,23))]
D=json.loads(subprocess.check_output(['node','-e',"const fs=require('fs'),vm=require('vm'),c={window:{}};vm.createContext(c);vm.runInContext(fs.readFileSync('dist/dse2019-classical-data.js','utf8'),c);console.log(JSON.stringify(c.window.COACH_DSE2019_CLASSICAL_DATA));"],cwd=ROOT,text=True))
def p(t,page,bold=False):return {'kind':'paragraph','text':t,'bold':bold,'sourceFile':'mark4.pdf','sourcePage':page}
def tab(rows,page):return {'kind':'table','rows':[[c if isinstance(c,dict) else {'text':c,'rowSpan':1,'colSpan':1} for c in row] for row in rows],'sourceFile':'mark4.pdf','sourcePage':page}
G=copy.deepcopy(R['questions']['dse2019-q11']['blocks'][1]);G.update(sourceFile='mark4.pdf',sourcePage=2);G['rows'][0][2]['text']='1. 本組除第2題和第17題外，錯別字不扣分；\n2. 如錯別字過多或於關鍵處寫錯別字而影響文意者，視為文句不通處理。'
def init(n):
 r={'group':4,'blocks':[],'examples':[],'originalPages':[],'meetingPages':[],'teacherPages':[],'notes':[]};R['questions']['dse2019-q'+str(n)]=r;return r
def P(r,page,text):r['blocks'] += [p(t,page) for t in text.strip().split('\n')]
def T(r,page,rows):r['blocks'].append(tab(rows,page))
def E(r,n,key,i,text,score,band,page,comment='',kind='long'):
 e={'id':f'mark4-q{n}-{key}-{i}','index':f'{key}-{i}','sourceIndex':i,'part':key,'score':score,'band':band,'text':text if kind=='short' else f'{i}. {text}','comment':comment or '原稿未另列評語；原分類及括註見例文。','sourceFile':'mark4.pdf','sourcePage':page,'kind':kind}
 if kind=='short':e['sourceNumbered']=False
 r['examples'].append(e)
r=init(17)
P(r,4,'''17. 試解釋以下文句中的粗體字，並把答案寫在橫線上。（6分）
評分原則：
每道分題答對給2分；概念欠準確、表達欠清晰的不完備答案給1分；錯誤答案給0分。
答案多於一個，如包含錯誤答案，給0分；不包含錯誤答案，則選取得分較高的答案。
每個錯別字扣1分，請以評卷符號○標示，每道分題最多只扣一個錯別字。''')
for key,items in {'i':[(1,'這（事）／這件事',2),(2,'此（事）',2),(3,'這樣／這個情況／這樣的情況',1),(4,'決定／給／因此／那',0)],'ii':[(1,'明白／瞭解／理解／知曉／懂得',2),(2,'明／解／知',1),(3,'清楚',1),(4,'說話／回答',0),(5,'理會／愉悅',0)]}.items():
 for i,text,score in items:E(r,17,key,i,text,score,['錯誤答案（0分）','不完備答案（1分）','正確答案（2分）'][score],4,kind='short')
r['notes']=['評卷參考第17題題幹印「6分」為原稿誤植，照錄於來源。原QAB第17題為4分，兩道分題各2分；本頁題目總分及分母按原QAB4分，不按誤植加成6分。','第四組另有甲部第2題語譯，屬本專案不收錄的指定篇章，未納入其準則及例答。一般原則中提及第2題的原文保留，並不表示本頁包含該題。','本題短答表沒有原印編號，sourceIndex只作資料定位；每組近義表述整組照錄，不拆成自行創作的例答。']
for n,key in [(18,'B'),(19,'A')]:
 r=init(n);r['objectiveAnswers']=[key];r['blocks']=[{'kind':'paragraph','text':f'第{n}題：{key}（2分）。依原客觀題答案核對。','bold':False,'sourceFile':'objective.pdf','sourcePage':1}]
r=init(20)
P(r,5,'''20. 巷燕因為哪一件事才想起海鷗的話？試以自己的文句略加說明。（3分）
評分原則：
文本依據：「巷人方食，燕泥污其羹，因怒而逐燕」因為這件事燕子才想起海鷗的說話。
參考答案：
燕子弄髒了巷人的湯（1分）；巷人遷怒（1分）燕子並把牠趕走（1分）。
「羹」可理解為「湯」、「食物」，而解作「東西」、「用具」、「容器」、「地方」則不給分。
摘錄原文不加解釋給0分。
錯別字不扣分。
冗文未有影響燕子被逐的因果關係，不扣分；反之扣1分。''')
for i,s in enumerate(D['samples']['dse2019-q20']['answer'],1):
 text=s['text'].replace('\n','')+('（冗文扣1分）' if i==3 else '')
 E(r,20,'answer',i,text,s['score'],{3:'滿分答案（3分）',2:'不完備答案（2分）',1:'不完備答案（1分）',0:'錯誤答案（0分）'}[s['score']],5)
r['notes']=['第3例「偷食」冗文破壞被逐的因果，原例2分；不把原得分拆成另造示例，也不因有弄髒湯、被逐便自動改分。']
r=init(21)
P(r,6,'''21. 這則故事有何寓意？試以自己的文句略加說明。（3分）
評分原則：
考生須準確理解文意，並綜合全文說明寓意。
先按對文本的理解分高下，再就其闡述給分。
理解準確：
愛憎相對：所有事物均是相對的，愛憎相對，福禍相依。
無待逍遙：無所待於外物，不受拘束故逍遙自在。
自主獨立：不依附他人，自我建立的價值不會因環境改變而失去。
理解尚可：
自食其力之可貴、被安穩蒙蔽之不智、寄人籬下之可憐……
理解欠準確：
居安思危、不應耽溺於物質生活……
理解錯誤：
中庸之道、安貧樂道、尊重他人、諷刺君主……
分三品評分：
上品：（3分）
對文章寓意的理解準確，具文本依據；闡述清晰。
中品：（2分）
對文章寓意的理解尚可，略具文本依據；闡述一般。
下品：（1分）
對文章寓意的理解欠準確；闡述粗疏。
不入品：（0分）
對文章寓意的理解錯誤，闡述混亂。''')
comments=['寓意準確\n闡述清晰','寓意準確\n闡述清晰','寓意尚可\n闡述一般','寓意欠準確\n闡述一般','寓意牽強\n闡述粗疏','寓意錯誤','寓意尚準確\n闡述粗疏\n冗文：理解錯誤']
for i,s in enumerate(D['samples']['dse2019-q21']['answer'],1):
 text=s['text'].replace('\n','').replace('能遊於野','能逍遙於野').replace('屋檐','屋蔭')
 if i==7:text=text.replace('不要將愛憎關係看得太重要。','不要將愛憎關係看得太重要。（1分）').replace('不要自滿。','不要自滿。（扣1分）')
 E(r,21,'answer',i,text,s['score'],{3:'上品（3分）',2:'中品（2分）',1:'下品（1分）',0:'不入品（0分）'}[s['score']],7,comments[i-1])
r['notes']=['第7例前半寓意原可1分，後半「得到愛亦要珍惜，不要自滿」原扣1分，最終0分；原行內1分與扣1分標記完整保留。','原第6例「沒有別被人」等用字照錄，不重寫考生句子。']
r=init(22)
P(r,8,'''22.《海鷗》一文寓意深遠，有論者指與孔子說「君子求諸己」或莊子「無用之用」的思想相通。試任擇其一，略述與本文是否有相通之處。（4分）
評分原則：
對《海鷗》一文的主旨理解正確：
所有事物均是相對的，沒有必然／愛憎是相對的，並非必然。
別人賦與的價值並不永久／自我建立的價值不會因環境改變而失去。
對「君子求諸己」或「無用之用」的理解正確：
「君子求諸己」：君子的價值是自我建立的／君子處世行事只會要求自己（不會要求別人）。
「不患無位，患所以立，不患莫己知，求為可知也。」《論語‧里仁》
「君子病無能焉，不病人之不己知也。」《論語‧衛靈公》
按《論語集解》注本節云：「君子責己，小人責人。」又《論語集釋》引《四書證義》云：「求諸己者，凡事祇求自盡，見得盡倫踐形皆己正常事務，不可不求，而窮通夭壽俟之於天，用舍毀譽聽之於人，於己無與也。」本節乃闡明君子修身處世之道。
「無用之用」：打破大用和小用（有用和無用）之區分，生命不為外物或相對的概念所規限，心靈方可超脫世俗的規限，逍遙自在。
（文本依據：「今子有大樹，患其無用，何不樹之於無何有之鄉，廣莫之野，彷徨乎無為其側，逍遙乎寢臥其下，不夭斤斧，物無害者，無所可用，安所困苦哉。」）
《莊子》郭象注云：「夫小大之物，苟失其極，則利害之理均；用得其所，則物皆逍遙也。」
王叔岷《莊子校詮》云：「莊子蓋以無用之樗，自喻其無用之言可以逍遙自得乎！明無待之義，則小用可以大用，即無用亦有用也。」
就選項提出個人看法：
有／沒有相通的地方。
提出比較的原則：自律（自我主宰）／世事是相對的……''')
P(r,9,'''評分方法：
先判別考生對文本的理解是否準確，再依考生論述的合理性及清晰飽滿程度決定品第。
對文本的理解：''')
T(r,9,[['「君子求諸己」','《海鷗》的對應','「無用之用」','《海鷗》的對應'],['君子的本質／價值由自我建立（以道德為本、自我反省等）→自我主宰','海鷗的價值由自我建立（不依靠別人，依乎本性生活）→自我主宰','破除世俗有用、無用的成見→突破相對主義','破除世俗愛憎的成見→突破相對主義'],['君子對自己有要求／依靠自己（不依靠別人）','海鷗對自己有要求／依靠自己（不依靠別人）','事物看似無用，實有大用／看似無用之物才可全生','以海鷗及燕子為例，說明事物看似無用，實有大用／看似無用之物才可全生']])
P(r,9,'''入品原則：
上品：（4分）
對《海鷗》一文主旨的理解準確；對「君子求諸己」或「無用之用」的理解準確；能合理解釋兩者有或沒有相通的原因；闡述清晰飽滿。
中品：（2-3分）
對《海鷗》一文主旨的理解大致準確；對「君子求諸己」或「無用之用」的理解大致準確；尚能解釋兩者有或沒有相通的原因；闡述一般。
下品：（1分）
對《海鷗》一文主旨的理解大致準確；對「君子求諸己」或「無用之用」的理解大致準確；尚能回應兩者有或沒有相通的原因；闡述粗疏。
不入品：（0分）
錯誤理解《海鷗》一文和「君子求諸己」或「無用之用」的意涵。''')
T(r,10,[['品第','《海鷗》主旨','「君子求諸己」／「無用之用」的意涵','闡述'],['上品（4分）','理解準確','理解準確','能合理解釋相通或不相通的原因；闡述清晰飽滿'],['中上品（3分）','理解大致準確','理解大致準確','尚能解釋相通或不相通的原因；闡述清晰'],['中下品（2分）','理解大致準確','理解大致準確','尚能解釋相通或不相通的原因；闡述一般'],['下品（1分）','理解大致準確','理解大致準確','尚能回應相通或不相通的原因；闡述粗疏'],['不入品（0分）','欠缺／理解錯誤','欠缺／理解錯誤','無效／沒有回應相通或不相通的原因；闡述混亂']])
comments=[
'對《海鷗》主旨理解準確；\n對「無用之用」的意涵理解準確；\n能合理解釋相通原因（突破相對主義），闡述清晰飽滿。',
'對《海鷗》主旨理解準確；\n對「君子求諸己」的意涵理解準確；\n能合理解釋相通原因（自我主宰）；\n闡述清晰飽滿。',
'對《海鷗》主旨理解準確；\n對「無用之用」的意涵理解準確；\n能合理解釋相通原因（突破外物束縛）；\n闡述清晰飽滿。',
'對《海鷗》主旨理解準確；\n對「君子求諸己」的意涵理解準確；\n能合理解釋相通原因（發揮本性／實踐理想）；\n闡述清晰飽滿。',
'對《海鷗》主旨理解準確；\n對「無用之用」的意涵理解準確；\n能合理解釋相通原因（突破世俗眼光）；\n闡述清晰。',
'對《海鷗》主旨理解大致準確；\n對「君子求諸己」的意涵理解準確；\n能提出相通原因（對自己要求）；\n闡述清晰。',
'對《海鷗》主旨理解大致準確；\n對「無用之用」的意涵理解大致準確；\n能提出相通原因（無用有大用）；\n闡述清晰。',
'對《海鷗》主旨理解大致準確；\n對「無用之用」的意涵理解大致準確；\n能提出相通原因（無用而有大用）；\n闡述一般。',
'對《海鷗》主旨理解大致準確；\n對「君子求諸己」的意涵理解準確；\n能提出相通原因（依靠自己）；\n闡述一般。',
'對《海鷗》主旨理解大致準確；\n對「君子求諸己」的意涵理解大致準確；\n能提出相通原因（依靠自己）；\n闡述粗疏。',
'對《海鷗》主旨理解模糊；\n對「無用之用」的意涵理解模糊；\n能提出相通原因（從不同方面思考）；\n闡述粗疏。',
'分述三篇內容；\n誤解「無用之用」；\n尚能提出相通原因（依靠自己）；\n闡述混亂。',
'對「無用之用」的詮釋錯誤；\n未有回應《海鷗》的主旨；\n未有提出相通原因。',
'對《海鷗》主旨分析無效；\n對「君子求諸己」的意涵理解大致準確；\n以反例作說明，未能證明相通原因，闡述粗疏。']
for i,s in enumerate(D['samples']['dse2019-q22']['answer'],1):
 text=s['text'].replace('\n','')
 if i==2:text=text.replace('自進之心','日進之心').replace('自己的德是否','自己的才德是否').replace('修善道德','修養道德').replace('不假外求。君子','不假外求。／君子')
 if i==4:text=text.replace('行言當合於仁','行言合於仁')
 if i==9:text=text.replace('不像巷燕般','不像老燕般')
 band={4:'上品（4分）',3:'中上品（3分）',2:'中下品（2分）',1:'中品（1分；原例表題）',0:'不入品（0分）'}[s['score']]
 E(r,22,'answer',i,text,s['score'],band,10 if i<=2 else 11 if i<=5 else 12 if i<=9 else 13,comments[i-1])
r['notes']=['原第1例「無用之大用」及第9例「老燕」照錄；不改成題目用語或人物名稱，教學分析另列。','原例表第10、11例的表題印「中品1分」，與前文入品表的「下品1分」標籤不一致；保留兩處原稱及實際1分，不自行改品第。','任擇其一，可論有或沒有相通；原14份示例均以相通方向作答，不自行創作其他分數示例。']
for n in [17,20,21,22]:
 r=R['questions']['dse2019-q'+str(n)];r['blocks']=[p('第四組一般原則（本題適用）：',2),G]+r['blocks'];r['blocks'].append({'kind':'table','rows':[[{'text':'品第／分類'},{'text':'答案舉隅'},{'text':'說明'}]],'examples':r['examples'],'sourceFile':'mark4.pdf','sourcePage':4 if n==17 else 5 if n==20 else 7 if n==21 else 10})
R.update(status='complete',scope='乙部三篇第7–22題；16題63分；不含甲部指定篇章',completedQuestions=list(range(7,23)),pendingQuestions=[])
R['generalPrinciples'][0]='第二、三組錯別字不扣分；第四組除第2題和第17題外不扣分。本站不收錄甲部第2題；第17題每道分題最多扣一個錯別字1分。錯別字過多或於關鍵處影響文意者，按文句不通處理。'
R['sources']=[s for s in R['sources'] if s['file']!='mark4.pdf']+[{'file':'mark4.pdf','fileId':'1rOWKyyEisE90dZSMuPV71Plo47bUJbsv','pdfPages':[2]+list(range(4,14)),'sha256':'8b89e00fdaf7841718917309837b16ecd415e361ce9cee731820217518d9fc17','excludedPages':{'3':'甲部指定篇章第2題，不收錄','4':'僅收錄下半頁第17題；上半頁第2題例答不收錄'}}]
R['verification'].update(completedQuestions=R['completedQuestions'],pendingQuestions=[],longExamples=77,shortExamples=55,scopeComplete=True)
(ROOT/'dist/marking/2019/reference-text.json').write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
(ROOT/'dist/dse2019-marking-reference.js').write_text("(function(root){'use strict';const data="+json.dumps(R,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root.ReadingCoachMarking2019=data;})(typeof window!=='undefined'?window:globalThis);\n")
print('2019 scope complete: 16 questions, 63 marks, 77 long examples, 55 short groups')
