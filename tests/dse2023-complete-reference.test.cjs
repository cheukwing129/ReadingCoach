const {test}=require('node:test'),assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm');
const R=require('../dist/dse2023-marking-reference.js'),X=require('../dist/exam-export.js');
const root=path.resolve(__dirname,'..'),w={window:{}};
vm.runInNewContext(fs.readFileSync(path.join(root,'dist/dse2023-data.js'),'utf8'),w);
const qs=JSON.parse(JSON.stringify(w.window.COACH_DSE2023_DATA.questions));
const q=n=>qs.find(q=>q.number===n),norm=s=>String(s).replace(/[\uE000-\uF8FF]/g,'•').replace(/\s/g,'');

test('2023 first batch contains every final numbered example, retaining same-score alternatives and original scores',()=>{
 assert.deepEqual(Object.keys(R.questions),Array.from({length:17},(_,i)=>'dse2023-q'+(9+i)));
 assert.equal(Object.values(R.questions).flatMap(r=>r.examples).length,58);
 for(const [n,scores]of Object.entries({10:[4,3,2,1,1,1,0],11:[3,2,2,1,1,1,1,0,0],12:[4,3,2,2,1,0],18:[4,4,3,3,2,2,1,1,1,1,0],19:[3,3,3,2,1,1,1,0,0],24:[4,3,3,2,2,2,1,1,0],25:[4,3,2,2,1,1,0]})){
  const es=R.questions['dse2023-q'+n].examples;
  assert.deepEqual(es.map(e=>e.score),scores);assert.deepEqual(es.map(e=>e.index),scores.map((_,i)=>i+1));
 }
 assert.equal(q(9).answerParts[0].answer,R.questions['dse2023-q9'].objectiveAnswer);
 assert.equal(q(13).answerParts[0].answer,R.questions['dse2023-q13'].objectiveAnswer);
});

test('2023 source tables preserve all atmosphere classifications, merged bands, theme and textual evidence',()=>{
 const tables=R.questions['dse2023-q10'].blocks.filter(b=>b.kind==='table');
 const classes=tables.find(b=>b.rows[0][0].text==='正確答案(2 分)');
 assert.ok(classes);assert.match(classes.rows[1][0].text,/寂靜/);assert.match(classes.rows[1][1].text,/死寂／寧靜/);
 assert.match(classes.rows[1][1].text,/末落/);assert.match(classes.rows[1][2].text,/哀傷/);
 assert.ok(tables.some(b=>b.rows.some(row=>row.some(c=>c.rowSpan>1))));
 const theme=R.questions['dse2023-q11'].blocks.find(b=>b.kind==='table'&&b.rows[0][0].text==='主旨');
 assert.ok(theme);assert.match(theme.rows[1][0].text,/不要喪失/);assert.match(norm(theme.rows[1][1].text),/唱給沒落的甘蔗/);
});

test('2023 all source paragraphs, independent cells, examples and original comments survive HTML once',()=>{
 for(const [id,r]of Object.entries(R.questions)){
  const html=X.completeReferenceHTML({id}),plain=html.replace(/<[^>]+>/g,'').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'");
  const ids=[...html.matchAll(/data-source-example="([^"]+)"/g)].map(m=>m[1]);
  assert.equal(ids.length,r.examples.length,id);assert.equal(new Set(ids).size,ids.length,id);
  for(const b of r.blocks){
   const texts=b.kind==='paragraph'?[b.text]:b.examples?b.examples.flatMap(e=>[e.text,e.comment]):b.rows.flatMap(row=>row.map(c=>c.text));
   for(const t of texts)assert.ok(norm(plain).includes(norm(t)),id+' p'+b.sourcePage+' '+t.slice(0,25));
  }
 }
 const r12=R.questions['dse2023-q12'];assert.equal(r12.examples[3].score,2);
 assert.match(r12.notes.join(''),/文字不同的1分答案/);
 assert.match(X.completeReferenceHTML(q(10)),/獨立評分/);
 assert.match(X.completeReferenceHTML(q(12)),/不宜給中上品/);
});

test('2023 retains converted source text without original page images',()=>{
 const pages=Object.values(R.questions).flatMap(r=>[...r.originalPages,...r.meetingPages,...r.teacherPages]);
 assert.equal(new Set(pages.map(p=>p.file+':'+p.page)).size,341);
 assert.ok(pages.every(p=>!p.image&&typeof p.text==='string'));
 assert.equal(fs.readdirSync(path.join(root,'dist/marking/2023')).some(f=>f.endsWith('.webp')),false);
 const html=X.completeReferenceHTML(q(18));assert.match(html,/補充轉換文字/);assert.doesNotMatch(html,/<img/);
 assert.ok(fs.readFileSync(path.join(root,'dist/marking/2023/reference-text.txt'),'utf8').includes('生死'));
});

