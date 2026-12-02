const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto');
const R=require('../dist/dse2020-marking-reference.js'),X=require('../dist/exam-export.js'),root=path.resolve(__dirname,'..'),c={window:{}};
for(const f of ['dse2020-data.js','dse2020-classical-data.js'])vm.runInNewContext(fs.readFileSync(path.join(root,'dist',f),'utf8'),c);
const qs=JSON.parse(JSON.stringify([...c.window.COACH_DSE2020_DATA.questions,...c.window.COACH_DSE2020_CLASSICAL_DATA.questions])),q=n=>qs.find(q=>q.number===n),norm=s=>String(s||'').replace(/[\uE000-\uF8FF]/g,'•').replace(/\s/g,'');
test('2020 Q8 retains both sets of nine source examples, segmentation alternatives and inline point annotations',()=>{
 assert.deepEqual(Object.keys(R.questions),[8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23].map(n=>'dse2020-q'+n));const r=R.questions['dse2020-q8'];assert.equal(r.examples.length,38);
 assert.deepEqual(r.examples.filter(e=>e.part==='iv'&&!e.sourceCollection).map(e=>e.score),[3,3,3,2,2,2,2,0,0]);assert.deepEqual(r.examples.filter(e=>e.part==='v'&&!e.sourceCollection).map(e=>e.score),[3,3,3,3,2,2,2,1,0]);
 const s=norm(X.completeReferenceHTML(q(8)));for(const t of ['第1至2段','第3至7╱8段','第8╱9至12段','若第8.(i)題答案錯誤或未有作答，仍須評改本分題','傷感(-1)','報夢的目的(1)而感到迷茫(0)','原h例1-1=0'])assert.ok(s.includes(t),t);
 assert.deepEqual(r.examples.find(e=>e.index==='iv-g').sourceUnderlines,['引入下文，回想寡言的父親掛念大陸老家。']);assert.equal(q(8).marks,9);
});
test('2020 Q10 preserves the cross-page e example, all ten scores and independent Q9 scoring',()=>{
 const original=R.questions['dse2020-q10'],r={...original,examples:original.examples.filter(e=>!e.sourceCollection)};assert.deepEqual(r.examples.map(e=>e.sourceIndex),'abcdefghij'.split(''));assert.deepEqual(r.examples.map(e=>e.score),[4,4,3,2,1,2,1,0,0,0]);
 const e=r.examples.find(e=>e.sourceIndex==='e');assert.deepEqual(e.sourcePages,[5,6]);assert.match(norm(e.text),/父親一向沉默寡言，也沒有任何交代/);assert.match(norm(e.text),/相聚的時光\(1\)/);
 const s=norm(X.completeReferenceHTML(q(10)));for(const t of ['若第9.(ii)題答案錯誤或未有作答，仍須評改本題','嚴厲可怕(不準確)','未見無法彌補之意'])assert.ok(s.includes(t),t);
 assert.deepEqual(R.questions['dse2020-q9'].objectiveAnswers,q(9).answerParts.map(p=>p.answer));assert.equal([8,9,10].reduce((sum,n)=>sum+q(n).marks,0),17);
});
test('2020 every paragraph, original example, annotation and source classification appears without duplicate example cards',()=>{
 for(const [id,r]of Object.entries(R.questions)){
 const html=X.completeReferenceHTML({id}),plain=html.replace(/<[^>]+>/g,'').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'");
 const ids=[...html.matchAll(/data-source-example="([^"]+)"/g)].map(m=>m[1]);assert.equal(ids.length,r.examples.length);assert.equal(new Set(ids).size,ids.length);
 for(const b of r.blocks){const ts=b.kind==='paragraph'?[b.text]:b.examples?b.examples.flatMap(e=>[e.text,e.comment,e.band]):b.rows.flatMap(row=>row.map(c=>c.text));for(const t of ts)assert.ok(norm(plain).includes(norm(t)),id+' '+t.slice(0,30));}assert.doesNotMatch(html,/<img/);
 }
});
test('2020 all primary references are present while independent supplements remain pending',()=>{
 assert.equal(X.hasReference(qs),true);assert.equal(X.fullReferenceAvailable(qs),true);assert.equal(X.fullReferenceAvailable(qs.filter(q=>q.number<=23)),true);assert.equal(X.referenceDownloads(qs),'');assert.equal(X.hasReferenceImages(qs),false);assert.ok(X.completeReferenceHTML(q(21)));
 const html=X.answerKeyHTML({teacher:true,questions:qs,total:63,scope:{kind:'year'}});assert.match(html,/第8、9、10、11、12、13、14、15、16、17、18、19、20、21、22、23題已核對/);assert.doesNotMatch(html,/仍使用原有學習參考/);assert.match(html,/獨立核卷樣本及補充資料仍待收錄/);assert.match(html,/Word 排版稍後統一處理/);
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2020-complete-reference-audit.json')));assert.deepEqual(a.completedQuestions,[8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23]);assert.equal(a.verification.sourceTextLayer,true);assert.equal(a.coverage.length,29);assert.ok(a.coverage.every(p=>p.bodyCJKMultisetMatches));assert.equal(a.verification.numberedLongExamples,214);assert.equal(a.images,0);assert.ok(a.coverage.find(p=>p.page===6).yMax<400);
 const hash=crypto.createHash('sha256').update(fs.readFileSync(path.join(root,a.transcript.path))).digest('hex');assert.equal(hash,a.transcript.sha256);assert.equal(fs.readdirSync(path.join(root,'dist/marking/2020')).some(f=>/\.(webp|png|jpg|docx)$/.test(f)),false);
 for(const f of ['index.html','dist/index.html']){const s=fs.readFileSync(path.join(root,f),'utf8');assert.ok(s.indexOf('dse2020-marking-reference.js')<s.indexOf('exam-export.js'));assert.match(s,/exam-export\.js\?v=20261202-2020-reference-batch16/);}
});

