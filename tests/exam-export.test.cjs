const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const X=require('../dist/exam-export.js'),C=require('../dist/self-study-core.js'),root=path.resolve(__dirname,'..'),ctx={window:{}};
vm.createContext(ctx);
for(const m of fs.readFileSync(path.join(root,'index.html'),'utf8').matchAll(/src="dist\/([^"?]+)\?/g)){
 if(/vendor|self-study-app|self-study-core|year-access|reading-support|exam-export|teacher-answer-page/.test(m[1]))continue;
 vm.runInContext(fs.readFileSync(path.join(root,'dist',m[1]),'utf8'),ctx);
}
const D=JSON.parse(JSON.stringify(ctx.window.SelfStudyData)),S=JSON.parse(JSON.stringify(ctx.window.SELF_STUDY_SAMPLES)),q=id=>D.questions.find(q=>q.id===id);
function completed(questions){return Object.fromEntries(questions.map(q=>[q.id,{...C.draft(),answers:Object.fromEntries(q.answerParts.map(p=>[p.key,p.kind==='choice'?p.answer:p.segment?(p.segment.entry==='start'?String(p.segment.accepted[0][0]):p.segment.accepted[0].join('至')):'這是學生自己的答案。']))}]));}
test('preflight checks each written and choice part, independently of learning completion',()=>{
 const x=q('dse2024-q12'),drafts={[x.id]:{completed:true,answers:{i:'D',ii:'  '}}};
 assert.deepEqual(X.missing([x],drafts).map(r=>r.key),['ii']);drafts[x.id].completed=false;drafts[x.id].answers.ii='A';assert.equal(X.missing([x],drafts).length,0);
 drafts[x.id].answers.ii='invalid';assert.equal(X.missing([x],drafts).length,1);
});
test('year and article selection preserve original numbering and do not include other years',()=>{
 assert.deepEqual(X.questionsFor(D,{kind:'year',year:2024}).map(q=>q.number),Array.from({length:19},(_,i)=>i+9));
 assert.deepEqual(X.questionsFor(D,{kind:'article',id:'dse2024-fansheng'}).map(q=>q.number),Array.from({length:12},(_,i)=>i+9));
 assert.equal(X.build(D,{kind:'year',year:2099},{},S).ready,false);
});
test('known correct and incorrect choices, partial short answers, and unknown free answers remain distinct',()=>{
 const a=q('dse2024-q12'),d={answers:{i:'D',ii:'D'}};
 assert.equal(X.assessment(a,a.answerParts[0],d,S,{}).score,1);assert.equal(X.assessment(a,a.answerParts[1],d,S,{}).score,0);
 const b=q('dse2024-q17'),p=b.answerParts[0];
 assert.equal(X.assessment(b,p,{answers:{answer:'堅毅'}},S,{}).score,2);
 assert.equal(X.assessment(b,p,{answers:{answer:'不屈'},selfGrades:{answer:2}},S,{}).status,'manual');
 assert.equal(X.assessment(b,p,{answers:{answer:'十分樂觀'}},S,{}).score,0);
 const c=q('dse2024-q15');assert.equal(X.assessment(c,c.answerParts[0],{answers:{answer:S[c.id].answer[0].text}},S,{}).status,'manual');
});
test('multiple choice accepts optional selections and never assigns marks to unverified keys',()=>{
 const x=q('dse2015-q7'),p=x.answerParts.find(p=>p.multiple);
 for(const set of p.acceptedAnswers)assert.equal(X.assessment(x,p,{answers:{[p.key]:set.join('、')}},S,{}).score,2);
 assert.equal(X.assessment(x,{...p,answerVerified:false},{answers:{[p.key]:p.answer}},S,{}).status,'manual');
});
test('IR, unresolved prerequisites, duplicate traits and cross-question conditions use current drafts',()=>{
 const a=q('dse2016-q1'),p=a.answerParts.find(p=>p.assessmentDependency);const d={answers:{[p.key]:'學生答案',[p.assessmentDependency.key]:'99至100'}};
 assert.equal(X.assessment(a,p,d,S,{}).status,'ir');
 const b=q('dse2026-q14'),drafts={[b.id]:{answers:{i:'真誠',ii:'誠實'}}};
 const scores=b.answerParts.map(p=>X.assessment(b,p,drafts[b.id],S,drafts));assert.equal(scores[0].score,2);assert.equal(scores[1].score,0);
 const c=q('dse2013-q10'),part=c.answerParts[0],known=S[c.id][part.key].find(s=>s.explainedMethods?.length===1&&s.explainedMethods[0]==='C');
 assert.ok(known);{const all={[c.id]:{answers:{[part.key]:known.text}},'dse2013-q9':{answers:{answer:'C'}}};assert.equal(X.assessment(c,part,all[c.id],S,all).score,0);}
});
test('all years render each original question and every answer exactly once, without changing drafts',()=>{
 for(const year of [...new Set(D.articles.map(a=>a.year))]){
  const scope={kind:'year',year},qs=X.questionsFor(D,scope),drafts=completed(qs),before=JSON.stringify(drafts),m=X.build(D,scope,drafts,S),html=X.paperHTML(m,{name:'<script>學生</script>',date:'2026/10/16'});
  assert.equal(m.ready,true,year);assert.equal((html.match(/data-export-question=/g)||[]).length,qs.length);
  assert.equal((html.match(/data-export-answer=/g)||[]).length,qs.reduce((s,q)=>s+q.answerParts.length,0));
  assert.equal(m.total,qs.reduce((s,q)=>s+q.marks,0));assert.ok(m.autoScore<=m.autoMax&&m.autoMax<=m.total,year);
  assert.equal(JSON.stringify(drafts),before);assert.ok(html.includes('&lt;script&gt;學生&lt;/script&gt;'));assert.ok(!html.includes('<script>'));
 }
});
test('long answers are preserved in full, merged cells survive, and unfinished papers cannot render',()=>{
 const qs=X.questionsFor(D,{kind:'year',year:2018}),drafts=completed(qs),answer='極長作答段落。\n'.repeat(400)+'最後一句';drafts['dse2018-q26'].answers.ii=answer;
 const m=X.build(D,{kind:'year',year:2018},drafts,S),html=X.paperHTML(m);assert.ok(html.includes(answer));assert.match(html,/colspan="2"/);
 delete drafts['dse2018-q26'].answers.ii;assert.equal(X.paperHTML(X.build(D,{kind:'year',year:2018},drafts,S)),'');
});

