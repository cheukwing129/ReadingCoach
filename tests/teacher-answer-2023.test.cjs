const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'..'),A=require('../dist/dse2023-answer-analysis.js'),R=require('../dist/dse2023-marking-reference.js'),T=require('../dist/teacher-answer-page.js'),C=require('../dist/self-study-core.js');
const c={window:{}};vm.createContext(c);for(const m of fs.readFileSync(path.join(root,'index.html'),'utf8').matchAll(/src="dist\/([^"?]+)\?/g)){if(m[1]==='self-study-core.js')break;if(!m[1].startsWith('vendor/'))vm.runInContext(fs.readFileSync(path.join(root,'dist',m[1]),'utf8'),c);}
const D=JSON.parse(JSON.stringify(c.window.SelfStudyData)),qs=D.questions.filter(q=>q.year===2023).sort((a,b)=>a.number-b.number),render=n=>T.pageHTML(D,2023,n,{teacher:true}),compact=t=>t.replace(/\s/g,''),plain=t=>t.replace(/<[^>]+>/g,'').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'"),norm=t=>t.replace(/[\s\uE000-\uF8FF−-]/g,'');
test('2023 teacher pages cover 17 questions, 56 marks and all 58 original long examples with independent analyses',()=>{
 assert.equal(qs.length,17);assert.equal(qs.reduce((s,q)=>s+q.marks,0),56);assert.deepEqual(Object.keys(A.questions),qs.map(q=>q.id));let count=0;
 for(const q of qs){const a=A.questions[q.id],html=render(q.number),es=R.questions[q.id].examples;assert.ok(a.focus&&a.answer);assert.ok(html.includes('data-answer-question="'+q.id+'"'));assert.equal(Object.keys(a.examples).length,es.length);
  for(const e of es){const card=html.split('data-answer-example="'+q.id+'-'+e.index+'"')[1].split('</article>')[0];assert.ok(norm(plain(card)).includes(norm(e.text)),q.id+':'+e.index+' original');assert.ok(norm(plain(card)).includes(norm(e.comment)),q.id+':'+e.index+' comment');assert.ok(card.includes('data-answer-score="'+e.score+'"'));for(const k of ['strength','judgement','improve'])assert.ok(a.examples[e.index][k].length>=8);count++;}
  assert.doesNotMatch(html,/<img|reference-original-pages|核卷樣本/);
 }assert.equal(count,58);
 for(const [n,number]of [[11,9],[19,9]]){const html=render(n);assert.equal((html.match(/aria-label="[0-3]分，滿分3分"/g)||[]).length,number);assert.doesNotMatch(html,/data-score-filter="4"/);}
});
test('58 numbered short groups exactly match source table score categories, alongside 21 separately labeled source directions',()=>{
 let count=0,extras=0;for(const n of [10,14,15]){const a=A.questions['dse2023-q'+n],html=render(n),tables=R.questions['dse2023-q'+n].blocks.filter(b=>b.kind==='table');
  for(const part of [...new Set(a.shortAnswers.map(e=>e.part))]){const es=a.shortAnswers.filter(e=>e.part===part&&!e.sourceLabel),table=tables[part==='ii'?1:0],original=[];
   for(let col=0;col<3;col++){const text=table.rows[1].slice(-3)[col].text,starts=[...text.matchAll(/(?:^|\n)(\d+)\.\s*/g)];for(let i=0;i<starts.length;i++){const start=starts[i],end=starts[i+1]?.index??text.length;original.push({index:+start[1],score:2-col,text:compact(text.slice(start.index+start[0].length,end))});}}
   original.sort((a,b)=>a.index-b.index);assert.deepEqual(es.map(e=>({index:e.sourceIndex,score:e.score,text:e.text})),original);count+=es.length;
  }
  for(const e of a.shortAnswers){assert.ok(e.analysis.length>=15&&e.improve.length>10);assert.ok(html.includes(C.escapeHTML(e.text)));if(e.sourceLabel){extras++;assert.equal(e.sourceLabel,'定稿參考表述');}}
 }assert.equal(count,58);assert.equal(extras,21);assert.match(render(10),/全部 20 則示例/);assert.match(render(14),/全部 39 則示例/);assert.match(render(15),/全部 27 則示例/);
 assert.ok(A.questions['dse2023-q10'].shortAnswers.some(e=>e.text==='衰落／末落'&&e.score===1));
 assert.equal(A.questions['dse2023-q14'].shortAnswers.find(e=>e.text==='不耽溺').score,1);assert.equal(A.questions['dse2023-q14'].shortAnswers.find(e=>e.text==='教導人們不要耽溺於身外物').score,2);
});
test('44 choices across 11 objective parts preserve keys and option E; Q22 highlights exactly the four specified words',()=>{
 let parts=0,options=0;for(const q of qs){const html=render(q.number);for(const p of q.answerParts.filter(p=>p.kind==='choice')){parts++;assert.notEqual(p.answerVerified,false);for(const o of p.choices){const card=html.split('data-choice-analysis="'+q.id+'-'+p.key+'-'+o.value+'"')[1].split('</article>')[0];assert.ok(A.questions[q.id].choices[p.key][o.value].length>15);assert.ok(card.includes(C.choiceValues(p,p.answer).includes(o.value)?'>正確<':'>不選<'));options++;}}}assert.equal(parts,11);assert.equal(options,44);
 const quote=render(22).match(/<blockquote>(.*?)<\/blockquote>/s)[1];assert.deepEqual([...quote.matchAll(/class="ta-question-highlight">(.*?)<\/strong>/g)].map(m=>m[1]),['耳','此','之','是']);assert.equal(plain(quote).replace(/\n/g,''),qs.find(q=>q.number===22).quote.replace(/\n/g,''));
});
test('independent grading, one-clause 3-mark branch, source versions and partial comparison marks stay explicit',()=>{
 assert.match(A.questions['dse2023-q10'].focus,/獨立評分.*未明言氣氛.*參照/);assert.match(A.questions['dse2023-q10'].examples['6'].judgement,/悠閒.*不扣分/);
 assert.match(A.questions['dse2023-q12'].examples['4'].judgement,/2分.*簡報.*1分.*不混用/);
 assert.match(A.questions['dse2023-q15'].focus,/共4分.*誤植6分/);assert.equal(qs.find(q=>q.number===15).marks,4);
 assert.match(A.questions['dse2023-q18'].focus,/一句說明飽滿亦可3分.*單方面.*最高2分/);assert.match(A.questions['dse2023-q18'].examples['4'].judgement,/一句.*3分/);
 assert.match(A.questions['dse2023-q24'].examples['8'].judgement,/定稿給1分.*會議.*0分/);assert.match(A.questions['dse2023-q25'].focus,/準確理據欠相通仍可2分.*只列立場或相通可1分/);
});
test('all 571 source paragraphs and independent table cells remain readable without dropping merged-table content',()=>{
 let count=0;for(const q of qs){const html=norm(plain(render(q.number)));for(const b of R.questions[q.id].blocks){if(b.examples||b.rows?.[0]?.[1]?.text==='答案舉隅')continue;for(const text of b.kind==='table'?b.rows.flatMap(row=>row.map(cell=>cell.text)):[b.text]){assert.ok(html.includes(norm(text)),q.id+':'+text.slice(0,35));count++;}}}assert.equal(count,571);
});
test('mixed question renders short part before long part without double counting and preserves year-specific navigation',()=>{
 const html=render(10);assert.ok(html.indexOf('data-short-example="dse2023-q10-i-0"')<html.indexOf('data-answer-example="dse2023-q10-1"'));assert.equal((html.match(/data-answer-score=/g)||[]).length,20);
 assert.match(render(9),/17題 · 56分/);assert.match(render(25),/17 \/ 17/);assert.doesNotMatch(render(25),/href="#answers\/2023\/26"/);assert.match(render(25),/href="#export\/year\/2023\/answers"/);assert.doesNotMatch(render(25),/2023.*\.docx/);
});
test('both entry dependencies support 2023 while student and unsupported-year routes reveal no answers',()=>{
 for(const file of ['index.html','dist/index.html']){const html=fs.readFileSync(path.join(root,file),'utf8');assert.ok(html.indexOf('dse2023-marking-reference.js')<html.indexOf('dse2023-answer-analysis.js'));assert.ok(html.indexOf('dse2023-answer-analysis.js')<html.indexOf('teacher-answer-page.js'));}
 assert.equal(T.hasYear(2023),true);assert.equal(T.hasYear(2017),false);assert.doesNotMatch(T.pageHTML(D,2023,10),/data-answer-example|可取之處/);assert.match(T.pageHTML(D,2023,10),/只供老師/);assert.match(T.pageHTML(D,2017,9,{teacher:true}),/找不到/);
});