test('2020 Q11 retains both comparison dimensions, all 17 original examples and cross-page notes',()=>{
 const r=R.questions['dse2020-q11'],s=norm(X.completeReferenceHTML(q(11)));
 assert.deepEqual(r.objectiveAnswers,q(11).answerParts.filter(p=>p.kind==='choice').map(p=>p.answer));assert.equal(q(11).marks,6);
 assert.deepEqual(r.examples.filter(e=>e.part==='ii-1').map(e=>e.score),[2,2,2,2,1,1,1,0,0,0]);assert.deepEqual(r.examples.filter(e=>e.part==='ii-2').map(e=>e.score),[2,2,1,1,0,0,0]);
 assert.deepEqual(r.examples.find(e=>e.index==='ii-2-d').sourcePages,[4,5]);assert.deepEqual(r.examples.find(e=>e.index==='ii-2-f').sourcePages,[4,5]);
 assert.match(norm(r.examples.find(e=>e.index==='ii-2-d').text),/只對舉出父親和作者「疼」的感覺難受/);assert.match(norm(r.examples.find(e=>e.index==='ii-2-f').text),/重點全不對應/);
 for(const t of ['僅指出父親╱作者「疼」的原因，全題不給分','原因不準確╱錯誤，仍可給分','思念(母親╱家鄉)及不能','離世及永遠不能','感覺歷久仍在','感覺難受','本組除第18題外，錯別字不扣分'])assert.ok(s.includes(t),t);
 const ctx=r.blocks.find(b=>b.kind==='table'&&b.rows[0][0].text==='人物');assert.equal(ctx.rows.length,3);assert.equal(ctx.rows[1][0].text,'父親');assert.equal(ctx.rows[2][0].text,'作者');assert.equal(ctx.sourceContinuationPage,4);
 assert.ok(r.examples.find(e=>e.index==='ii-2-b').sourceUnderlines.includes('無法喘氣'));assert.ok(!r.blocks.some(b=>b.kind==='paragraph'&&/^12\./.test(b.text.trim())));
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2020-complete-reference-audit.json')));assert.deepEqual(a.pendingQuestions,[]);assert.ok(a.coverage.find(p=>p.file==='final3.pdf'&&p.page===5).yMax<200);
});

test('2020 Q12 keeps all 13 source examples and distinct inaccurate versus incorrect feeling rules',()=>{
 const r=R.questions['dse2020-q12'],s=norm(X.completeReferenceHTML(q(12)));
 assert.deepEqual(r.examples.filter(e=>e.part==='i').map(e=>e.score),[2,1,1,0,0,0]);assert.deepEqual(r.examples.filter(e=>e.part==='ii').map(e=>e.score),[2,2,1,1,1,0,0]);assert.equal(q(12).marks,4);
 assert.deepEqual(r.examples.filter(e=>e.part==='i').map(e=>e.sourceIndex),'abcdef'.split(''));assert.deepEqual(r.examples.filter(e=>e.part==='ii').map(e=>e.sourceIndex),'abcdefg'.split(''));
 for(const t of ['感受錯誤或欠缺，全題不給分','作者的回應不準確，感受可給分','作者的回應錯誤，感受不給分','事件不準確，感受可給分','事件錯誤，感受不給分','如包含錯誤答案，給0分','不包含錯誤答案，則選取得分較高的答案','後悔-不準確，無奈-正確','悔疚(1)','事件正確，但感受錯誤'])assert.ok(s.includes(t),t);
 assert.equal(r.examples.find(e=>e.index==='ii-a').score,2);assert.equal(r.examples.find(e=>e.index==='ii-e').score,1);assert.equal(r.examples.find(e=>e.index==='ii-f').score,0);
 assert.ok(!r.blocks.some(b=>b.kind==='paragraph'&&/^(11|18)\./.test(b.text.trim())));const table=r.blocks.find(b=>b.kind==='table');assert.equal(table.rows.length,3);assert.equal(table.sourceContinuationPage,6);
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2020-complete-reference-audit.json')));const regions=a.coverage.filter(c=>c.batch===3);assert.equal(regions.length,2);assert.ok(regions.find(c=>c.page===5).yMin>100);assert.ok(regions.find(c=>c.page===6).yMax<200);assert.ok(regions.every(c=>c.bodyCJKMultisetMatches));
});

test('2020 Q13 retains all ten source examples and 20-character partial-review rule, and Q14–15 objective keys',()=>{
 const original=R.questions['dse2020-q13'],r={...original,examples:original.examples.filter(e=>!e.sourceCollection)},s=norm(X.completeReferenceHTML(q(13)));
 assert.deepEqual(r.examples.map(e=>e.sourceIndex),'abcdefghij'.split(''));assert.deepEqual(r.examples.map(e=>e.score),[2,2,2,1,1,1,0,0,0,0]);
 for(const t of ['答案不得多於20字（包括標點符號），多出的文字無須評閱','因親友反對(0)','因故鄉親友反應冷淡(0)','欠「歸葬」之意','骨灰也不能回到老家','不是整題一律0分'])assert.ok(s.includes(t),t);
 const grid=r.blocks.find(b=>b.kind==='table'&&b.rows[0][0].text==='一生寫照');assert.equal(grid.rows.length,3);assert.equal(grid.rows[0].length,2);assert.equal(grid.answerGridCells,20);assert.equal(grid.answerLimitIncludesPunctuation,true);assert.ok(grid.sourceGridRows.length>=4);
 assert.equal(r.examples.find(e=>e.sourceIndex==='f').score,1);assert.equal(r.examples.find(e=>e.sourceIndex==='h').score,0);
 assert.deepEqual(R.questions['dse2020-q14'].objectiveAnswers,q(14).answerParts.map(p=>p.answer));assert.equal(R.questions['dse2020-q15'].objectiveAnswer,q(15).answerParts[0].answer);assert.equal([13,14,15].reduce((sum,n)=>sum+q(n).marks,0),8);
 assert.ok(!r.blocks.some(b=>b.kind==='paragraph'&&/^10\./.test(b.text.trim())));const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2020-complete-reference-audit.json')));const c=a.coverage.filter(c=>c.batch===4);assert.equal(c.length,1);assert.ok(c[0].yMin>300);assert.equal(c[0].bodyCJKMultisetMatches,true);
});


