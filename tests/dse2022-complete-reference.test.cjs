const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const R=require('../dist/dse2022-marking-reference.js'),X=require('../dist/exam-export.js'),root=path.resolve(__dirname,'..'),c={window:{}};
for(const f of ['dse2022-data.js','dse2022-classical-data.js'])vm.runInNewContext(fs.readFileSync(path.join(root,'dist',f),'utf8'),c);
const qs=JSON.parse(JSON.stringify([...c.window.COACH_DSE2022_DATA.questions,...c.window.COACH_DSE2022_CLASSICAL_DATA.questions]));
const q=n=>qs.find(q=>q.number===n),norm=s=>String(s||'').replace(/[\uE000-\uF8FF]/g,'•').replace(/\s/g,'');
test('2022 first batch preserves every Q10 final example and same-score alternatives',()=>{
 assert.deepEqual(Object.keys(R.questions),Array.from({length:17},(_,i)=>'dse2022-q'+(7+i)));
 const es=R.questions['dse2022-q10'].examples;assert.deepEqual(es.map(e=>e.score),[4,4,3,3,2,2,1,1,0,0,0,0]);assert.deepEqual(es.map(e=>e.index),Array.from({length:12},(_,i)=>i+1));
 assert.deepEqual(R.questions['dse2022-q9'].objectiveAnswers,q(9).answerParts.map(p=>p.answer));
 assert.match(R.questions['dse2022-q10'].notes.join(''),/2分亦可接受/);
});
test('2022 all five short-answer classification tables and original rules are retained',()=>{
 const ts=n=>R.questions['dse2022-q'+n].blocks.filter(b=>b.kind==='table');
 assert.equal(ts(7).length,3);assert.equal(ts(8).length,2);
 const all=n=>norm(JSON.stringify(R.questions['dse2022-q'+n].blocks));
 for(const t of ['既主觀又客觀','本題最多只扣1分','社會的價值觀','普世價值','更高更遠的標準'])assert.ok(all(7).includes(t),t);
 for(const t of ['不是四個字','答案須為貶義詞','自信滿滿','阿諛奉承','過度依靠'])assert.ok(all(8).includes(t),t);
 assert.ok(norm(R.generalPrinciples.join('')).includes('本組所有考題錯別字不扣分'));
});
test('2022 primary source paragraphs, merged tables, every answer and comment survive renderer',()=>{
 for(const [id,r] of Object.entries(R.questions)){
  const html=X.completeReferenceHTML({id}),plain=html.replace(/<[^>]+>/g,'').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'");
  const ids=[...html.matchAll(/data-source-example="([^"]+)"/g)].map(m=>m[1]);assert.equal(ids.length,r.examples.length);assert.equal(new Set(ids).size,ids.length);
  for(const b of r.blocks){const strings=b.kind==='paragraph'?[b.text]:b.examples?b.examples.flatMap(e=>[e.text,e.comment]):b.rows.flatMap(row=>row.map(c=>c.text));for(const s of strings)assert.ok(norm(plain).includes(norm(s)),id+' '+s.slice(0,20));}
  assert.doesNotMatch(html,/<img/);
 }
});
test('2022 supplementary comments preserve sample F flexibility and text-only delivery',()=>{
 const pages=Object.values(R.questions).flatMap(r=>[...r.originalPages,...r.meetingPages,...r.teacherPages]);assert.equal(new Set(pages.map(p=>p.file+':'+p.page)).size,266);assert.ok(pages.every(p=>!p.image));
 const f=R.questions['dse2022-q10'].meetingPages.find(p=>p.file==='brief2.pdf'&&p.page===43);assert.match(norm(f.text),/2分，也可接受/);
 const supplement=R.questions['dse2022-q10'].meetingPages.filter(p=>p.file==='supplement2.pdf');assert.equal(supplement.length,18);
 const txt=fs.readFileSync(path.join(root,'dist/marking/2022/reference-text.txt'),'utf8');assert.match(norm(txt),/完全沒有提及；最高仍可給2分/);
 assert.equal(fs.readdirSync(path.join(root,'dist/marking/2022')).some(f=>/\.(webp|png|jpg)$/.test(f)),false);
});
test('2022 partial coverage and missing Word are accurate while prior years remain available',()=>{
 assert.equal(X.hasReference(qs),true);assert.equal(X.fullReferenceAvailable(qs),true);assert.equal(X.fullReferenceAvailable(qs.filter(q=>q.number<=10)),true);
 assert.equal(X.referenceDownloads(qs),'');assert.equal(X.referenceDownloads([q(10)]),'');assert.equal(X.completeReferenceHTML({id:'dse2022-q24'}),'');
 const html=X.answerKeyHTML({teacher:true,questions:qs,total:56,scope:{kind:'year'}});assert.match(html,/完整轉換文字全部已核對/);assert.doesNotMatch(html,/仍使用原有學習參考/);assert.match(html,/Word 排版稍後統一處理/);assert.equal((html.match(/data-complete-reference=/g)||[]).length,17);
 assert.equal(X.hasReferenceImages(qs),false);assert.equal(X.hasReferenceImages([{id:'dse2023-q10',year:2023}]),false);assert.equal(X.hasReferenceImages([{id:'dse2024-q9',year:2024}]),true);
 for(const y of [2024,2025,2026])assert.match(X.referenceDownloads([{id:'dse'+y+'-q9',year:y}]),new RegExp(y+'-complete-marking-reference\\.docx'));
});
test('2022 source provenance, content coverage and both public load orders are retained',()=>{
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2022-complete-reference-audit.json')));assert.deepEqual(a.completedQuestions,Array.from({length:17},(_,i)=>7+i));assert.deepEqual(a.pendingQuestions,[]);assert.equal(a.images,0);assert.equal(a.coverage.length,9);assert.ok(a.coverage.every(p=>p.bodyCJKMultisetMatches));
 assert.ok(a.sources.every(s=>/^[a-f0-9]{64}$/.test(s.sha256)&&s.bytes>0));
 for(const f of ['index.html','dist/index.html']){const s=fs.readFileSync(path.join(root,f),'utf8');assert.ok(s.indexOf('dse2022-marking-reference.js')<s.indexOf('exam-export.js'));assert.match(s,/exam-export\.js\?v=20261202-2020-reference-batch11/);}
});