test('2023 partial year shows precise coverage, keeps later questions accessible and exposes no deferred Word link',()=>{
 assert.equal(X.fullReferenceAvailable(qs),true);assert.equal(X.hasReference(qs),true);
 assert.equal(X.referenceDownloads(qs),'');assert.equal(X.referenceDownloads([q(10)]),'');
 assert.match(X.completeReferenceHTML(q(14)),/存在的意義/);
 assert.match(X.completeReferenceHTML({id:'dse2023-q20'}),/D（2分）/);
 const html=X.answerKeyHTML({teacher:true,questions:qs,total:40,scope:{kind:'year'}});
 assert.match(html,/完整轉換文字全部已核對/);assert.doesNotMatch(html,/第14、15、16、17、18、19題仍使用/);
 assert.match(html,/Word 排版稍後統一處理/);assert.match(html,/一般評分原則/);assert.match(html,/每道分題最多只扣1/);
 assert.equal((html.match(/data-complete-reference=/g)||[]).length,11);
 assert.equal((html.match(/data-key-question=/g)||[]).length,11);
 assert.equal(X.hasReference([{id:'dse2023-q10',year:2023},{id:'dse2024-q9',year:2024}]),false);
 for(const y of [2024,2025,2026])assert.match(X.referenceDownloads([{id:'dse'+y+'-q9'}]),new RegExp(y+'-complete-marking-reference\\.docx'));
});

test('2023 reference loads before renderer in both public entries without modifying student sample data',()=>{
 for(const entry of ['index.html','dist/index.html']){
  const html=fs.readFileSync(path.join(root,entry),'utf8');
  assert.ok(html.indexOf('dse2023-marking-reference.js')<html.indexOf('exam-export.js'));
  assert.match(html,/exam-export\.js\?v=20261202-2020-reference-batch17/);
 }
 const manifest=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2023-complete-reference-audit.json')));
 assert.deepEqual(manifest.completedQuestions,Array.from({length:17},(_,i)=>9+i));assert.deepEqual(manifest.pendingQuestions,[]);
 assert.equal(manifest.wordAvailable,false);assert.equal(fs.existsSync(path.join(root,'dist/worksheets/2023-complete-marking-reference.docx')),false);
});


test('2023 second batch preserves classifications, source differences and Q15 original four marks',()=>{
 assert.equal(q(15).marks,4);
 assert.match(R.questions['dse2023-q15'].notes.join(''),/誤植「6分」/);
 assert.match(R.questions['dse2023-q15'].notes.join(''),/定稿列1分/);
 const cells=n=>R.questions['dse2023-q'+n].blocks.filter(b=>b.kind==='table').flatMap(b=>b.rows.flatMap(r=>r.map(c=>norm(c.text)))).join('');
 for(const t of ['流動','形態萬千','難以捉摸','啟示生之虛幻','滋潤萬物'])assert.ok(cells(14).includes(t));
 assert.match(X.completeReferenceHTML(q(18)),/最高2分/);
 assert.match(X.completeReferenceHTML(q(19)),/原例 7/);
 assert.deepEqual(R.questions['dse2023-q16'].objectiveAnswers,q(16).answerParts.map(p=>p.answer));
 assert.equal(R.questions['dse2023-q17'].objectiveAnswer,q(17).answerParts[0].answer);
 assert.equal(R.questions['dse2023-q18'].meetingPages.length,34);
 assert.equal(R.questions['dse2023-q19'].meetingPages.length,25);
 const batch1=Object.values(R.questions).filter(r=>r.group===2).flatMap(r=>r.examples);assert.equal(batch1.length,22);
});

test('2023 whole year complete coverage includes all classical references',()=>{
 const c={window:{}};vm.runInNewContext(fs.readFileSync(path.join(root,'dist/dse2023-classical-data.js'),'utf8'),c);
 const all=[...qs,...JSON.parse(JSON.stringify(c.window.COACH_DSE2023_CLASSICAL_DATA.questions))];
 assert.equal(X.fullReferenceAvailable(all),true);
 const html=X.answerKeyHTML({teacher:true,questions:all,total:56,scope:{kind:'year'}});
 assert.doesNotMatch(html,/仍使用原有學習參考/);assert.match(html,/Word 排版稍後統一處理/);
 assert.equal((html.match(/data-complete-reference=/g)||[]).length,17);
});


test('2023 fourth-group complete reference retains all nested cells, source scores and objective answers',()=>{
 const c={window:{}};vm.runInNewContext(fs.readFileSync(path.join(root,'dist/dse2023-classical-data.js'),'utf8'),c);
 for(const q of c.window.COACH_DSE2023_CLASSICAL_DATA.questions.filter(q=>q.number<=23)){
  const r=R.questions[q.id];assert.deepEqual(r.objectiveAnswers||[r.objectiveAnswer],Array.from(q.answerParts,p=>p.answer));
 }
 const r=R.questions['dse2023-q24'];assert.equal(r.examples[7].score,1);assert.match(r.notes.join(''),/簡報第28張為0分/);
 const nested=r.blocks.find(b=>b.kind==='table'&&b.rows[0][1].text==='對寓意的理解');assert.ok(nested);assert.ok(nested.rows.some(row=>row.some(c=>c.rowSpan>1||c.colSpan>1)));
 const r25=R.questions['dse2023-q25'];assert.match(r25.notes.join(''),/欠相通之處/);assert.match(X.completeReferenceHTML({id:'dse2023-q25'}),/生養|生育|恩情/);
 assert.equal(r.meetingPages.length,27);assert.equal(r25.meetingPages.length,25);assert.equal(R.teacherGeneralPages.length,11);
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2023-complete-reference-audit.json')));
 assert.equal(a.batch3Coverage.sourceCJKCharacters,a.batch3Coverage.extractedCJKCharacters);assert.equal(a.batch3Coverage.examples,16);assert.equal(a.images,0);assert.equal(a.convertedSourcePages.length,350);
});