test('2020 Q16 preserves 14 full examples with original grades, complete comments, cross-page n and special redundancy rule',()=>{
 const original=R.questions['dse2020-q16'],r={...original,examples:original.examples.filter(e=>!e.sourceCollection)},s=norm(X.completeReferenceHTML(q(16)));
 assert.equal(q(16).marks,4);assert.deepEqual(r.examples.map(e=>e.sourceIndex),'abcdefghijklmn'.split(''));assert.deepEqual(r.examples.map(e=>e.score),[4,4,4,4,3,3,2,2,2,1,1,1,0,0]);
 assert.ok(r.examples.every(e=>e.comment.startsWith('- 主題')));assert.deepEqual(r.examples.find(e=>e.sourceIndex==='n').sourcePages,[9,10]);
 for(const t of ['本題冗餘而不矛盾之答案不扣分','錯誤理解主題，則全題0分','用母親襯托對父親的愧疚之情','主題準確：珍惜眼前人','關係模糊：學會珍惜母親','主題錯誤：鄉愁','表現父母傷感命運的雷同','而母親同長輩皆是此類離鄉的人，沒有偏離主題'])assert.ok(s.includes(t),t);
 const n=r.examples.find(e=>e.sourceIndex==='n');assert.equal(n.score,0);assert.match(norm(n.text),/尚未解嚴年代游子的悲衰與無奈/);assert.equal(norm(n.comment),'-主題錯誤：鄉愁。');
 const rubric=r.blocks.find(b=>b.kind==='table');assert.equal(rubric.rows.length,6);assert.equal(rubric.rows[1][1].rowSpan,2);assert.equal(rubric.rows[5][1].colSpan,3);
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2020-complete-reference-audit.json')));const regions=a.coverage.filter(c=>c.batch===5);assert.deepEqual(regions.map(c=>c.page),[7,8,9,10]);assert.ok(regions.every(c=>c.bodyCJKMultisetMatches));
 assert.equal(qs.filter(q=>R.completedQuestions.includes(q.number)).reduce((s,q)=>s+q.marks,0),63);
});


test('2020 Q17 preserves both objective keys, all 24 grades, contrasting accepted directions and cross-page answer/comment',()=>{
 const original=R.questions['dse2020-q17'],r={...original,examples:original.examples.filter(e=>!e.sourceCollection)},s=norm(X.completeReferenceHTML(q(17))),example=k=>r.examples.find(e=>e.sourceIndex===k);
 assert.equal(q(17).marks,6);assert.deepEqual(r.objectiveAnswers,q(17).answerParts.filter(p=>p.kind==='choice').map(p=>p.answer));
 assert.deepEqual(r.examples.map(e=>e.sourceIndex),'abcdefghijklmnopqrstuvwx'.split(''));assert.deepEqual(r.examples.map(e=>e.score),[4,4,4,4,4,4,4,3,3,3,2,2,2,2,1,1,1,1,1,0,0,0,0,0]);assert.ok(r.examples.every(e=>e.comment.startsWith('- ')&&e.part==='ii'));
 for(const t of ['若第17.(i)題答案錯誤或未有作答，仍須評改本題','本題冗餘答案不扣分','質（論述是否完備）量（論點的多寡）互補','考生須兼論兩篇','什麼是故鄉','是否要還鄉','對故鄉的感情','完全錯誤理解其中一篇的「故鄉」／單篇論述／原因不合理','從2分開始評斷','上調一品，給3分','闡述飽滿，給4分'])assert.ok(s.includes(t),t);
 assert.equal(example('c').score,4);assert.match(norm(example('c').text),/定義雖無矛盾，但對故鄉的概念並不盡同/);assert.equal(example('g').score,4);assert.match(norm(example('g').comment),/質量互補/);assert.match(norm(example('g').comment),/闡述較為單薄/);
 assert.deepEqual(example('n').sourcePages,[14,15]);assert.match(norm(example('n').text),/傷心哭泣，慨嘆/);assert.match(norm(example('n').text),/二者對故鄉的感情無矛盾/);assert.match(norm(example('n').comment),/《水》的聞述粗疏，兩篇詳略失衡/);
 assert.match(norm(example('j').comment),/惟對引文的聞述欠飽滿/);assert.equal(example('r').score,1);assert.match(norm(example('r').comment),/觀點雖成立，但錯誤理解作者對故鄉沒有感情/);assert.equal(example('s').score,1);
 assert.equal(example('v').score,0);assert.match(example('v').comment,/單篇論述/);assert.equal(example('w').score,0);assert.equal(example('x').score,0);assert.match(example('x').comment,/原因不合理/);
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2020-complete-reference-audit.json')));assert.deepEqual(a.coverage.filter(c=>c.batch===6).map(c=>c.page),[11,12,13,14,15,16]);assert.deepEqual(a.verification.visuallyReviewedPages.find(p=>p.file==='final2.pdf').pages,Array.from({length:15},(_,i)=>i+2));
 const marked=example('r').sourceUnderlines;assert.ok(marked.includes('他對故鄉沒有感情'));assert.deepEqual(example('g').sourceBoxes,['有矛盾','無矛盾']);
});


