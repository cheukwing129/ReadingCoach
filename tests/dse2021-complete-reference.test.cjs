const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto');
const R=require('../dist/dse2021-marking-reference.js'),X=require('../dist/exam-export.js'),root=path.resolve(__dirname,'..'),c={window:{}};
for(const f of ['dse2021-data.js','dse2021-classical-data.js'])vm.runInNewContext(fs.readFileSync(path.join(root,'dist',f),'utf8'),c);
const qs=JSON.parse(JSON.stringify([...c.window.COACH_DSE2021_DATA.questions,...c.window.COACH_DSE2021_CLASSICAL_DATA.questions])),q=n=>qs.find(q=>q.number===n),norm=s=>String(s||'').replace(/[\uE000-\uF8FF]/g,'•').replace(/\s/g,'');
test('2021 scanned first batch retains all nine original long examples and mixed objective marks',()=>{
 assert.deepEqual(Object.keys(R.questions),[8,9,10,11,12,13,14,15,16,17,18,19,20,21,22].map(n=>'dse2021-q'+n));
 assert.equal(R.questions['dse2021-q8'].objectiveAnswer,q(8).answerParts[0].answer);
 assert.deepEqual(R.questions['dse2021-q10'].objectiveAnswers,q(10).answerParts.filter(p=>p.kind==='choice').map(p=>p.answer));
 const e=R.questions['dse2021-q10'].examples;assert.deepEqual(e.map(e=>e.score),[3,3,2,2,2,1,1,0,0]);assert.deepEqual(e.map(e=>e.index),Array.from({length:9},(_,i)=>i+1));assert.equal(q(10).marks,7);
});
test('2021 four short-answer tables retain distinct zero-score categories and mixed-answer policy',()=>{
 const r=R.questions['dse2021-q9'],tables=r.blocks.filter(b=>b.kind==='table');assert.equal(tables.length,4);
 for(const t of tables){assert.equal(t.rows[0][2].colSpan,2);assert.equal(t.rows[0][0].rowSpan,2);assert.deepEqual(t.rows[1].map(c=>c.text),['錯誤答案','不給分答案']);}
 const a=norm(JSON.stringify(r.blocks));for(const s of ['如包含錯誤答案，給0分','如只混雜不完備或不給分的答案，選取高分','本題不扣冗餘答案分','答案多於四個字不給分'])assert.ok(a.includes(s));
 assert.match(tables[0].rows[2][2].text,/醜陋／憔悴/);assert.match(tables[0].rows[2][3].text,/鄉下姑娘／面容慘澹/);
 assert.match(tables[2].rows[2][0].text,/鍥而不捨/);assert.match(tables[3].rows[2][0].text,/肅然起敬/);assert.ok(tables[0].sourceUnderlines.includes('她的形象是'));
});
test('2021 every reviewed paragraph, table cell, original example and comment survives HTML exactly once',()=>{
 for(const [id,r]of Object.entries(R.questions)){
 const html=X.completeReferenceHTML({id}),plain=html.replace(/<[^>]+>/g,'').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'");
 const ids=[...html.matchAll(/data-source-example="([^"]+)"/g)].map(m=>m[1]);assert.equal(ids.length,r.examples.length);assert.equal(new Set(ids).size,ids.length);
 for(const b of r.blocks){const ts=b.kind==='paragraph'?[b.text]:b.examples?b.examples.flatMap(e=>[e.text,e.comment]):b.rows.flatMap(row=>row.map(c=>c.text));for(const t of ts)assert.ok(norm(plain).includes(norm(t)),id+' '+t.slice(0,30));}
 assert.doesNotMatch(html,/<img/);
 }
});
test('2021 scoring directions, shared comments and redundant-text deduction are retained',()=>{
 const r=R.questions['dse2021-q10'],s=norm(X.completeReferenceHTML(q(10)));
 assert.ok(s.includes('任一個方向分析'));assert.ok(s.includes('錯誤理解作者對人生的看法，整題不給分'));
 assert.ok(s.includes('1+2分'));assert.ok(s.includes('1+1分'));assert.ok(s.includes('1+1-1=1分'));
 assert.equal(r.examples[5].comment,r.examples[6].comment);assert.equal(r.examples[7].comment,r.examples[8].comment);assert.ok(r.examples[6].sourceUnderlines[0].includes('鄉下女孩'));
 assert.match(R.generalPrinciples[0],/第9題另按第二組/);
});
test('2021 complete-year coverage exposes complete teacher text without images or deferred Word downloads',()=>{
 assert.equal(X.hasReference(qs),true);assert.equal(X.fullReferenceAvailable(qs),true);assert.equal(X.fullReferenceAvailable(qs.filter(q=>q.number<=19)),true);assert.equal(X.referenceDownloads(qs),'');assert.equal(X.hasReferenceImages(qs),false);assert.ok(X.completeReferenceHTML(q(20)));
 const html=X.answerKeyHTML({teacher:true,questions:qs,total:56,scope:{kind:'year'}});assert.match(html,/手寫補充例有2處字跡待辨/);assert.doesNotMatch(html,/仍使用原有學習參考/);assert.match(html,/Word 排版稍後統一處理/);assert.equal((html.match(/data-complete-reference=/g)||[]).length,15);
 assert.equal(fs.readdirSync(path.join(root,'dist/marking/2021')).some(f=>/\.(webp|png|jpg)$/.test(f)),false);assert.ok(fs.readFileSync(path.join(root,'dist/marking/2021/reference-text.txt'),'utf8').includes('刮目相看'));
 for(const y of [2024,2025,2026])assert.match(X.referenceDownloads([{id:'dse'+y+'-q9',year:y}]),new RegExp(y+'-complete-marking-reference\\.docx'));
});
test('2021 provenance records scan review rather than claiming extracted-text equality',()=>{
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2021-complete-reference-audit.json')));assert.deepEqual(a.completedQuestions,[8,9,10,11,12,13,14,15,16,17,18,19,20,21,22]);assert.deepEqual(a.pendingQuestions,[]);assert.equal(a.verification.sourceTextLayer,false);assert.match(a.verification.method,/visual/);assert.equal(a.verification.visuallyReviewedPages.flatMap(p=>p.pages).length,37);assert.equal(a.images,0);
 const hash=crypto.createHash('sha256').update(fs.readFileSync(path.join(root,a.transcript.path))).digest('hex');assert.equal(hash,a.transcript.sha256);
 assert.equal(a.verification.shortNumberedEntries,71);
 for(const f of ['index.html','dist/index.html']){const s=fs.readFileSync(path.join(root,f),'utf8');assert.ok(s.indexOf('dse2021-marking-reference.js')<s.indexOf('exam-export.js'));assert.match(s,/exam-export\.js\?v=20261202-2020-reference-batch17/);}
});

