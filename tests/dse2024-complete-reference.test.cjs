const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const R=require('../dist/dse2024-marking-reference.js'),X=require('../dist/exam-export.js'),root=path.resolve(__dirname,'..'),hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const norm=s=>String(s).replace(/[\uE000-\uF8FF]/g,'•').replace(/\s/g,'');
test('2024 preserves all 43 long examples, original scores and the complete cross-page second example',()=>{
 assert.deepEqual(Object.keys(R.questions),Array.from({length:19},(_,i)=>'dse2024-q'+(i+9)));
 assert.equal(Object.values(R.questions).flatMap(r=>r.examples).length,43);
 for(const [n,scores]of Object.entries({13:[4,4,4,3,3,2,2,2,1,0],15:[4,4,3,2,2,1,1,0,0],20:[4,4,4,3,3,2,1,1,0,0],24:[3,3,2,1,0,0,0],27:[3,2,2,1,1,1,0]})){
  const es=R.questions['dse2024-q'+n].examples;assert.deepEqual(es.map(e=>e.score),scores);assert.deepEqual(es.map(e=>e.index),Array.from({length:es.length},(_,i)=>i+1));
 }
 const e=R.questions['dse2024-q20'].examples[1];assert.match(e.text,/百年，冒雪而來/);assert.match(e.text,/不是可以獨力/);assert.deepEqual(e.continuationPages,[9]);
});
test('every 2024 source paragraph, unique cell, example and comment renders without duplicates',()=>{
 for(const [id,r]of Object.entries(R.questions)){
  const html=X.completeReferenceHTML({id}),plain=html.replace(/<[^>]+>/g,'').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'");
  const ids=[...html.matchAll(/data-source-example="([^"]+)"/g)].map(m=>m[1]);assert.equal(ids.length,r.examples.length,id);assert.equal(new Set(ids).size,ids.length,id);
  for(const b of r.blocks){
   const texts=b.kind==='paragraph'?[b.text]:b.examples?b.examples.flatMap(e=>[e.text,e.comment]):b.rows.flatMap(row=>row.map(c=>c.text));
   for(const text of texts)assert.ok(norm(plain).includes(norm(text)),id+' page '+b.sourcePage+' '+text.slice(0,20));
  }
 }
 const q23=R.questions['dse2024-q23'];assert.ok(q23.blocks.some(b=>b.kind==='table'&&b.rows[0][0].text==='字詞'));
});
test('all 291 original images are intact including sample score keys and G–J verification samples',()=>{
 const rows=Object.values(R.questions).flatMap(r=>[...r.originalPages,...r.meetingPages,...r.teacherPages]).concat(R.teacherGeneralPages),unique=new Set();
 for(const r of rows){assert.match(r.image,/^marking\/2024\/[^/]+\.webp$/);assert.equal(hash(fs.readFileSync(path.join(root,'dist',r.image))),r.sha256);unique.add(r.image);}
 assert.equal(unique.size,291);
 for(const file of ['sampleScores.pdf','checkSamples.pdf','analysis.pdf','objective.pdf'])assert.ok(rows.some(r=>r.file===file));
});
test('2024 Word downloads, local browser globals and both deployment entry points resolve by year',()=>{
 assert.match(X.referenceDownloads([{id:'dse2024-q9'}]),/2024-complete-marking-reference\.docx/);
 for(const y of [2024,2025,2026])assert.match(X.referenceDownloads([{id:'dse'+y+'-q9'}]),new RegExp(y+'-complete-marking-reference\\.docx'));
 assert.equal(X.referenceDownloads([{id:'dse2024-q9'},{id:'dse2025-q9'}]),'');
 assert.match(X.completeReferenceHTML({id:'dse2024-q27'}),/最高可入中品/);
 for(const entry of ['index.html','dist/index.html']){
  const html=fs.readFileSync(path.join(root,entry),'utf8');
  assert.ok(html.indexOf('dse2024-marking-reference.js')<html.indexOf('exam-export.js'));assert.match(html,/2026120[12]-202[0123]-(?:reference-batch\d+|text-only|complete-text)/);
 }
});