test('2020 Q18 preserves 19 vocabulary examples, typo limits, wrong mixtures and no duplicate deduction',()=>{
 const r=R.questions['dse2020-q18'],s=norm(X.completeReferenceHTML(q(18))),ex=(p,k)=>r.examples.find(e=>e.part===p&&e.sourceIndex===k);
 assert.equal(q(18).marks,4);assert.deepEqual(r.examples.filter(e=>e.part==='i').map(e=>e.score),[2,1,1,0,0,0,0,0]);assert.deepEqual(r.examples.filter(e=>e.part==='ii').map(e=>e.score),[2,2,2,1,1,1,0,0,0,0,0]);
 assert.deepEqual(r.examples.filter(e=>e.part==='i').map(e=>e.sourceIndex),'abcdefgh'.split(''));assert.deepEqual(r.examples.filter(e=>e.part==='ii').map(e=>e.sourceIndex),'abcdefghijk'.split(''));
 for(const t of ['本組除第18題外，錯別字不扣分','每個錯別字扣1分，請以評卷符號○標示，每道分題最多只扣一個錯別字','如包含錯誤答案，給0分','不包含錯誤答案，則選取得分較高的答案','留下，贈送(包含錯誤答案)','未明確指向一枝筆或作者的筆','本分題不扣分'])assert.ok(s.includes(t),t);
 assert.equal(ex('i','d').score,0);assert.equal(ex('ii','d').score,1);assert.deepEqual(ex('ii','d').sourceCircledCharacters,['他','牠']);assert.equal(ex('ii','f').score,1);assert.match(norm(ex('ii','f').text),/「留下」有誤，但\(i\)已處理/);
 assert.ok(r.blocks.some(b=>b.sourceSymbolNormalizations?.some(n=>n.fromCodepoint==='U+F09A'&&n.to==='○')));assert.ok(!r.blocks.some(b=>b.kind==='table'&&b.rows[0][0].text==='(ii)'));
});

test('2020 Q19 preserves the two-pen table, 15 examples, own-word requirements and original 2-1=1; Q20 key is A',()=>{
 const r=R.questions['dse2020-q19'],s=norm(X.completeReferenceHTML(q(19)));
 assert.equal(q(19).marks,4);assert.deepEqual(r.examples.filter(e=>e.part==='i').map(e=>e.score),[2,1,1,0,0,0,0]);assert.deepEqual(r.examples.filter(e=>e.part==='ii').map(e=>e.score),[2,2,2,1,1,1,0,0]);
 const table=r.blocks.find(b=>b.kind==='table'&&b.rows[0][1].text==='遭遇');assert.equal(table.rows.length,3);assert.equal(table.rows[1][0].text,'作者的筆');assert.equal(table.rows[2][0].text,'友人的筆');assert.equal(table.rows[1][2].text,'(i)：');assert.equal(table.rows[2][1].text,'(ii)：');
 for(const t of ['只引錄原文「雖甚久而猶新焉」而未有解釋，不給分','只引錄原文「則紀錢粟貨利卑猥事，不稍惜，視之與里巷所為偏欹軟惡者等」而未有解釋，不給分','歷久如新／雖久猶新','很新穎／完整','（2-1=1）','上述文句不通及冗餘答案，每道分題最多只扣1分'])assert.ok(s.includes(t),t);
 const e=r.examples.find(e=>e.index==='ii-f');assert.equal(e.score,1);assert.match(norm(e.text),/貧賤、兇惡的人/);assert.equal(R.questions['dse2020-q20'].objectiveAnswer,q(20).answerParts[0].answer);assert.equal(R.questions['dse2020-q20'].objectiveAnswer,'A');assert.equal([18,19,20].reduce((s,n)=>s+q(n).marks,0),10);
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2020-complete-reference-audit.json')));assert.deepEqual(a.coverage.filter(c=>c.batch===7).map(c=>c.page),[6,7]);assert.ok(a.coverage.find(c=>c.batch===7&&c.page===6).yMin>150);assert.equal(new Set(a.coverage.map(c=>c.file+':'+c.page)).size,25);assert.deepEqual(a.pendingQuestions,[]);
});


test('2020 Q21 preserves ten source examples, both suggestion points and verbatim-only zero rule',()=>{
 const r=R.questions['dse2020-q21'],s=norm(X.completeReferenceHTML(q(21)));
 assert.equal(q(21).marks,2);assert.deepEqual(r.examples.map(e=>e.sourceIndex),'abcdefghij'.split(''));assert.deepEqual(r.examples.map(e=>e.score),[2,2,2,1,1,0,0,0,0,0]);
 for(const t of ['努力做好自己能勝任的工作(1分)，等待别人任用自己(1分)','只引錄原文「若姑修其可任者，以待人之任己」而未有解釋，不給分','(抄錄原文)','作者建議君主改變'])assert.ok(s.includes(t),t);
 assert.ok(!r.blocks.some(b=>b.kind==='paragraph'&&/^22\./.test(b.text.trim())));assert.equal(r.examples.find(e=>e.index==='j').score,0);
});

