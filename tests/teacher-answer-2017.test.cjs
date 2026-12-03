const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const R=require('../dist/dse2017-marking-reference.js'),A=require('../dist/dse2017-answer-analysis.js'),T=require('../dist/teacher-answer-page.js'),X=require('../dist/exam-export.js');
const c={window:{}};vm.createContext(c);for(const m of fs.readFileSync('index.html','utf8').matchAll(/src="dist\/([^"?]+)\?/g)){if(m[1]==='self-study-core.js')break;if(!m[1].startsWith('vendor/'))vm.runInContext(fs.readFileSync('dist/'+m[1],'utf8'),c);}const D=JSON.parse(JSON.stringify(c.window.SelfStudyData)),qs=D.questions.filter(q=>q.year===2017),norm=s=>s.replace(/<[^>]*>/g,'').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/\s/g,'');
test('2017 first batch exposes six teacher pages worth 31 marks with honest pending state and student gate',()=>{
 assert.deepEqual(R.completedQuestions,[1,2,3,4,5,6]);assert.deepEqual(R.pendingQuestions,Array.from({length:15},(_,i)=>i+7));assert.equal(R.status,'partial');assert.equal(T.hasYear(2017),true);assert.equal(T.hasYear(2016),false);assert.equal(Object.keys(A.questions).length,6);
 for(let n=1;n<=6;n++){const html=T.pageHTML(D,2017,n,{teacher:true});assert.match(html,/6題 · 31分/);assert.ok(html.includes('data-answer-question="dse2017-q'+n+'"'));assert.doesNotMatch(html,/<img|undefined|\[object Object\]/);assert.match(T.pageHTML(D,2017,n),/只供老師/);}
 assert.match(T.pageHTML(D,2017,7,{teacher:true}),/仍在整理/);assert.match(T.pageHTML(D,2017,22,{teacher:true}),/找不到/);
});
test('2017 keeps all 56 original examples, their per-part scores, comments and individual analyses',()=>{
 const expect={1:{v:[3,3,3,3,2,2,2,2,2,1,2,1,0],vi:[3,3,3,3,3,3,2,2,2,1,1,1,1,1,0]},2:{ii:[3,3,3,3,3,3,2,2,2,2,2,2,1,0]},3:{ii:[3,3,3,2,2,2,2,2,0,0,0,0,0,0]}};let count=0;
 for(const [n,parts] of Object.entries(expect)){const id='dse2017-q'+n,r=R.questions[id],a=A.questions[id],html=T.pageHTML(D,2017,+n,{teacher:true});for(const [part,scores] of Object.entries(parts)){assert.deepEqual(r.examples.filter(e=>e.part===part).map(e=>e.score),scores);}
  for(const e of r.examples){assert.ok(norm(html).includes(norm(e.text)),e.id);assert.ok(norm(html).includes(norm(e.comment)),e.id);const card=html.split('data-answer-example="'+id+'-'+e.index+'"')[1].split('</article>')[0];assert.ok(card.includes('滿分3分'));assert.ok(card.includes('data-answer-score="'+e.score+'"'));for(const key of ['strength','judgement','improve'])assert.ok(a.examples[e.index][key].length>8,e.id+key);count++;}}
 assert.equal(count,56);assert.equal(R.questions['dse2017-q3'].examples.some(e=>e.score===1),false);
 assert.match(A.questions['dse2017-q2'].examples['ii-n'].judgement,/原.*0分/);assert.match(R.questions['dse2017-q2'].examples.find(e=>e.sourceIndex==='k').text,/頭髮後/);assert.match(R.questions['dse2017-q1'].examples.find(e=>e.index==='vi-m').text,/寄遇/);
});
test('2017 retains scoring dependency exceptions and source inconsistency without silently changing grades',()=>{
 const q1=qs.find(q=>q.number===1),q3=qs.find(q=>q.number===3),a1=A.questions[q1.id],a3=A.questions[q3.id];
 assert.deepEqual(q1.answerParts.find(p=>p.key==='v').assessmentDependency,{key:'ii',kind:'segment',missing:'unassessed',incorrect:'zero'});assert.match(a1.notices[0],/漏填分段.*IR/);assert.match(a1.notices[2],/滿分3分.*表面不一致/);assert.equal(R.questions[q1.id].examples.find(e=>e.index==='v-d').score,3);
 assert.equal(q3.answerParts[0].exactChars,3);assert.deepEqual(q3.answerParts[1].assessmentDependency.exceptions,['西樂器']);assert.match(a3.examples['ii-c'].judgement,/3分.*0分.*IR/);assert.match(a3.examples['ii-d'].judgement,/結果.*未解釋/);assert.match(a3.examples['ii-g'].judgement,/2分.*誤改為0分/);assert.match(a3.notices[1],/沒有獨立1分/);
 assert.match(T.pageHTML(D,2017,3,{teacher:true}),/管弦樂.*手寫/);
});
test('2017 native objective sheet keys and all 29 original options receive aligned explanations',()=>{
 const expected={2:['B'],4:['正確','錯誤'],5:['C'],6:['B','E','C']};let count=0;
 for(const [n,keys] of Object.entries(expected)){const q=qs.find(q=>q.number===+n),a=A.questions[q.id],html=T.pageHTML(D,2017,+n,{teacher:true});assert.deepEqual(q.answerParts.filter(p=>p.kind==='choice').map(p=>p.answer),keys);for(const p of q.answerParts.filter(p=>p.kind==='choice'))for(const o of p.choices){assert.ok(a.choices[p.key][o.value].length>15);assert.ok(html.includes('data-choice-analysis="'+q.id+'-'+p.key+'-'+o.value+'"'));count++;}assert.ok(R.questions[q.id].blocks.some(b=>b.sourceFile==='objective.pdf'&&b.sourcePage===1));}
 assert.equal(count,29);assert.match(A.questions['dse2017-q6'].choices.ii.B,/幸福/);assert.match(A.questions['dse2017-q5'].choices.answer.D,/沒有嫩芽/);
});
test('2017 export retains every converted rule and all 56 examples exactly once while later questions use learning fallback',()=>{
 let total=0;for(const n of R.completedQuestions){const q=qs.find(q=>q.number===n),r=R.questions[q.id],teacher=norm(T.pageHTML(D,2017,n,{teacher:true})),exp=X.completeReferenceHTML(q),plain=norm(exp);for(const b of r.blocks.filter(b=>!b.examples))for(const t of b.kind==='table'?b.rows.flat().map(c=>c.text):[b.text]){assert.ok(teacher.includes(norm(t)),q.id+t);assert.ok(plain.includes(norm(t)),q.id+t);}
  const ids=[...exp.matchAll(/data-source-example="([^"]+)"/g)].map(m=>m[1]);assert.equal(ids.length,r.examples.length);assert.equal(new Set(ids).size,ids.length);for(const e of r.examples){assert.ok(plain.includes(norm(e.text)));assert.ok(plain.includes(norm(e.comment)));if(e.scoreMethod)assert.ok(plain.includes(norm(e.scoreMethod)));total++;}}
 assert.equal(total,56);const exp=X.answerKeyHTML({teacher:true,questions:qs,total:90,scope:{kind:'year',year:2017}});assert.equal((exp.match(/data-complete-reference=/g)||[]).length,6);assert.equal((exp.match(/data-source-example=/g)||[]).length,56);assert.match(exp,/第7、8.*仍使用原有學習參考/);assert.match(exp,/表面不一致/);assert.doesNotMatch(exp,/<img|undefined|\[object Object\]/);assert.equal(X.referenceDownloads(qs),'');
});
test('2017 versioned transcription reproduces text-only canonical reference without independent sample dependencies',()=>{
 const S=JSON.parse(fs.readFileSync('docs/marking/2017-batch1-transcription.json','utf8')),J=JSON.parse(fs.readFileSync('dist/marking/2017/reference-text.json','utf8'));assert.deepEqual(S.reference,R);assert.deepEqual(S.analysis,A);assert.deepEqual(J,R);assert.equal(R.sources.length,3);assert.ok(R.sources.every(s=>/^[a-f0-9]{64}$/.test(s.sha256)));assert.equal(R.verification.scannedVisualPages['mark2.pdf'].join(','),'3,4,5,6,7');assert.doesNotMatch(JSON.stringify(R),/data:image|reference-original-pages|考生答題_第二組樣本/);
});
