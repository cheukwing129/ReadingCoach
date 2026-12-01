const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const R=require('../dist/dse2025-marking-reference.js'),X=require('../dist/exam-export.js'),root=path.resolve(__dirname,'..'),hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const norm=s=>String(s).replace(/[\uE000-\uF8FF]/g,'•').replace(/\s/g,'');
test('2025 preserves all 43 numbered long examples and 14 numbered short examples at their original scores',()=>{
 assert.deepEqual(Object.keys(R.questions),Array.from({length:18},(_,i)=>'dse2025-q'+(i+9)));
 const rows=Object.values(R.questions).flatMap(r=>r.examples);assert.equal(rows.filter(e=>e.kind==='long').length,43);assert.equal(rows.filter(e=>e.kind==='short').length,14);
 for(const [n,scores]of Object.entries({12:[4,4,3,2,2,1,1,1,0],13:[4,4,3,3,2,2,1,1,0],20:[4,4,3,2,2,2,1,1,0],25:[3,3,2,2,1,1,0,0],26:[4,3,2,2,1,1,1,0]}))assert.deepEqual(R.questions['dse2025-q'+n].examples.map(e=>e.score),scores);
});
test('PDF page tables render their own examples once without duplicating all question examples on every continued table',()=>{
 for(const [id,r]of Object.entries(R.questions)){
  const html=X.completeReferenceHTML({id}),plain=html.replace(/<[^>]+>/g,'').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'");
  const ids=[...html.matchAll(/data-source-example="([^"]+)"/g)].map(m=>m[1]);assert.equal(ids.length,r.examples.length,id);assert.equal(new Set(ids).size,ids.length,id);
  for(const b of r.blocks){
   if(b.kind==='paragraph')assert.ok(norm(plain).includes(norm(b.text)),id+' page '+b.sourcePage);
   else if(!b.examples)for(const row of b.rows)for(const c of row)assert.ok(norm(plain).includes(norm(c.text)),id+' cell page '+b.sourcePage);
  }
  for(const e of r.examples){assert.ok(norm(plain).includes(norm(e.text)),id+' answer '+e.id);assert.ok(norm(plain).includes(norm(e.comment)),id+' comment '+e.id);}
 }
});
test('all 314 source images are present with matching hashes including handwritten supplements and objective keys',()=>{
 const rows=Object.values(R.questions).flatMap(r=>[...r.originalPages,...r.meetingPages,...r.teacherPages]).concat(R.teacherGeneralPages),unique=new Set();
 for(const r of rows){assert.match(r.image,/^marking\/2025\/[^/]+\.webp$/);assert.equal(hash(fs.readFileSync(path.join(root,'dist',r.image))),r.sha256);unique.add(r.image);}
 assert.equal(unique.size,314);assert.ok(rows.some(r=>r.file==='objective.pdf'));
});
test('source conflicts and non-equivalent score conditions remain explicit and the 2026 reference still resolves independently',()=>{
 const html=X.completeReferenceHTML({id:'dse2025-q26'});assert.match(html,/定稿第9頁/);assert.match(html,/簡報第52頁/);assert.match(html,/保留0分/);
 assert.match(X.referenceDownloads([{id:'dse2025-q9'}]),/2025-complete-marking-reference\.docx/);assert.match(X.referenceDownloads([{id:'dse2026-q9'}]),/2026-complete-marking-reference\.docx/);assert.match(X.referenceDownloads([{id:'dse2024-q9'}]),/2024-complete-marking-reference\.docx/);assert.equal(X.referenceDownloads([{id:'dse2025-q9'},{id:'dse2026-q9'}]),'');
 for(const n of [11,16,19,20])assert.ok(R.questions['dse2025-q'+n].blocks.length>0);
 assert.equal(X.completeReferenceHTML({id:'dse2026-q9'}).match(/data-source-example=/g).length,8);
});