test('2020 Q22 preserves all twelve grades, both reasons for shame, comparison table and original partial-error comments; Q23 is C',()=>{
 const r=R.questions['dse2020-q22'],s=norm(X.completeReferenceHTML(q(22))),ex=k=>r.examples.find(e=>e.index===k);
 assert.equal(q(22).marks,4);assert.deepEqual(r.examples.map(e=>e.sourceIndex),'abcdefghijkl'.split(''));assert.deepEqual(r.examples.map(e=>e.score),[4,4,3,3,2,2,1,1,1,0,0,0]);assert.ok(r.examples.every(e=>e.comment.startsWith('- ')));
 for(const t of ['表面的原因','真正原因','作者卻無力改變','筆易得，而賢士君子難求','筆用舊了而被棄，尚且盡其本分','「愧」的對象是友人','愧自己比友人愚味','錯誤理解作者「愧」的原因'])assert.ok(s.includes(t),t);
 const table=r.blocks.find(b=>b.kind==='table'&&b.rows[0][1].text==='友人的筆');assert.equal(table.rows.length,5);assert.equal(table.rows[4][0].text,'結果');assert.match(norm(table.rows[4][2].text),/未能盡其本分/);
 assert.equal(ex('d').score,3);assert.match(norm(ex('d').comment),/分析略有錯誤（作者與君主無異）/);assert.equal(ex('e').score,2);assert.match(norm(ex('e').comment),/分析略有錯誤（筆和人才均易得）/);
 assert.equal(ex('h').score,1);assert.equal(ex('h').sourcePage,11);assert.match(norm(ex('h').band),/下品\(1分\)/);assert.equal(ex('i').score,1);assert.match(norm(ex('i').comment),/賢士遭遇與作者用筆繫連不當/);assert.equal(ex('l').score,0);assert.match(norm(ex('l').comment),/「愧」的原因與「賢士君子」無關/);
 assert.equal(R.questions['dse2020-q23'].objectiveAnswer,q(23).answerParts[0].answer);assert.equal(R.questions['dse2020-q23'].objectiveAnswer,'C');assert.equal([21,22,23].reduce((s,n)=>s+q(n).marks,0),8);
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2020-complete-reference-audit.json')));const regions=a.coverage.filter(c=>c.batch===8);assert.deepEqual(regions.map(c=>c.page),[8,8,9,10,11]);assert.ok(regions[0].yMax<regions[1].yMax);assert.equal(regions[0].yMax,regions[1].yMin);assert.ok(a.verification.pendingSupplementSources.length>0);assert.equal(a.status,'partial');assert.deepEqual(a.pendingQuestions,[]);
 assert.match(fs.readFileSync(path.join(root,'dist/self-study-app.js'),'utf8'),/2020年第8至23題的定稿及客觀答案已核對/);
});


test('2020 independent Q8 samples use their own score matrix, preserve deletions and explicitly mark four uncertain spans',()=>{
 const r=R.questions['dse2020-q8'],es=r.examples.filter(e=>e.sourceCollection==='independent-review'),s=norm(X.completeReferenceHTML(q(8)));
 assert.equal(es.length,12);assert.deepEqual(es.filter(e=>e.part==='iv').map(e=>e.score),[2,0,0,2,2,2]);assert.deepEqual(es.filter(e=>e.part==='v').map(e=>e.score),[3,1,3,1,2,3]);
 assert.deepEqual(es.filter(e=>e.part==='iv').map(e=>e.sourceIndex),'ABCDEF'.split(''));assert.ok(es.every(e=>e.comment.includes('不是重新評分')&&e.sourceScore.file==='review-scores.pdf'));
 assert.deepEqual(es.filter(e=>e.part==='iv').map(e=>e.sourcePage),[1,1,1,1,1,1]);assert.deepEqual(es.filter(e=>e.part==='v').map(e=>e.sourcePage),[2,2,2,2,2,2]);
 assert.equal(es.flatMap(e=>e.handwrittenUncertainties||[]).length,4);for(const marker of ['？？①','？？②','？？③','？？④'])assert.ok(s.includes(marker),marker);
 const f=es.find(e=>e.part==='iv'&&e.sourceIndex==='F');assert.deepEqual(f.sourceDeletions,['以及時光飛逝之快，勾勒出']);assert.ok(s.includes('[刪去：以及時光飛逝之快，勾勒出]'));assert.ok(s.includes('[刪去：好好珍惜]'));
 assert.match(s,/獨立核卷樣本/);assert.match(s,/原卷未另列文字評語/);
});

test('2020 full review grid preserves unscored dashes, F correction and all source scores without replacing final f',()=>{
 const table=R.supplementaryTables[0],html=X.answerKeyHTML({teacher:true,questions:qs,total:63,scope:{kind:'year'}}),plain=norm(html.replace(/<[^>]*>/g,''));
 assert.equal(table.rows.length,11);assert.equal(table.rows[0].length,8);assert.deepEqual(table.rows[7].map(c=>c.text),['13','2','1','1','2','0','1','0（原印1，手改0）']);assert.deepEqual(table.scoreCorrections,[{question:13,sample:'F',printed:1,revised:0}]);
 assert.equal(R.questions['dse2020-q13'].examples.find(e=>e.sourceIndex==='f').score,1);assert.equal((html.match(/data-source-score-table=/g)||[]).length,1);assert.match(html,/手寫補充樣本有57處待辨/);
 for(const row of table.rows)for(const cell of row)assert.ok(plain.includes(norm(cell.text)),cell.text);assert.ok(table.rows[1].slice(2).every(c=>c.text==='--'));assert.equal(table.rows[10][1].text,'23');assert.ok(table.rows[10].slice(2).every(c=>c.text==='--'));
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2020-complete-reference-audit.json')));assert.equal(a.verification.finalReferenceExamples,162);assert.equal(a.verification.independentSampleExamples,52);assert.equal(a.verification.handwrittenUncertainties,57);assert.equal(a.scanCoverage.length,9);assert.equal(a.coverage.length,29);assert.ok(a.sources.filter(s=>['sample2.pdf','review-scores.pdf'].includes(s.file)).every(s=>s.sourceTextLayer===false));
 const manual=fs.readFileSync(path.join(root,a.manualTranscript.path));assert.equal(crypto.createHash('sha256').update(manual).digest('hex'),a.manualTranscript.sha256);assert.equal(a.images,0);assert.equal(X.referenceDownloads(qs),'');
});