test('2022 second batch retains all original scores, short-answer classes and special limits',()=>{
 assert.equal(Object.values(R.questions).flatMap(r=>r.examples).length,81);
 for(const [n,scores]of Object.entries({11:[3,3,3,2,2,1,1,1,0,0,0],14:[4,4,3,3,2,2,2,2,1,1,1,0,0]})){
 const es=R.questions['dse2022-q'+n].examples;assert.deepEqual(es.map(e=>e.score),scores);assert.deepEqual(es.map(e=>e.index),scores.map((_,i)=>i+1));}
 assert.deepEqual(R.questions['dse2022-q13'].objectiveAnswers,q(13).answerParts.map(p=>p.answer));
 assert.match(X.completeReferenceHTML(q(11)),/最高1分/);assert.match(X.completeReferenceHTML(q(11)),/嚴重誤解/);
 const r=R.questions['dse2022-q12'];assert.equal(r.blocks.filter(b=>b.kind==='table').length,2);
 for(const t of ['名詞','最高只給1分','失去目標的人生','依附於身外的事物'])assert.ok(norm(JSON.stringify(r.blocks)).includes(t));
 const r14=R.questions['dse2022-q14'];assert.match(r14.notes.join(''),/最高2分/);assert.match(r14.notes.join(''),/第五段/);assert.match(r14.notes.join(''),/舉隅10/);
 assert.ok(r14.blocks.some(b=>b.kind==='table'&&b.rows[0][0].text==='詩歌內容'));
 assert.equal(r14.meetingPages.length,35);assert.equal(R.questions['dse2022-q11'].meetingPages.length,23);assert.equal(R.questions['dse2022-q12'].meetingPages.length,13);
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2022-complete-reference-audit.json')));assert.equal(a.batch2Coverage.length,9);assert.ok(a.batch2Coverage.every(p=>p.bodyCJKMultisetMatches));
});