test('article exports include both source texts when a question compares passages',()=>{
 const scope={kind:'article',id:'dse2021-train'},qs=X.questionsFor(D,scope),model=X.build(D,scope,completed(qs),S);
 assert.equal(model.articles.length,1);assert.equal(model.readingArticles.length,2);assert.equal((X.paperHTML(model,{includePassages:true}).match(/class="exam-passage"/g)||[]).length,2);
});
test('only explicit teacher access permits incomplete exports and blank answers never get zero marks',()=>{
 const scope={kind:'year',year:2024},student=X.build(D,scope,{},S),teacher=X.build(D,scope,{},S,{teacher:true});
 assert.equal(student.ready,false);assert.equal(X.paperHTML(student,{teacher:true}),'');
 assert.equal(X.build(D,scope,{},S,{teacher:'true'}).ready,false);
 assert.equal(teacher.ready,true);assert.equal(teacher.autoMax,0);assert.equal(teacher.autoScore,0);assert.equal(teacher.manual,0);
 const html=X.paperHTML(teacher);assert.match(html,/教師測試導出/);assert.match(html,/（未作答）/);
 assert.equal((html.match(/data-export-answer=/g)||[]).length,teacher.missing.length);assert.doesNotMatch(html,/自動批改：0/);
 assert.equal(X.build(D,{kind:'year',year:2099},{},S,{teacher:true}).ready,false);
 const partial={'dse2024-q12':{answers:{i:'D'}}},m=X.build(D,scope,partial,S,{teacher:true});
 assert.equal(m.autoMax,1);assert.equal(m.autoScore,1);assert.equal(m.rows.find(r=>r.q.id==='dse2024-q12').parts[1].result.status,'missing');
});

