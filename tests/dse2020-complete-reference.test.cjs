const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto');
const R=require('../dist/dse2020-marking-reference.js'),X=require('../dist/exam-export.js'),root=path.resolve(__dirname,'..'),c={window:{}};
for(const f of ['dse2020-data.js','dse2020-classical-data.js'])vm.runInNewContext(fs.readFileSync(path.join(root,'dist',f),'utf8'),c);
const qs=JSON.parse(JSON.stringify([...c.window.COACH_DSE2020_DATA.questions,...c.window.COACH_DSE2020_CLASSICAL_DATA.questions])),q=n=>qs.find(q=>q.number===n),norm=s=>String(s||'').replace(/[\uE000-\uF8FF]/g,'•').replace(/\s/g,'');
test('2020 Q8 retains both sets of nine source examples, segmentation alternatives and inline point annotations',()=>{
 assert.deepEqual(Object.keys(R.questions),[8,9,10].map(n=>'dse2020-q'+n));const r=R.questions['dse2020-q8'];assert.equal(r.examples.length,18);
 assert.deepEqual(r.examples.filter(e=>e.part==='iv').map(e=>e.score),[3,3,3,2,2,2,2,0,0]);assert.deepEqual(r.examples.filter(e=>e.part==='v').map(e=>e.score),[3,3,3,3,2,2,2,1,0]);
 const s=norm(X.completeReferenceHTML(q(8)));for(const t of ['第1至2段','第3至7╱8段','第8╱9至12段','若第8.(i)題答案錯誤或未有作答，仍須評改本分題','傷感(-1)','報夢的目的(1)而感到迷茫(0)','原h例1-1=0'])assert.ok(s.includes(t),t);
 assert.deepEqual(r.examples.find(e=>e.index==='iv-g').sourceUnderlines,['引入下文，回想寡言的父親掛念大陸老家。']);assert.equal(q(8).marks,9);
});
test('2020 Q10 preserves the cross-page e example, all ten scores and independent Q9 scoring',()=>{
 const r=R.questions['dse2020-q10'];assert.deepEqual(r.examples.map(e=>e.sourceIndex),'abcdefghij'.split(''));assert.deepEqual(r.examples.map(e=>e.score),[4,4,3,2,1,2,1,0,0,0]);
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
test('2020 coverage remains partial and provenance distinguishes native extraction from 2021 scan transcription',()=>{
 assert.equal(X.hasReference(qs),true);assert.equal(X.fullReferenceAvailable(qs),false);assert.equal(X.fullReferenceAvailable(qs.filter(q=>q.number<=10)),true);assert.equal(X.referenceDownloads(qs),'');assert.equal(X.hasReferenceImages(qs),false);assert.equal(X.completeReferenceHTML(q(11)),'');
 const html=X.answerKeyHTML({teacher:true,questions:qs,total:63,scope:{kind:'year'}});assert.match(html,/第8、9、10題已核對/);assert.match(html,/第11、12、13、14、15、16、17、18、19、20、21、22、23題仍使用原有學習參考/);assert.match(html,/Word 排版稍後統一處理/);
 const a=JSON.parse(fs.readFileSync(path.join(root,'docs/marking/dse2020-complete-reference-audit.json')));assert.deepEqual(a.completedQuestions,[8,9,10]);assert.equal(a.verification.sourceTextLayer,true);assert.equal(a.coverage.length,5);assert.ok(a.coverage.every(p=>p.bodyCJKMultisetMatches));assert.equal(a.verification.numberedLongExamples,28);assert.equal(a.images,0);assert.ok(a.coverage.find(p=>p.page===6).yMax<400);
 const hash=crypto.createHash('sha256').update(fs.readFileSync(path.join(root,a.transcript.path))).digest('hex');assert.equal(hash,a.transcript.sha256);assert.equal(fs.readdirSync(path.join(root,'dist/marking/2020')).some(f=>/\.(webp|png|jpg|docx)$/.test(f)),false);
 for(const f of ['index.html','dist/index.html']){const s=fs.readFileSync(path.join(root,f),'utf8');assert.ok(s.indexOf('dse2020-marking-reference.js')<s.indexOf('exam-export.js'));assert.match(s,/exam-export\.js\?v=20261202-2020-reference-batch1/);}
});
