const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'..'),A=require('../dist/dse2025-answer-analysis.js'),R=require('../dist/dse2025-marking-reference.js'),T=require('../dist/teacher-answer-page.js'),C=require('../dist/self-study-core.js');
const context={window:{}};vm.createContext(context);
for(const m of fs.readFileSync(path.join(root,'index.html'),'utf8').matchAll(/src="dist\/([^"?]+)\?/g)){if(m[1]==='self-study-core.js')break;if(!m[1].startsWith('vendor/'))vm.runInContext(fs.readFileSync(path.join(root,'dist',m[1]),'utf8'),context);}
const D=JSON.parse(JSON.stringify(context.window.SelfStudyData)),qs=D.questions.filter(q=>q.year===2025).sort((a,b)=>a.number-b.number),render=n=>T.pageHTML(D,2025,n,{teacher:true}),compact=t=>t.replace(/\s|<br>/g,'');
test('2025 teacher pages cover all 18 questions, 56 marks and 43 original long examples with independent analyses',()=>{
 assert.equal(qs.length,18);assert.equal(qs.reduce((s,q)=>s+q.marks,0),56);assert.deepEqual(Object.keys(A.questions),qs.map(q=>q.id));let count=0;
 for(const q of qs){const a=A.questions[q.id],html=render(q.number),examples=R.questions[q.id].examples.filter(e=>e.kind!=='short');assert.ok(a.focus&&a.answer);assert.match(html,new RegExp('data-answer-question="'+q.id+'"'));assert.equal(Object.keys(a.examples).length,examples.length);
  for(const e of examples){const exp=a.examples[e.index],card=html.split('data-answer-example="'+q.id+'-'+e.index+'"')[1].split('</article>')[0];for(const k of ['strength','judgement','improve'])assert.ok(exp[k].length>=8,q.id+':'+e.index+':'+k);assert.ok(compact(card).includes(compact(C.escapeHTML(e.text))),q.id+':'+e.index+' original text');assert.ok(compact(card).includes(compact(C.escapeHTML(e.comment))),q.id+':'+e.index+' original comment');assert.ok(card.includes('data-answer-score="'+e.score+'"'));count++;}
  assert.doesNotMatch(html,/<img|reference-original-pages|核卷用樣本/);
 }assert.equal(count,43);
});
test('Q25 uses its own 3-mark maximum and Q20 renders short parts before its 4-mark long part',()=>{
 const q25=render(25);assert.equal((q25.match(/aria-label="[0-3]分，滿分3分"/g)||[]).length,8);assert.doesNotMatch(q25,/滿分4分|data-score-filter="4"/);assert.equal((q25.match(/ta-score is-full/g)||[]).length,2);
 const q20=render(20);assert.ok(q20.indexOf('data-short-example="dse2025-q20-i-0"')<q20.indexOf('data-short-example="dse2025-q20-ii-0"'));assert.ok(q20.indexOf('data-short-example="dse2025-q20-ii-0"')<q20.indexOf('data-answer-example="dse2025-q20-1"'));assert.equal((q20.match(/aria-label="[0-4]分，滿分4分"/g)||[]).length,9);
});
test('all 14 numbered Q18 short examples retain their original part, text, score and comment without duplicate long cards',()=>{
 const a=A.questions['dse2025-q18'],html=render(18),es=R.questions['dse2025-q18'].examples;assert.equal(es.length,14);assert.equal(a.shortAnswers.length,20);
 for(const e of es){const s=a.shortAnswers.find(s=>s.sourceId===e.id);assert.ok(s);assert.equal(s.text,e.text);assert.equal(s.score,e.score);assert.equal(s.sourceComment,e.comment);assert.equal(s.part,e.id.startsWith('p3-')?'i':'iii');assert.ok(s.analysis.length>20&&s.improve.length>10);assert.equal((html.match(new RegExp('data-original-source="'+e.id+'"','g'))||[]).length,1);}
 assert.doesNotMatch(html,/data-answer-example=/);assert.match(html,/全部 20 則示例/);
 assert.match(a.shortAnswers.find(e=>e.sourceId==='p3-r5').analysis,/處境.*錯|錯.*處境/);assert.match(a.shortAnswers.find(e=>e.sourceId==='p4-r7').analysis,/處境.*錯|錯.*處境/);
});
test('113 short entries retain source score groups, including directions explicitly labeled as directions',()=>{
 const counts={11:17,16:27,18:20,19:7,20:42};let total=0;
 for(const [n,count] of Object.entries(counts)){const a=A.questions['dse2025-q'+n],html=render(+n);assert.equal(a.shortAnswers.length,count);for(const e of a.shortAnswers){const part=qs.find(q=>q.number===+n).answerParts.find(p=>p.key===e.part);assert.ok(part);assert.ok(Number.isInteger(e.score)&&e.score>=0&&e.score<=part.marks);assert.ok(e.analysis.length>15&&e.improve.length>10);assert.ok(html.includes(C.escapeHTML(e.text)));}total+=count;}
 assert.equal(total,113);
 const a11=A.questions['dse2025-q11'].shortAnswers;assert.deepEqual(a11.filter(e=>e.score===2).map(e=>e.text),['覺醒','醒覺','醒悟','省悟','覺悟','悔悟','自省']);
 const a16=A.questions['dse2025-q16'].shortAnswers;assert.equal(a16.find(e=>e.text==='霸氣和高崇').score,1);assert.equal(a16.find(e=>e.text==='霸氣和隨和').score,0);
 const dirs=A.questions['dse2025-q20'].shortAnswers.filter(e=>e.part==='ii');assert.equal(dirs.length,12);assert.ok(dirs.every(e=>/定稿.*方向/.test(e.sourceLabel)));assert.equal(dirs.find(e=>e.text==='應珍惜當下／及時行樂。').score,0);assert.match(render(20),/12項參考表述/);
});
test('44 objective options use original keys and each has an explanation',()=>{
 let count=0,parts=0;for(const q of qs){const html=render(q.number);for(const p of q.answerParts.filter(p=>p.kind==='choice')){assert.notEqual(p.answerVerified,false);parts++;for(const option of p.choices){assert.ok(A.questions[q.id].choices[p.key][option.value].length>15);const card=html.split('data-choice-analysis="'+q.id+'-'+p.key+'-'+option.value+'"')[1].split('</article>')[0];assert.ok(card.includes(C.choiceValues(p,p.answer).includes(option.value)?'>正確<':'>不選<'));count++;}}}assert.equal(parts,11);assert.equal(count,44);
});
test('Q19 character boundary, Q20 dependent marks and Q26 final-source discrepancy stay explicit',()=>{
 assert.match(A.questions['dse2025-q19'].focus,/首26字.*標點.*超出部分不評閱/);assert.match(A.questions['dse2025-q20'].focus,/錯或漏答仍評.*只重複已在.*得分.*不再給分/);
 const e=A.questions['dse2025-q26'].examples;assert.match(e['8'].judgement,/定稿給0分.*會議.*1分/);assert.match(e['7'].judgement,/只有.*沒有.*1分/);
 const html=render(26),card=html.split('data-answer-example="dse2025-q26-6"')[1].split('</article>')[0];assert.match(card,/原稿此例未另列評語/);assert.doesNotMatch(card,/對評價的理解欠準確/);
});
test('2025 data loads before renderer in both entries and remains teacher gated',()=>{
 assert.equal(T.hasYear(2025),true);assert.equal(T.hasYear(2026),true);assert.equal(T.hasYear(2023),false);assert.doesNotMatch(T.pageHTML(D,2025,12),/data-answer-example|可取之處/);assert.match(T.pageHTML(D,2025,12),/只供老師/);
 for(const file of ['index.html','dist/index.html']){const html=fs.readFileSync(path.join(root,file),'utf8');assert.ok(html.indexOf('dse2025-marking-reference.js')<html.indexOf('dse2025-answer-analysis.js'));assert.ok(html.indexOf('dse2025-answer-analysis.js')<html.indexOf('teacher-answer-page.js'));}
});