test('2020 Q10 independent samples retain table scores and explicitly remain partial transcripts with 17 marked spans',()=>{
 const r=R.questions['dse2020-q10'],es=r.examples.filter(e=>e.sourceCollection==='independent-review'),s=norm(X.completeReferenceHTML(q(10)));
 assert.equal(es.length,6);assert.deepEqual(es.map(e=>e.sourceIndex),'ABCDEF'.split(''));assert.deepEqual(es.map(e=>e.score),[3,2,2,2,2,1]);assert.deepEqual(es.map(e=>e.sourcePage),[3,3,3,3,4,4]);
 assert.ok(es.every(e=>e.transcriptionStatus==='partial'&&e.scoreVerifiedFromTable&&e.sourceScore.row==='10'));assert.equal(es.flatMap(e=>e.handwrittenUncertainties).length,17);
 for(const e of es)for(const u of e.handwrittenUncertainties)assert.ok(s.includes(u.marker),u.marker);assert.match(s,/部分轉錄/);assert.match(s,/不能當作完整逐字稿/);assert.match(s,/不是重新評分/);
 const a=es[0];assert.deepEqual(a.sourceInsertions,['這是父親的姿態','那句話語','心中的']);assert.ok(s.includes('[刪去：遺言]'));assert.ok(s.includes('[旁插：心中的]'));assert.match(es[3].sourceInsertions[0],/以為是父親尋常的話/);
 assert.equal(r.examples.filter(e=>!e.sourceCollection).length,10);assert.equal(R.verification.finalReferenceExamples,162);assert.equal(R.verification.independentSampleExamples,52);assert.equal(R.verification.handwrittenUncertainties,57);assert.deepEqual(R.verification.partiallyTranscribedSamples.filter(p=>p.question===10&&!p.collection),[{question:10,samples:'ABCDEF'.split(''),unresolvedSpans:17}]);
 const audit=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2020-complete-reference-audit.json')));assert.equal(audit.manualTranscripts.length,8);for(const m of audit.manualTranscripts)assert.equal(crypto.createHash('sha256').update(fs.readFileSync(path.join(root,m.path))).digest('hex'),m.sha256);
 assert.ok(!r.blocks.some(b=>b.kind==='paragraph'&&/^13\./.test(b.text.trim())));assert.equal(audit.coverage.length,29);assert.ok(R.verification.pendingSupplementSources.some(s=>s.includes('第10題17處')));
});


test('2020 Q13 independent grid samples preserve six scores, 20-cell placement, additions and F revised zero',()=>{
 const r=R.questions['dse2020-q13'],es=r.examples.filter(e=>e.sourceCollection==='independent-review'),s=norm(X.completeReferenceHTML(q(13))),ex=k=>es.find(e=>e.sourceIndex===k);
 assert.equal(es.length,6);assert.deepEqual(es.map(e=>e.sourceIndex),'ABCDEF'.split(''));assert.deepEqual(es.map(e=>e.score),[1,1,2,0,1,0]);assert.deepEqual(es.map(e=>e.sourcePage),[4,4,4,5,5,5]);
 for(const e of es){assert.equal(e.answerGridCells,20);assert.equal(e.answerLimitIncludesPunctuation,true);assert.equal(e.sourceAnswerGrid.length,2);assert.ok(e.sourceAnswerGrid.every(row=>row.length===10));assert.equal(e.sourceScore.row,'13');assert.equal(e.scoreVerifiedFromTable,true);}
 assert.equal(ex('A').sourceAnswerGrid[1][9],'');assert.equal(ex('B').sourceAnswerGrid[1][9],'。');assert.match(norm(ex('C').text),/落地歸根/);assert.match(norm(ex('F').text),/故鄉又安放在罈內/);
 const e=ex('E');assert.deepEqual(e.sourceOutOfGridAdditions,['息。']);assert.deepEqual(e.sourceOverwrites,[{row:1,column:9,current:'不',original:'？？13-E3'}]);assert.ok(s.includes('[格外旁插：息。]'));assert.equal(e.score,1);
 assert.equal(ex('F').sourceScore.printed,1);assert.equal(ex('F').sourceScore.revised,0);assert.equal(ex('F').score,0);assert.equal(r.examples.find(e=>e.sourceIndex==='f').score,1);assert.match(ex('F').comment,/手改0分/);
 assert.equal(es.flatMap(e=>e.handwrittenUncertainties||[]).length,4);for(const marker of ['？？13-C1','？？13-E1','？？13-E2','？？13-E3'])assert.ok(s.includes(marker),marker);assert.equal(ex('C').transcriptionStatus,'partial');assert.equal(ex('E').transcriptionStatus,'partial');
 assert.equal(R.verification.finalReferenceExamples,162);assert.equal(R.verification.independentSampleExamples,52);assert.equal(R.verification.handwrittenUncertainties,57);assert.deepEqual(R.verification.partiallyTranscribedSamples.find(p=>p.question===13),{question:13,samples:['C','E'],unresolvedSpans:4});
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2020-complete-reference-audit.json')));assert.equal(a.scanCoverage.length,9);assert.deepEqual(a.scanCoverage.find(c=>c.batch===11).pages,[4,5]);assert.equal(a.manualTranscripts.length,8);assert.equal(a.coverage.length,29);assert.equal(a.images,0);
});