test('2021 second batch preserves all Q11 grade examples, original comments, independent scoring and objective Q12',()=>{
 const r=R.questions['dse2021-q11'],html=norm(X.completeReferenceHTML(q(11)));
 assert.deepEqual(r.examples.map(e=>e.score),[4,4,3,3,2,2,2,1,1,0,0,0]);
 assert.deepEqual(r.examples.map(e=>e.index),Array.from({length:12},(_,i)=>i+1));
 for(const s of ['本題獨立評分','仍須評改本題','最高只給中下品（2分）','錯誤答案，不給分','答案多於四個字，給0分','如包含錯誤答案，給0分','分三品評分','轉變作','所舉並非對比的例子'])assert.ok(html.includes(s),s);
 const t=r.blocks.find(b=>b.part==='i');assert.equal(t.rows[0][1].colSpan,2);assert.equal(t.rows[0][2].colSpan,2);assert.deepEqual(t.rows[1].map(c=>c.text),['主要的批評','次要的批評','錯誤答案','不給分答案']);assert.deepEqual(t.sourceUnderlines,['人的']);
 assert.match(t.rows[2][2].text,/幸災樂禍/);assert.match(t.rows[3][4].text,/厭世/);assert.match(t.rows[4][2].text,/以貌取人/);
 assert.equal(R.questions['dse2021-q12'].objectiveAnswer,q(12).answerParts[0].answer);
 assert.equal(q(11).marks+q(12).marks,8);
});