test('2022 third batch preserves objective keys, every Q17 original example and marking flexibility',()=>{
 assert.equal(R.questions['dse2022-q15'].objectiveAnswer,q(15).answerParts[0].answer);
 assert.deepEqual(R.questions['dse2022-q16'].objectiveAnswers,q(16).answerParts.map(p=>p.answer));
 const r=R.questions['dse2022-q17'];assert.deepEqual(r.examples.map(e=>e.score),[4,4,4,3,3,3,2,2,2,2,1,1,0,0,0,0]);assert.deepEqual(r.examples.map(e=>e.index),Array.from({length:16},(_,i)=>i+1));
 assert.match(r.notes.join(''),/質量互補/);assert.match(r.notes.join(''),/最高3分/);assert.match(r.notes.join(''),/IR/);assert.match(r.notes.join(''),/不等同一般不予評閱/);
 assert.equal(r.meetingPages.length,36);assert.match(r.meetingPages.find(p=>p.page===68).text,/最高只判2分/);assert.match(r.meetingPages.find(p=>p.page===82).text,/明顯矛盾/);
 assert.match(norm(r.examples[12].text),/冷眼旁觀地批評/);assert.equal(r.examples[12].score,0);assert.equal(r.examples[9].score,2);
 const t=r.blocks.find(b=>b.kind==='table'&&b.rows[0][1].text.includes('你'));assert.ok(t);assert.ok(t.rows.some(row=>row.some(c=>c.rowSpan>1||c.colSpan>1)));
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2022-complete-reference-audit.json')));assert.equal(a.batch3Coverage.length,6);assert.ok(a.batch3Coverage.every(p=>p.bodyCJKMultisetMatches));assert.equal(a.convertedSourcePages.length,271);assert.equal(a.batch3Examples,16);
});


test('2022 final batch preserves all classical original examples, scores and merged shared comments',()=>{
 for(const [n,scores]of Object.entries({20:[2,2,2,1,1,0,0],21:[3,3,3,2,2,1,1,1,1,1,0,0,0],23:[4,4,3,2,2,1,1,0,0]})){
 const es=R.questions['dse2022-q'+n].examples;assert.deepEqual(es.map(e=>e.score),scores);assert.deepEqual(es.map(e=>e.index),scores.map((_,i)=>i+1));}
 for(const n of [18,19])assert.equal(R.questions['dse2022-q'+n].objectiveAnswer,q(n).answerParts[0].answer);
 const e=R.questions['dse2022-q23'].examples;assert.equal(e[6].sharedSourceComment,true);assert.equal(e[6].comment,e[5].comment);
 assert.match(X.completeReferenceHTML(q(20)),/原例 7/);assert.match(X.completeReferenceHTML(q(20)),/只摘錄原文/);
 const r22=R.questions['dse2022-q22'];assert.match(r22.notes.join(''),/仁道1分/);assert.match(norm(JSON.stringify(r22.blocks)),/答案多於兩個字，不給分/);
 const r23=R.questions['dse2022-q23'];assert.match(r23.notes.join(''),/可3分/);assert.match(r23.notes.join(''),/原例第8份0分/);
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2022-complete-reference-audit.json')));assert.equal(a.batch4Coverage.length,7);assert.ok(a.batch4Coverage.every(p=>p.bodyCJKMultisetMatches));assert.equal(a.batch4Examples,29);assert.equal(a.status,'complete');assert.equal(R.teacherGeneralPages.length,5);assert.equal(R.wordAvailable,false);assert.equal(a.images,0);
});