test('2020 Q16 independent samples keep A-F original review scores, insertions and nine explicit gaps',()=>{
 const r=R.questions['dse2020-q16'],es=r.examples.filter(e=>e.sourceCollection==='independent-review'),s=norm(X.completeReferenceHTML(q(16))),ex=k=>es.find(e=>e.sourceIndex===k);
 assert.equal(es.length,6);assert.deepEqual(es.map(e=>e.sourceIndex),'ABCDEF'.split(''));assert.deepEqual(es.map(e=>e.score),[4,1,2,4,1,2]);assert.deepEqual(es.map(e=>e.sourcePage),[5,5,6,6,6,6]);assert.ok(es.every(e=>e.sourceScore.row==='16'&&e.scoreVerifiedFromTable));
 assert.equal(es.flatMap(e=>e.handwrittenUncertainties||[]).length,9);for(const e of es)for(const u of e.handwrittenUncertainties||[])assert.ok(s.includes(u.marker),u.marker);assert.equal(ex('C').transcriptionStatus,'visually-transcribed');assert.ok(es.filter(e=>e.sourceIndex!=='C').every(e=>e.transcriptionStatus==='partial'));
 assert.deepEqual(ex('A').sourceInsertions,['主旨']);assert.deepEqual(ex('E').sourceDeletions,['母親']);assert.deepEqual(ex('F').sourceInsertions,['作者','？？16-F1']);for(const t of ['[旁插：主旨]','[刪去：母親]','[旁插：作者]','原卷未另列文字評語','不是重新評分'])assert.ok(s.includes(t),t);
 assert.equal(r.examples.filter(e=>!e.sourceCollection).length,14);assert.deepEqual(r.examples.filter(e=>!e.sourceCollection).map(e=>e.score),[4,4,4,4,3,3,2,2,2,1,1,1,0,0]);assert.equal(R.verification.finalReferenceExamples,162);assert.equal(R.verification.independentSampleExamples,52);assert.equal(R.verification.handwrittenUncertainties,57);
 assert.deepEqual(R.verification.partiallyTranscribedSamples.find(p=>p.question===16),{question:16,samples:['A','B','D','E','F'],unresolvedSpans:9});const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2020-complete-reference-audit.json')));assert.deepEqual(a.scanCoverage.find(c=>c.batch===12).pages,[5,6]);assert.equal(a.coverage.length,29);assert.equal(a.images,0);assert.equal(a.manualTranscripts.length,8);
});


test('2020 Q17 independent A-F keep original objective selections separate from ii-only review scores',()=>{
 const r=R.questions['dse2020-q17'],es=r.examples.filter(e=>e.sourceCollection==='independent-review'),s=norm(X.completeReferenceHTML(q(17))),ex=k=>es.find(e=>e.sourceIndex===k);
 assert.equal(es.length,6);assert.deepEqual(es.map(e=>e.sourceIndex),'ABCDEF'.split(''));assert.deepEqual(es.map(e=>e.score),[2,3,3,1,2,4]);assert.deepEqual(es.map(e=>e.sourcePage),[7,7,7,8,8,8]);assert.ok(es.every(e=>e.scoreScope==='ii-only'&&e.sourceScore.row==='17.2'&&e.part==='ii'));
 assert.deepEqual(ex('A').sourceObjectiveAnswers,['落葉歸根處','心定所安處']);assert.deepEqual(ex('B').sourceObjectiveAnswers,['落葉歸根處','流浪起點處']);assert.deepEqual(ex('D').sourceObjectiveAnswers,['流浪起點處','成家立室處']);assert.deepEqual(ex('F').sourceObjectiveAnswers,['流浪起點處','落葉歸根處']);assert.deepEqual(r.objectiveAnswers,['落葉歸根處','心之所安處']);assert.equal(ex('B').score,3);assert.equal(ex('F').score,4);
 assert.ok(s.includes('分數只屬(ii)'));assert.ok(s.includes('原印「心定所安處」照錄'));assert.equal(es.flatMap(e=>e.handwrittenUncertainties||[]).length,5);for(const e of es)for(const u of e.handwrittenUncertainties||[])assert.ok(s.includes(u.marker),u.marker);
 assert.deepEqual(ex('C').sourceInsertions,['認為故鄉是可以變的']);assert.deepEqual(ex('E').sourceInsertions,['即使思念']);assert.deepEqual(ex('F').sourceInsertions,['及異鄉']);assert.ok(s.includes('[旁插：即使思念]'));assert.equal(r.examples.filter(e=>!e.sourceCollection).length,24);
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2020-complete-reference-audit.json')));assert.equal(a.manualTranscripts.length,8);assert.equal(a.coverage.length,29);assert.deepEqual(a.scanCoverage.find(c=>c.batch===13).pages,[7,8]);assert.deepEqual(a.sourceInventory.additionalReviewSamples.pages,[9,10,11,12,13]);assert.deepEqual(a.sourceInventory.additionalReviewSamples.labels,['G','H','I','J']);assert.equal(a.sourceInventory.additionalReviewSamples.status,'partially-transcribed');assert.deepEqual(a.sourceInventory.visuallyBlankPages,[14]);
 assert.equal(R.verification.finalReferenceExamples,162);assert.equal(R.verification.independentSampleExamples,52);assert.equal(R.verification.handwrittenUncertainties,57);assert.deepEqual(R.verification.partiallyTranscribedSamples.find(p=>p.question===17),{question:17,samples:['A','B','C','F'],unresolvedSpans:5});assert.ok(R.verification.pendingSupplementSources.some(t=>t.includes('G–J')));
});


