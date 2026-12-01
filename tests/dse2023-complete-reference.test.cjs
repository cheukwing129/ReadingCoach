const {test}=require('node:test'),assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm');
const R=require('../dist/dse2023-marking-reference.js'),X=require('../dist/exam-export.js');
const root=path.resolve(__dirname,'..'),w={window:{}};
vm.runInNewContext(fs.readFileSync(path.join(root,'dist/dse2023-data.js'),'utf8'),w);
const qs=JSON.parse(JSON.stringify(w.window.COACH_DSE2023_DATA.questions));
const q=n=>qs.find(q=>q.number===n),norm=s=>String(s).replace(/[\uE000-\uF8FF]/g,'•').replace(/\s/g,'');

test('2023 first batch contains every final numbered example, retaining same-score alternatives and original scores',()=>{
 assert.deepEqual(Object.keys(R.questions),[9,10,11,12,13].map(n=>'dse2023-q'+n));
 assert.equal(Object.values(R.questions).flatMap(r=>r.examples).length,22);
 for(const [n,scores]of Object.entries({10:[4,3,2,1,1,1,0],11:[3,2,2,1,1,1,1,0,0],12:[4,3,2,2,1,0]})){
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

test('2023 retains all 119 original and meeting images, including handwriting and slide conversion provenance',()=>{
 const images=Object.values(R.questions).flatMap(r=>[...r.originalPages,...r.meetingPages,...r.teacherPages]);
 const unique=new Map(images.map(p=>[p.image,p]));assert.equal(unique.size,119);
 for(const p of unique.values()){
  assert.match(p.image,/^marking\/2023\/[^/]+\.webp$/);
  const hash=crypto.createHash('sha256').update(fs.readFileSync(path.join(root,'dist',p.image))).digest('hex');
  assert.equal(hash,p.sha256,p.image);
 }
 const slides=images.filter(p=>p.file==='brief2.pdf');assert.equal(slides.length,85);
 assert.ok(slides.every(p=>p.originalFile==='brief2.pptx'&&p.slide===p.page));
});

test('2023 partial year shows precise coverage, keeps later questions accessible and exposes no deferred Word link',()=>{
 assert.equal(X.fullReferenceAvailable(qs),false);assert.equal(X.hasReference(qs),true);
 assert.equal(X.referenceDownloads(qs),'');assert.equal(X.referenceDownloads([q(10)]),'');
 assert.equal(X.completeReferenceHTML(q(14)),'');
 const html=X.answerKeyHTML({teacher:true,questions:qs,total:40,scope:{kind:'year'}});
 assert.match(html,/第9、10、11、12、13題已核對/);assert.match(html,/第14、15、16、17、18、19題仍使用原有學習參考/);
 assert.match(html,/Word 排版稍後統一處理/);assert.match(html,/一般評分原則/);assert.match(html,/每道分題最多只扣1/);
 assert.equal((html.match(/data-complete-reference=/g)||[]).length,5);
 assert.equal((html.match(/data-key-question=/g)||[]).length,11);
 assert.equal(X.hasReference([{id:'dse2023-q10',year:2023},{id:'dse2024-q9',year:2024}]),false);
 for(const y of [2024,2025,2026])assert.match(X.referenceDownloads([{id:'dse'+y+'-q9'}]),new RegExp(y+'-complete-marking-reference\\.docx'));
});

test('2023 reference loads before renderer in both public entries without modifying student sample data',()=>{
 for(const entry of ['index.html','dist/index.html']){
  const html=fs.readFileSync(path.join(root,entry),'utf8');
  assert.ok(html.indexOf('dse2023-marking-reference.js')<html.indexOf('exam-export.js'));
  assert.match(html,/exam-export\.js\?v=20261201-2023-reference-batch1/);
 }
 const manifest=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2023-complete-reference-audit.json')));
 assert.deepEqual(manifest.completedQuestions,[9,10,11,12,13]);assert.deepEqual(manifest.pendingQuestions,Array.from({length:12},(_,i)=>14+i));
 assert.equal(manifest.wordAvailable,false);assert.equal(fs.existsSync(path.join(root,'dist/worksheets/2023-complete-marking-reference.docx')),false);
});
