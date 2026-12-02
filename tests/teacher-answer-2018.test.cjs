const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const R=require('../dist/dse2018-marking-reference.js'),A=require('../dist/dse2018-answer-analysis.js'),T=require('../dist/teacher-answer-page.js'),X=require('../dist/exam-export.js');
const c={window:{}};vm.createContext(c);for(const m of fs.readFileSync('index.html','utf8').matchAll(/src="dist\/([^"?]+)\?/g)){if(m[1]==='self-study-core.js')break;if(!m[1].startsWith('vendor/'))vm.runInContext(fs.readFileSync('dist/'+m[1],'utf8'),c);}const D=JSON.parse(JSON.stringify(c.window.SelfStudyData)),qs=D.questions.filter(q=>q.year===2018),norm=s=>s.replace(/<[^>]*>/g,'').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/\s/g,'');
test('2018 partial teacher collection exposes exactly four reviewed questions and pending routes',()=>{
 assert.deepEqual(R.completedQuestions,[9,10,11,12]);assert.equal(R.status,'partial');assert.equal(Object.keys(A.questions).length,4);assert.deepEqual(R.pendingQuestions,Array.from({length:14},(_,i)=>13+i));
 assert.match(T.pageHTML(D,2018,9,{teacher:true}),/4題 · 12分/);assert.match(T.pageHTML(D,2018,13,{teacher:true}),/仍在整理中/);assert.match(T.pageHTML(D,2018,9),/只供老師/);assert.doesNotMatch(T.pageHTML(D,2018,12),/data-short-example/);
 assert.equal(T.hasYear(2018),true);assert.equal(T.hasYear(2017),false);assert.equal(R.questions['dse2018-q1'],undefined);
});
test('2018 Q12 retains all 24 source groups and individual scoring explanations',()=>{
 const r=R.questions['dse2018-q12'],a=A.questions['dse2018-q12'],html=T.pageHTML(D,2018,12,{teacher:true});assert.equal(r.examples.length,24);assert.equal(a.shortAnswers.length,24);
 assert.deepEqual(r.examples.filter(e=>e.part==='i').map(e=>e.score),[2,2,1,0,0,0,0]);assert.deepEqual(r.examples.filter(e=>e.part==='ii').map(e=>e.score),[2,2,2,2,2,1,1,1,1,1,0,0,0,0,0,0,0]);
 for(const [i,e] of r.examples.entries()){const s=a.shortAnswers[i];assert.equal(s.sourceText,e.text);assert.equal(s.score,e.score);assert.equal(s.sourceId,e.id);assert.equal(s.sourceComment,e.comment);assert.ok(s.analysis.length>20);assert.ok(s.improve.length>10);assert.ok(norm(html).includes(norm(s.text)));assert.ok(html.includes('data-original-source="'+e.id+'"'));}
 assert.equal((html.match(/data-short-example=/g)||[]).length,24);assert.match(a.shortAnswers.find(e=>e.sourceIndex==='j').analysis,/不扣分/);assert.equal(a.shortAnswers.find(e=>e.sourceIndex==='j').score,1);assert.equal(a.shortAnswers.find(e=>e.sourceIndex==='l').score,0);assert.match(a.notices[0],/興奮期待.*0分/);
 const expected=['a. 習慣孤獨，沒有勇氣面對熱鬧的環境。','j. 時間已經來不及出席婚禮，其他人也怕氣氛不好而不想他出席，他並不受重視。','q. 婚禮的熱鬧讓他想起妻子離去的傷心回憶。'];for(const t of expected)assert.ok(r.examples.some(e=>e.text===t));
});
test('2018 raw criteria and source examples appear in teacher view and export, with pending learning fallback',()=>{
 for(const n of R.completedQuestions){const q=qs.find(q=>q.number===n),r=R.questions[q.id],html=norm(T.pageHTML(D,2018,n,{teacher:true})),exp=norm(X.completeReferenceHTML(q));for(const b of r.blocks){if(b.examples)continue;for(const t of b.kind==='table'?b.rows.flat().map(c=>c.text):[b.text]){assert.ok(html.includes(norm(t)),q.id+t);assert.ok(exp.includes(norm(t)),q.id+t);}}}
 const exp=X.answerKeyHTML({teacher:true,questions:qs,total:70,scope:{kind:'year',year:2018}});assert.equal((exp.match(/data-complete-reference=/g)||[]).length,4);assert.equal((exp.match(/data-source-example=/g)||[]).length,24);assert.match(exp,/仍使用原有學習參考/);assert.doesNotMatch(exp,/<img|undefined|\[object Object\]/);assert.equal(X.referenceDownloads(qs),'');
 assert.match(T.pageHTML(D,2018,9,{teacher:true}),/兩欄合共只得1分/);assert.equal(R.questions['dse2018-q9'].examples.length,0);assert.equal(qs.find(q=>q.number===9).coupledSegments.scoreByKey.ii,0);
});
test('2018 objective explanations cover original options while source limitation stays explicit',()=>{
 let count=0;for(const [n,key] of [[10,'D'],[11,'C']]){const q=qs.find(q=>q.number===n),a=A.questions[q.id],r=R.questions[q.id],html=T.pageHTML(D,2018,n,{teacher:true});assert.equal(q.answerParts[0].answer,key);assert.deepEqual(r.objectiveAnswers,[key]);assert.match(html,/未能重新下載/);for(const o of q.answerParts[0].choices){assert.ok(a.choices.answer[o.value].length>10);assert.ok(html.includes('data-choice-analysis="'+q.id+'-answer-'+o.value+'"'));count++;}}assert.equal(count,8);assert.match(A.questions['dse2018-q11'].choices.answer.C,/主次分明/);
 const json=JSON.parse(fs.readFileSync('dist/marking/2018/reference-text.json','utf8'));assert.deepEqual(json,R);
});