test('2020 Q8 additional G-J samples retain null scores, six gaps, insertions and original v label',()=>{
 const r=R.questions['dse2020-q8'],es=r.examples.filter(e=>e.sourceCollection==='additional-review-GJ'),html=X.completeReferenceHTML(q(8));
 assert.equal(es.length,8);for(const part of ['iv','v'])assert.deepEqual(es.filter(e=>e.part===part).map(e=>e.sourceIndex),'GHIJ'.split(''));
 assert.ok(es.every(e=>e.score===null&&e.sourceScore===null&&!e.scoreVerifiedFromTable&&e.sourcePage===9&&e.band.includes('分數未核實')));
 assert.equal(es.flatMap(e=>e.handwrittenUncertainties).length,6);for(const e of es){assert.ok(html.includes(e.band));assert.match(e.comment,/不當作0分/);for(const u of e.handwrittenUncertainties)assert.ok(html.includes(u.marker));}
 assert.deepEqual(es.find(e=>e.part==='v'&&e.sourceIndex==='G').sourceInsertions,['的啟示']);const j=es.find(e=>e.part==='v'&&e.sourceIndex==='J');assert.deepEqual(j.sourceInsertions,['在夢中']);assert.equal(j.sourcePartLabel,'(v)');assert.match(j.text,/^\(v\)：/);
 assert.equal(R.verification.unverifiedScoreSamples.length,16);assert.equal(R.verification.additionalGJSamples,16);assert.equal(R.verification.independentAFSamples,36);assert.equal(q(8).marks,9);assert.equal(qs.reduce((n,q)=>n+q.marks,0),63);
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2020-complete-reference-audit.json')));assert.deepEqual(a.scanCoverage.find(c=>c.batch===14).pages,[9]);assert.deepEqual(a.sourceInventory.additionalReviewSamples.pendingPages,[11,12,13]);assert.deepEqual(a.verification.scoreSourceSearch.visuallySearchedPages,[1,2,3,4]);assert.equal(a.status,'partial');assert.doesNotMatch(html,/<img/);
});


test('2020 Q10 G-J preserve four unscored partial samples, eleven gaps and H insertions',()=>{
 const es=R.questions['dse2020-q10'].examples.filter(e=>e.sourceCollection==='additional-review-GJ'),html=X.completeReferenceHTML(q(10));assert.deepEqual(es.map(e=>e.sourceIndex),'GHIJ'.split(''));
 assert.ok(es.every(e=>e.score===null&&e.sourceScore===null&&!e.scoreVerifiedFromTable&&e.sourcePage===10&&e.transcriptionStatus==='partial'&&e.band.includes('分數未核實')));
 assert.equal(es.flatMap(e=>e.handwrittenUncertainties).length,11);for(const e of es){assert.ok(html.includes(e.band));assert.match(e.comment,/不當作0分/);assert.match(e.comment,/不能當作完整逐字稿/);for(const u of e.handwrittenUncertainties)assert.ok(html.includes(u.marker));}
 const h=es.find(e=>e.sourceIndex==='H');assert.deepEqual(h.sourceInsertions,['沒有','和想法，去世前留下最後的說話','的姿態']);for(const t of h.sourceInsertions)assert.ok(html.includes('[旁插：'+t+']'));assert.match(h.text,/覆寫：？？10GJ-H1/);
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2020-complete-reference-audit.json')));assert.deepEqual(a.scanCoverage.find(c=>c.batch===15).pages,[10]);assert.deepEqual(a.sourceInventory.additionalReviewSamples.transcribedPages,[9,10]);assert.deepEqual(a.verification.scoreSourceSearches.map(s=>s.visuallySearchedPages),[[1,2,3,4],[5,6],[6]]);assert.equal(a.images,0);assert.equal(q(10).marks,4);assert.equal(qs.reduce((n,q)=>n+q.marks,0),63);
});

test('2020 Q13 G-J keep all twenty cell positions, original wording and unknown scores',()=>{
 const es=R.questions['dse2020-q13'].examples.filter(e=>e.sourceCollection==='additional-review-GJ'),html=X.completeReferenceHTML(q(13));
 assert.deepEqual(es.map(e=>e.sourceIndex),['G','H','I','J']);
 for(const e of es){assert.equal(e.score,null);assert.equal(e.sourceScore,null);assert.equal(e.scoreVerifiedFromTable,false);assert.equal(e.sourcePage,11);assert.equal(e.answerGridCells,20);assert.equal(e.sourceAnswerGrid.length,2);assert.ok(e.sourceAnswerGrid.every(row=>row.length===10));assert.equal(e.text,e.sourceAnswerGrid.map(row=>row.join('')).join('\n'));assert.ok(html.includes(e.band));assert.match(e.comment,/不當作0分/);}
 assert.equal(es[1].transcriptionStatus,'partial');assert.equal(es.flatMap(e=>e.handwrittenUncertainties).length,1);assert.ok(html.includes('？？13GJ-H1'));assert.match(es[2].text,/沒流回故鄉/);assert.match(es[3].text,/靈骨塔裏/);
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2020-complete-reference-audit.json')));assert.deepEqual(a.scanCoverage.find(c=>c.batch===16).pages,[11]);assert.match(a.scanCoverage.find(c=>c.batch===16).region,/Q16 G below excluded/);assert.deepEqual(a.sourceInventory.additionalReviewSamples.pendingQuestionParts,['16','17(i)/(ii)']);assert.deepEqual(a.sourceInventory.partiallyTranscribedPages,[11]);
 const previous=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/transcripts/2020-batch15.json')));for(const [id,r] of Object.entries(previous.questions)){if(id!=='dse2020-q13')assert.deepEqual(R.questions[id],r);else {assert.deepEqual(R.questions[id].examples.slice(0,r.examples.length),r.examples);assert.deepEqual(R.questions[id].blocks.slice(0,r.blocks.length),r.blocks);}}
});