test('generated blanks are continuous borders and never rewrite student answer text',()=>{
 const blank=X.solidBlanks('<strong data-id="a_b">第＿＿至____段</strong>');assert.match(blank,/data-id="a_b"/);assert.equal((blank.match(/class="exam-blank"/g)||[]).length,2);assert.doesNotMatch(blank.replace(/<[^>]*>/g,''),/[＿_]/);
 for(const year of [...new Set(D.questions.map(q=>q.year))]){const html=X.paperHTML(X.build(D,{kind:'year',year},{},S,{teacher:true}));assert.doesNotMatch(html.replace(/<[^>]*>/g,''),/＿|__/,String(year));}
 const scope={kind:'article',id:'dse2024-fansheng'},drafts=completed(X.questionsFor(D,scope));drafts['dse2024-q15'].answers.answer='學生__原樣保留＿';assert.ok(X.paperHTML(X.build(D,scope,drafts,S)).includes('學生__原樣保留＿'));
});

test('teacher answer keys include every question and part in numerical order without student drafts',()=>{
 for(const year of [...new Set(D.questions.map(q=>q.year))]){
  const scope={kind:'year',year},drafts=completed(X.questionsFor(D,scope)),before=JSON.stringify(drafts);
  const first=drafts[Object.keys(drafts)[0]];first.answers[Object.keys(first.answers)[0]]='PRIVATE_STUDENT_DRAFT';
  const seeded=JSON.stringify(drafts),m=X.build(D,scope,drafts,S,{teacher:true}),html=X.answerKeyHTML(m,{date:'2026/12/01'});
  assert.deepEqual([...html.matchAll(/data-key-question="([^"]+)"/g)].map(m=>m[1]),m.questions.map(q=>q.id));
  assert.equal((html.match(/data-reference-answer=/g)||[]).length,m.questions.reduce((n,q)=>n+q.answerParts.length,0));
  assert.doesNotMatch(html,/PRIVATE_STUDENT_DRAFT|暫未收錄答案/);assert.equal(JSON.stringify(drafts),seeded);
  assert.equal(X.answerKeyHTML(X.build(D,scope,{},S)), '');
  assert.ok(before.length>0);
 }
});
test('direct references preserve accepted answers, all full-mark viewpoints, bands and format limits',()=>{
 const short=X.referenceHTML(q('dse2024-q17'));assert.match(short,/堅毅／堅韌/);assert.match(short,/兩字詞/);assert.match(short,/錯別字扣1分/);
 const long=X.referenceHTML(q('dse2024-q15'));assert.match(long,/滿分例答（4分）/);assert.match(long,/經歷長期的困頓/);assert.match(long,/中上品/);
 const multi=q('dse2015-q7'),part=multi.answerParts.find(p=>p.multiple),html=X.referenceHTML(multi);
 for(const set of part.acceptedAnswers)for(const v of set)assert.ok(html.includes(v));
 const unverified={...q('dse2024-q9'),answerParts:q('dse2024-q9').answerParts.map(p=>({...p,answerVerified:false}))};assert.match(X.referenceHTML(unverified),/尚未核實/);
 const injected={...q('dse2024-q17'),official:[{key:'answer',answers:['<script>alert(1)</script>'],criteria:[]}]};assert.doesNotMatch(X.referenceHTML(injected),/<script>/);assert.match(X.referenceHTML(injected),/&lt;script&gt;/);
});
