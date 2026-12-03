"""Finish the 2018 answer-page collection using the available group 4 brief.

Completion means all year routes have answers and analysis, not that an
unavailable complete group 4 marking scheme has been audited.
"""
import json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=json.loads((ROOT/'dist/marking/2018/reference-text.json').read_text())
assert R['completedQuestions'] in [list(range(9,21)),list(range(9,27))], 'Unexpected scope; merge manually'
S=json.loads((ROOT/'docs/marking/2018-batch4-transcription.json').read_text())
R['questions'].update(S['questions'])
R.update(status='complete',completedQuestions=list(range(9,27)),pendingQuestions=[],scope='乙部兩篇第9–26題；18題70分；答案頁依現有評分參考及第四組簡本完成，不含甲部',verifiedAt='2026-12-03',sourceCompleteness='available-materials-only',coverageNotice='第9–26題答案頁已完成。文言依第四組簡本收錄，並非完整定稿；第26(ii)僅有兩份4分原例，未補造低分示例。白話文客觀鍵沿用既有索引，文言客觀鍵另以教師會議公開鏡像文字核對。')
if not any(s.get('fileId')==S['source']['fileId'] for s in R['sources']):R['sources'].append(S['source'])
mirror='https://www.scribd.com/document/553350842/CHI-BS-2018-1'
meeting=dict(file='teacher-meeting-public-text',publisher='香港考試及評核局2018教師會議卷一簡報（公開鏡像文字）',url=mirror,officialURL='https://www.hkeaa.edu.hk/DocLibrary/HKDSE/Subject_Information/chi_lang/CHI-BS-2018-1.pdf',verifiedAt='2026-12-03',pages=[144,145,146],retrieval='本輪重新開啟公開鏡像可讀文字，逐題確認24 C、25錯誤／正確、26(i)否／是；未取得官方PDF及其頁面圖。')
if not any(s.get('file')==meeting['file'] for s in R['sources']):R['sources'].append(meeting)
R['verification'].update(excluded='甲部、獨立樣本試卷、原頁圖片；第四組完整定稿及未提供的低分示例不作已收錄聲稱。',group4=dict(format='brief-docx',renderedPages=[1,2,3],sha256=S['source']['sha256'],sourceCompleteness='brief-only',questions=[21,22,23,26]),classicalObjectiveKey=meeting,coverageLimitations=['第四組只有簡本，不表示完整定稿全部原例已齊。','第26(ii)只收兩份4分原例，沒有原稿支持的0–3分示例。','白話文客觀鍵仍沿用既有索引；文言客觀鍵本輪核對公開鏡像文字，並非官方PDF圖像。'])
raw=(ROOT/'dist/dse2018-answer-analysis.js').read_text();A=json.loads(raw.split('const data=',1)[1].split(';if(typeof module=',1)[0])
A.update(version='20261203-2018-answer-batch4',scope=R['scope'],source='白話文第二、三組修訂版；文言第四組簡本及教師會議公開鏡像文字。逐例分析為編者撰寫；未把缺少的完整定稿或低分原例當作已收錄。')
def Q(n,focus,answer,notices):
 a=dict(focus=focus,answer=answer,examples={},shortAnswers=[],choices={},notices=notices);A['questions'][f'dse2018-q{n}']=a;return a
brief='本題書面參考依第四組簡本收錄；原例以外未有原稿支持的分數示例不另行仿作。'
a=Q(21,'語譯須保留利人、眾人及少有三層意思。滿分3分；下列不完備例的2／1分按原扣分由3分換算，並非原稿另印的總分。','有利於眾人的情況很少。',['簡本首條寫「利」和「鮮」錯譯或漏譯0分，下一條又列一個關鍵字詞錯譯扣1分；合讀為兩項皆錯／漏才全題0分，不把任一字詞欠準確一律判0分。','「鮮」的原對照中「少」是共用中心詞：很少、非常少、十分少、甚少、極少、較少；不能只譯「很」或「非常」。','原例「有利於大眾的事不多」被判「者」「鮮」不準確扣2分，仍照原括註收錄，不據近義詞自行改分。未知語譯須整句評閱，不以關鍵詞命中自動算分。',brief])
reasons21={
1:'利於眾人、表示情況或地方的者，以及很少三層意思俱全，簡本列滿分；依本題滿分換算3分。',
2:'以「很少有利於眾人」調整現代語序，保留有利對象及少有之意，簡本列滿分，換算3分。',
3:'把「於眾人有利的」作主語，再指出很少，文意完整，簡本列滿分，換算3分。',
4:'明確以情況承接者，並用罕有表達鮮的少有義，簡本列滿分，換算3分。',
5:'將利譯成帶來好處，對象是人們，並保留很少，簡本列滿分，換算3分；不須逐字照搬文言語序。',
6:'以有利於人們的承接文意，再說很少，簡本列滿分，依本題換算3分。',
7:'原括註判文句不通，扣1分，故由3分換算2分；保留原判，不因單見鮮少、有好處便判滿分。',
8:'把者實指為做到利人的「人」，改變原句泛指有利情況的意思；原註者不準確扣1分，換算2分。',
9:'原括註將「人」這部分判不準確，扣1分，換算2分。原例對者與人的標記不完全一致，照錄而不自行替原稿改標；語譯宜寫有利的情況，避免把者機械譯作人。',
10:'雖大致有有利及不多的方向，原簡本明標者、鮮兩處不準確扣2分，換算1分；不能據現代語近義自行升分。',
11:'把利作去便利他人的動作，又把者實指作人，原括註利、者兩處不準確扣2分，換算1分。'}
def shorts(n,reasons,improve):
 a=A['questions'][f'dse2018-q{n}']
 for e in R['questions'][f'dse2018-q{n}']['examples']:
  text=e['text'].split('. ',1)[1] if e.get('sourceNumbered') else e['text']
  a['shortAnswers'].append(dict(part=e['part'],text=text,score=e['score'],sourceId=e['id'],sourceIndex=e['sourceIndex'],sourceText=e['text'],sourceCategory=e['band'],sourceComment=e['comment'],sourceNote=e.get('scoreMethod') or ('原例 '+str(e['sourceIndex']) if e.get('sourceNumbered') else '原簡本未編號；保留原表述組別。'),analysis=reasons[e['index']],improve=improve))