test('2021 third batch retains Q14 source cancellation, handwritten renumbering and full scoring directions',()=>{
 const r=R.questions['dse2021-q14'],html=norm(X.completeReferenceHTML(q(14)));
 assert.deepEqual(r.examples.map(e=>e.score),[4,3,3,2,2,1,1,0,0,0]);
 assert.equal(r.examples.filter(e=>e.cancelled).length,1);assert.equal(r.examples[5].sourceOriginalIndex,6);assert.equal(r.examples[5].cancelled,true);assert.match(r.examples[5].band,/已劃去/);
 assert.deepEqual(r.examples.slice(6).map(e=>e.sourceCorrectedIndex),[6,7,8,9]);
 assert.deepEqual(r.examples.filter(e=>!e.cancelled).map(e=>e.score),[4,3,3,2,2,1,0,0,0]);
 for(const s of ['可就以下任何一點發揮','惟須與露珠的意象配合','不忮不求','原稿已劃去','不當作現行1分示例','手改第6例（原印第7例）','完全沒有提及詩歌的內容和意象','生命並不孤獨'])assert.ok(html.includes(s),s);
 const ts=r.blocks.filter(b=>b.kind==='table'&&!b.examples);assert.equal(ts.length,2);assert.equal(ts[0].rows[1][2].rowSpan,2);assert.equal(ts[1].rows[1][1].rowSpan,2);assert.equal(ts[1].rows.at(-1)[1].colSpan,2);
 assert.equal(R.questions['dse2021-q13'].objectiveAnswer,q(13).answerParts[0].answer);assert.equal(q(13).marks+q(14).marks,6);
});

test('2021 fourth batch retains all Q16 examples, merged matrix, shared comments and score caps, plus all Q15 parts',()=>{
 const r=R.questions['dse2021-q16'],html=norm(X.completeReferenceHTML(q(16)));
 assert.deepEqual(r.examples.map(e=>e.score),[4,4,4,3,3,3,3,2,2,2,2,2,1,1,1,1,0,0,0]);
 assert.deepEqual(r.examples.map(e=>e.index),Array.from({length:19},(_,i)=>i+1));
 assert.equal(r.examples[0].comment,r.examples[1].comment);assert.equal(r.examples[1].comment,r.examples[2].comment);assert.equal(r.examples[16].comment,r.examples[17].comment);
 assert.ok(r.examples[0].sharedSourceComment);assert.ok(r.examples[17].sharedSourceComment);assert.deepEqual(r.examples[8].sourceUnderlines,['來表達姊弟間深厚的感情。']);
 for(const s of ['考生未能同時回應兩篇文章的主旨，最高只給中上品3分','未能論及篇章內容，最高只給下品1分','不扣引文作答','能準確說明如何深化第一篇的主旨','深化或回應第二篇的主旨','《火車與橘子》','以蜜柑比喻情感和價值'])assert.ok(html.includes(s),s);
 const t=r.blocks.find(b=>b.kind==='table'&&!b.examples);assert.equal(t.rows.length,12);assert.equal(t.rows[2][0].rowSpan,3);assert.equal(t.rows[5][3].rowSpan,3);assert.equal(t.rows[10][0].colSpan,2);
 assert.deepEqual(R.questions['dse2021-q15'].objectiveAnswers,q(15).answerParts.map(p=>p.answer));assert.equal(q(15).marks+q(16).marks,10);
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2021-complete-reference-audit.json')));assert.equal(a.verification.numberedLongExamples,81);assert.equal(a.verification.activeLongExamples,81);assert.equal(a.verification.cancelledLongExamples,1);
});

