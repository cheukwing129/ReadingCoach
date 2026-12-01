const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const R=require('../dist/dse2026-marking-reference.js'),X=require('../dist/exam-export.js'),C=require('../dist/self-study-core.js'),root=path.resolve(__dirname,'..');
const audit=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2026-complete-reference-audit.json'))),hash=b=>crypto.createHash('sha256').update(b).digest('hex');
test('2026 complete teacher reference includes all 18 original questions and all 41 numbered long examples',()=>{
 assert.deepEqual(Object.keys(R.questions),Array.from({length:18},(_,i)=>'dse2026-q'+(i+9)));
 const expected={9:[4,3,3,2,2,1,1,0],17:[4,4,3,2,1,0,0],18:[4,3,3,2,2,1,1,1,1,0,0],19:[4,3,3,2,1,0],26:[4,3,3,2,2,1,1,0,0]};
 for(const [number,scores]of Object.entries(expected))assert.deepEqual(R.questions['dse2026-q'+number].examples.map(e=>e.score),scores);
 assert.equal(Object.values(R.questions).reduce((n,r)=>n+r.examples.length,0),41);
 assert.equal(R.generalPrinciples.length,3);assert.match(R.generalPrinciples.join(''),/每道分題最多只扣1分/);
});
test('complete rendering preserves every original paragraph unique table cell and all original comments',()=>{
 for(const [id,r]of Object.entries(R.questions)){
  const html=X.completeReferenceHTML({id}),text=html.replace(/<[^>]+>/g,'').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'");
  for(const b of r.blocks){
   if(b.kind==='paragraph')assert.ok(text.includes(b.text),id+' source paragraph '+b.sourceBodyIndex);
   else if(b.rows[0][1].text!=='答案舉隅')for(const row of b.rows)for(const c of row)assert.ok(text.includes(c.text),id+' table cell '+b.sourceBodyIndex);
  }
  assert.equal((html.match(/data-source-example=/g)||[]).length,r.examples.length,id);
  for(const e of r.examples){assert.ok(text.includes(e.text),id+' example '+e.index);assert.ok(text.includes(e.comment),id+' comment '+e.index);}
 }
});
test('all original page images exist with verified hashes and use portable relative asset paths',()=>{
 assert.equal(audit.images,243);const unique=new Set();
 for(const r of Object.values(R.questions).flatMap(r=>[...r.originalPages,...r.meetingPages,...r.teacherPages]).concat(R.teacherGeneralPages)){
  const target=path.join(root,'dist',r.image);assert.ok(fs.existsSync(target),r.image);assert.equal(hash(fs.readFileSync(target)),r.sha256);unique.add(r.image);assert.match(r.image,/^marking\/2026\/[^/]+\.webp$/);
 }
 assert.equal(unique.size,audit.images);
});
test('missing original low-score examples and different answers at the same score remain in teacher output',()=>{
 for(const number of [9,17,18,19,26]){const r=R.questions['dse2026-q'+number];assert.ok(r.examples.some(e=>e.score===0));assert.ok(r.examples.filter(e=>e.score===3).length>1||r.examples.filter(e=>e.score===4).length>1);}
 const short=R.questions['dse2026-q25'].blocks.find(b=>b.kind==='table');assert.deepEqual(short.rows[1].map(c=>c.text.split('\n').filter(Boolean).length),[4,3,4]);
 assert.ok(X.completeReferenceHTML({id:'dse2026-q9'}).includes('一個猛漢還是一個盲童'));
 assert.ok(X.completeReferenceHTML({id:'dse2026-q26'}).includes('財物掉出')); // Preserve the actual candidate answer; never silently rewrite it.
 assert.match(X.completeReferenceHTML({id:'dse2026-q26'}),/例答可能含考生誤述/);
});
test('full-reference Word download is only offered for audited years and the actual DOCX exists',()=>{
 assert.match(X.referenceDownloads([{id:'dse2026-q9'}]),/2026-complete-marking-reference\.docx/);
 assert.equal(X.referenceDownloads([{id:'dse2023-q9'}]),'');assert.equal(X.referenceDownloads([]),'');
 const p=path.join(root,'dist/worksheets/2026-complete-marking-reference.docx');assert.ok(fs.statSync(p).size>20000);
 assert.equal(X.answerKeyHTML({teacher:false,questions:[{id:'dse2026-q9'}]}),'');
});