shorts(21,{f'answer-{k}':v for k,v in reasons21.items()},'先判斷利、於人及鮮的關係，再組成通順語體文；者依語境處理，避免直接譯成人。按原扣分與整句意思評閱，不只逐字對詞。')
a=Q(22,'題問不相信命運者的理據：得失在自身，以及智求便可得，兩點各1分。這是被述者的看法，與作者的批評須分清。','能否得到富貴取決於個人自身，以智慧追求便可得到，不追求便得不到。',['簡本只列三組2分表述，未列1分或0分原例；「摘錄原文不解釋0分」是評分規則，沒有另作一份虛構0分答卷。',brief])
shorts(22,{'answer-A':'以自身能力交代得失關鍵，又說懂得以智慧追求便得到，兩個理據齊備，各1分，原滿分2分。','answer-B':'指出靠個人才幹，又以不求便沒有說明智求與得失的關係；不以命運作解釋，原2分。','answer-C':'原組保留個人／自身及求得／不求不得兩組替代表述，任一合適配搭均完整交代兩點，原2分。'},'先辨認這是誰的立場，分別寫自身條件和追求與得失的關係；用自己的話說明，不只抄錄文言原句。')
a=Q(23,'分清三個指定欄位：共同評價1分、不信命者為求目的不擇手段的理由2分、信命者不耕而望收成的例子2分。','(i)兩種看法都會導人於不善。\n(ii)不相信命運、因果報應的人，可能為求目的不擇手段。\n(iii)相信命定而不再耕種，卻期望收成。',['(ii)須說反對不相信命運這種看法的理由；不要把相信命運者怠懶的理由移填過來。','(iii)「不再耕種，等待上天眷顧，人也變得貪心」原列1分，因最後一句冗文扣1分；原有2分後扣至1分，不能再扣一次。',brief])
shorts(23,{
'i-full-A':'能共同概括兩種看法都導人於不善或惡，原列1分滿分；斜線表示原簡本提供的替代表述。',
'i-full-B':'直接指出兩種看法都不對或不好，符合作者對兩說同樣不取的態度，原1分。',
'ii-full-A':'同時交代追求財富的目的與投機取巧的不當方法，回應不信命之說的問題，原2分。',
'ii-full-B':'把為求成功與不守法紀連成因果，具體說明不擇手段的後果，原2分。',
'ii-full-C':'不相信因果會使人為目的不擇手段或行詭詐，目的、手段及理由關係清楚，原2分。',
'ii-partial-A':'只說變貪心，沒有交代為求財富會怎樣投機取巧、不擇手段，原不完備1分。',
'ii-partial-B':'只說不相信因果報應，沒有說這種想法如何導致為求目的而作惡，欠後果分析，原1分。',
'ii-partial-C':'不道德或奸詐的負面方向相關，但仍未交代為求目的所採取的方法，原1分。',
'iii-full-A':'守株待兔而變懶惰，表明只待命運、不實際耕作的問題，原簡本列滿分2分，照錄其表述。',
'iii-full-B':'寫出放棄耕種而等待上天眷顧，事例具體對應相信一切命定所致的怠懶，原2分。',
'iii-full-C':'以不耕種卻祈望收成，準確說明依賴命運而不勞作的例子，原2分。',
'iii-partial-A':'能說出不勞而獲的方向，但未連到題中耕種例子，原括註說明與耕種無關，故1分。',
'iii-partial-B':'不再耕種、等待眷顧本可2分，卻加入人變貪心的冗文，原扣1分後為1分；須按最後分數收錄。'},'逐欄核對信命與不信命的對象，評價、理由及例子須互相配合；寫具體因果或耕作例子，避免只用負面形容詞和無關補充。')
code="""const fs=require('fs'),vm=require('vm'),c={window:{}};vm.createContext(c);for(const m of fs.readFileSync('index.html','utf8').matchAll(/src=\"dist\\/([^\"?]+)\\?/g)){if(m[1]==='self-study-core.js')break;if(!m[1].startsWith('vendor/'))vm.runInContext(fs.readFileSync('dist/'+m[1],'utf8'),c);}process.stdout.write(JSON.stringify(c.window.SelfStudyData.questions.filter(q=>q.year===2018)));"""
questions=json.loads(subprocess.check_output(['node','-e',code],cwd=ROOT))
objectiveNotice='客觀答案本輪以考評局2018教師會議公開鏡像文字第144–146頁核對；未取得官方PDF頁面圖。選項解說為編者分析，與第四組簡本分開標示。'
for n,answer,focus,page in [(24,'C：只要按照道義行事，不必計較命運。','主旨以道義、利人作處世標準，並非透過智慧或德行改變命運，也非只隨個人喜好。',144),(25,'(i)錯誤；(ii)正確。','分清孫叔敖為免他人受害的行事動機，以及母親相信善人得福的觀點。',145),(26,'(i)①否；②是。\n(ii)應肯定孫叔敖為了避免他人受害而殺埋兩頭蛇的行為：其動機利人，合乎道義，不以個人得失或命運有無作唯一標準。','「道」指道義，不能望文生義當作順應自然；以動機、利人後果及《命解》立場評價。',146)]:
 q=next(q for q in questions if q['number']==n)
 if n!=26:
  R['questions'][q['id']]=dict(group='objective',blocks=[],examples=[],originalPages=[],meetingPages=[],teacherPages=[],notes=[],sourceLabel='教師會議客觀答案與來源記錄',referenceHeading='客觀答案與來源記錄',sourceCompleteness='meeting-mirror-text')
 r=R['questions'][q['id']];r['objectiveAnswers']=[p['answer'] for p in q['answerParts'] if p['kind']=='choice']
 r['blocks'].insert(0,dict(kind='paragraph',text=f'第{n}題客觀答案：'+('；'.join(r['objectiveAnswers']))+'。',sourceFile='teacher-meeting-public-text',sourcePage=page))
 r['blocks'].insert(1,dict(kind='paragraph',text=objectiveNotice,sourceFile='provenance-note',sourcePage=None))
 a=Q(n,focus,answer,[objectiveNotice]+([brief,'第四組簡本第26(ii)只列兩份4分原例，沒有0–3分原例；沒有自行仿作低分答案或給出虛構原分。'] if n==26 else []))
 for p in q['answerParts']:
  if p['kind']=='choice':a['choices'][p['key']]={o['value']:o['reason'] for o in q['optionAnalysis'] if o['part']==p['key']}
 if n==24:a['choices']['answer']['A']='以智求是開篇不信命者的看法；作者反對的是為求目的不擇手段，並未以智慧可以改變命運作主旨，故不能選A。'
 if n==26:
  for label,strength,judgement in [('A','先指出不必計較命運，再承認孫叔敖信命卻沒有消極等候，重點轉到為眾人殺蛇。','準確理解信命與行動動機的區別，清楚連到私己少、利天下多及合乎道德，原滿分4分；不能只因相信命運便否定行為。'),('B','用道義、利世人解釋原則，再以埋蛇避免他人受害支持肯定的評價。','動機及利人後果分析清楚，原評大致掌握主旨、闡述清晰飽滿，仍列4分；原句重複與「傳說又看見」等字樣照錄，不等於推薦其行文。')]:
   a['examples']['ii-'+label]=dict(strength=strength,judgement=judgement,improve='先界定道義與利人原則，再引用害怕別人再見蛇的行事動機，說明行為如何合乎原則；不把母親的報福論或自己的改命願望移作孫叔敖動機。')
assert [len(R['questions'][f'dse2018-q{n}']['examples']) for n in [21,22,23,26]]==[11,3,13,2]
assert sum(len(q['examples']) for q in R['questions'].values())==127
assert sum(len(q['examples']) for q in A['questions'].values())==49
assert sum(len(q['shortAnswers']) for q in A['questions'].values())==78
(ROOT/'dist/marking/2018/reference-text.json').write_text(json.dumps(R,ensure_ascii=False,indent=2)+'\n')
for name,data,glob in [('marking-reference',R,'ReadingCoachMarking2018'),('answer-analysis',A,'ReadingCoachAnswerAnalysis2018')]:
 (ROOT/f'dist/dse2018-{name}.js').write_text("(function(root){'use strict';const data="+json.dumps(data,ensure_ascii=False,separators=(',',':'))+";if(typeof module==='object'&&module.exports)module.exports=data;else root."+glob+"=data;})(typeof window!=='undefined'?window:globalThis);\n")