test('2021 fifth batch retains all Q19 examples, fourth-group rules, one-sided explanations and objective Q17–18',()=>{
 const r=R.questions['dse2021-q19'],html=norm(X.completeReferenceHTML(q(19)));
 assert.deepEqual(r.examples.map(e=>e.score),[3,2,2,2,1,1,1,1,0,0,0]);assert.deepEqual(r.examples.map(e=>e.index),Array.from({length:11},(_,i)=>i+1));
 assert.equal(r.examples[6].comment,r.examples[7].comment);assert.ok(r.examples[6].sharedSourceComment);assert.ok(r.examples[7].sharedSourceComment);
 for(const s of ['若所舉事例錯誤，全題不給分','摘錄原文不加解釋，不給分','事例並非第一段內容，不給分','每道分題最多只扣1分','第2題是甲部摘錄題','放棄高厚祿','希望為當官的俸祿'])assert.ok(html.includes(s),s);
 const t=r.blocks.find(b=>b.kind==='table'&&!b.examples);assert.equal(t.rows.length,9);assert.equal(t.rows[1][2].colSpan,2);assert.equal(t.rows[2][0].rowSpan,3);assert.equal(t.rows[2][3].rowSpan,3);assert.equal(t.rows.at(-1)[1].colSpan,3);
 assert.match(r.examples[8].text,/留在家中奉養父親/);assert.equal(r.examples[8].score,0);assert.match(r.examples[10].comment,/不在文章首段/);
 for(const n of [17,18])assert.equal(R.questions['dse2021-q'+n].objectiveAnswer,q(n).answerParts[0].answer);
 assert.equal(q(17).marks+q(18).marks+q(19).marks,7);
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2021-complete-reference-audit.json')));assert.ok(a.sources.some(s=>s.file==='mark4.pdf'&&s.pages===12));
});

test('2021 final batch retains Q20 categories and Q21 cross-question scoring and redundant-text deduction',()=>{
 const q20=R.questions['dse2021-q20'],q21=R.questions['dse2021-q21'];const s=norm(X.completeReferenceHTML(q(21)));
 assert.match(JSON.stringify(q20.blocks),/兩難錯誤/);assert.match(JSON.stringify(q20.blocks),/兩難不明確/);assert.match(JSON.stringify(q20.blocks),/並非兩難/);
 assert.deepEqual(q21.examples.map(e=>e.score),[2,2,2,1,1,0,0]);assert.deepEqual(q21.examples.map(e=>e.index),[1,2,3,4,5,6,7]);
 for(const t of ['須結合20題的答案','Q21得分不受Q20影響','Q20兩難困境不清晰','2-1=1分','扣冗文1分','以下答案可以是1分，也可能給2分'])assert.ok(s.includes(t),t);
 assert.equal(q(20).marks+q(21).marks+q(22).marks,8);
});
test('2021 Q22 preserves source numbers, all score caps and independently marked uncertain handwriting',()=>{
 const r=R.questions['dse2021-q22'],s=norm(X.completeReferenceHTML(q(22)));
 assert.deepEqual(r.examples.slice(0,13).map(e=>e.index),Array.from({length:13},(_,i)=>8+i));assert.deepEqual(r.examples.map(e=>e.score),[4,4,3,2,2,1,1,1,1,0,0,0,0,4]);
 assert.equal(r.examples[0].comment,r.examples[1].comment);assert.ok(r.examples[1].sharedSourceComment);
 for(const t of ['答案必須對「父親因申鳴而死」一事有所回應','只給下品1分','解作「結果」，最高可給上品4分','理解為「孝行」，最高可給中上品3分','待辨字：非／是','原頁未附評語','原稿用「盡孝論心不論行」及「論孝盡心不論行」'])assert.ok(s.includes(t),t);
 const e=r.examples.at(-1);assert.equal(e.sourceFile,'q22extra.pdf');assert.equal(e.sourceUncertainties.length,2);assert.equal(e.sourceScoreExplicit,false);assert.doesNotMatch(s,/原例null/);
 const t=r.blocks.find(b=>b.kind==='table'&&!b.examples);assert.equal(t.rows[1][1].rowSpan,3);assert.equal(t.rows[4].at(-1).rowSpan,2);
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2021-complete-reference-audit.json')));assert.equal(a.status,'complete');assert.equal(a.verification.handwrittenUncertainties,2);assert.equal(a.verification.totalStoredLongExamples,82);assert.ok(a.sources.some(s=>s.file==='q22extra.pdf'&&s.pages===1));assert.equal(a.wordAvailable,false);
});
