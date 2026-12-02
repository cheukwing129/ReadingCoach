const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'..'),A=require('../dist/dse2021-answer-analysis.js'),R=require('../dist/dse2021-marking-reference.js'),T=require('../dist/teacher-answer-page.js'),C=require('../dist/self-study-core.js');
const c={window:{}};vm.createContext(c);for(const m of fs.readFileSync(path.join(root,'index.html'),'utf8').matchAll(/src="dist\/([^"?]+)\?/g)){if(m[1]==='self-study-core.js')break;if(!m[1].startsWith('vendor/'))vm.runInContext(fs.readFileSync(path.join(root,'dist',m[1]),'utf8'),c);}
const D=JSON.parse(JSON.stringify(c.window.SelfStudyData)),qs=D.questions.filter(q=>q.year===2021).sort((a,b)=>a.number-b.number),render=n=>T.pageHTML(D,2021,n,{teacher:true}),compact=t=>t.replace(/\s/g,''),plain=t=>t.replace(/<[^>]+>/g,'').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'"),norm=t=>t.replace(/[\s\uE000-\uF8FF−-]/g,'');
test('2021 preserves 15 questions, 56 marks and all 81 current written examples with original grades, text and comments',()=>{
 assert.equal(qs.length,15);assert.equal(qs.reduce((s,q)=>s+q.marks,0),56);assert.deepEqual(Object.keys(A.questions),qs.map(q=>q.id));let count=0;
 for(const q of qs){const a=A.questions[q.id],html=render(q.number),es=R.questions[q.id].examples.filter(e=>!e.cancelled);assert.ok(a.focus&&a.answer);assert.equal(Object.keys(a.examples).length,es.length);
  for(const e of es){const card=html.split('data-answer-example="'+q.id+'-'+e.index+'"')[1].split('</article>')[0];assert.ok(norm(plain(card)).includes(norm(e.text)),q.id+':'+e.index+' original');assert.ok(norm(plain(card)).includes(norm(e.comment)),q.id+':'+e.index+' comment');assert.ok(card.includes('data-answer-score="'+e.score+'"'));for(const k of ['strength','judgement','improve'])assert.ok(a.examples[e.index][k].length>=8);count++;}assert.doesNotMatch(html,/<img|reference-original-pages/);
 }assert.equal(count,81);for(const [n,max,num]of [[10,3,9],[19,3,11],[21,2,7]])assert.equal((render(n).match(new RegExp('aria-label="[0-'+max+']分，滿分'+max+'分"','g'))||[]).length,num);
});
test('71 short groups retain original multi-column classifications, especially the two different zero-mark types',()=>{
 let count=0;for(const n of [9,11,20]){const a=A.questions['dse2021-q'+n],tables=R.questions['dse2021-q'+n].blocks.filter(b=>b.kind==='table'),html=render(n);
 const groups=n===9?['i','ii','iii','iv'].map((part,i)=>({part,row:tables[i].rows[2],scores:[2,1,0,0],cats:['正確答案','不完備答案','錯誤答案','不給分答案']})):n===11?['冷漠方向','悲觀方向','傲慢方向'].map((group,i)=>({part:'i',group,row:tables[0].rows[i+2],scores:[2,1,1,0,0],cats:['正確答案','不完備：主要批評','次要批評','錯誤答案','不給分答案']})):[{part:'answer',row:tables[0].rows[1],scores:[2,1,0],cats:['正確答案','不完備答案','錯誤答案']}];
 for(const g of groups){const es=a.shortAnswers.filter(e=>e.part===g.part&&(!g.group||e.sourceGroup===g.group)),original=[];for(let col=0;col<g.row.length;col++){const text=g.row[col].text,ms=[...text.matchAll(/(?:^|\n)(\d+)\.\s*/g)];for(let i=0;i<ms.length;i++)original.push({index:+ms[i][1],score:g.scores[col],category:g.cats[col],text:compact(text.slice(ms[i].index+ms[i][0].length,ms[i+1]?.index??text.length))});}original.sort((a,b)=>a.index-b.index);assert.deepEqual(es.map(e=>({index:e.sourceIndex,score:e.score,category:e.sourceCategory,text:e.text})),original);count+=es.length;}
 for(const e of a.shortAnswers){assert.ok(e.analysis&&e.improve);assert.ok(html.includes(C.escapeHTML(e.text)));assert.ok(html.includes(C.escapeHTML(e.sourceCategory)));}}
 assert.equal(count,71);assert.match(A.questions['dse2021-q9'].focus,/錯誤答案.*不給分答案.*不同/);assert.match(A.questions['dse2021-q11'].focus,/最高2分.*錯誤批評0分/);
 assert.equal(A.questions['dse2021-q9'].shortAnswers.find(e=>e.text==='她的形象是卑微的').score,2);assert.match(render(9),/原稿標記/);
});
test('cancelled Q14 original is isolated from current marks and the corrected numbering remains explicit',()=>{
 const html=render(14),e=R.questions['dse2021-q14'].examples.find(e=>e.cancelled);assert.equal(e.index,6);assert.doesNotMatch(html,/data-answer-example="dse2021-q14-6"/);assert.equal((html.match(/data-answer-example=/g)||[]).length,9);assert.match(html,/全部 9 則示例/);
 const revision=html.split('data-cancelled-example="dse2021-q14-6"')[1].split('</article>')[0];assert.doesNotMatch(revision,/data-answer-score/);assert.ok(norm(plain(revision)).includes(norm(e.text)));assert.ok(norm(plain(revision)).includes(norm(e.comment)));assert.match(html,/手改第6例 · 原印第7例/);assert.match(html,/手改第9例 · 原印第10例/);
});
test('Q22 supplement retains two uncertain readings, no original numeric score claim, and original indices 8–20',()=>{
 const es=R.questions['dse2021-q22'].examples;assert.deepEqual(es.slice(0,13).map(e=>e.index),Array.from({length:13},(_,i)=>i+8));const e=es.at(-1);assert.equal(e.sourceScoreExplicit,false);assert.equal(e.sourceUncertainties.length,2);
 const card=render(22).split('data-answer-example="dse2021-q22-補充"')[1].split('</article>')[0];assert.match(card,/未另印分數/);assert.match(card,/4分依本題品第換算/);assert.match(card,/原頁未附評語/);assert.match(card,/［待辨字：非／是］/);assert.match(card,/［待辨字］精神/);for(const t of e.sourceUncertainties)assert.ok(card.includes(C.escapeHTML(t)));
});
test('Q20/Q21 joint context and Q16/Q22 score boundaries are explained without changing original marks',()=>{
 const a=A.questions['dse2021-q21'];assert.match(a.examples['2'].judgement,/補.*2分/);assert.match(a.examples['4'].judgement,/同句.*無法補足.*1分/);assert.match(a.examples['3'].judgement,/Q20原0分.*仍2分/);assert.match(a.examples['5'].judgement,/2-1=1分/);
 assert.match(render(21),/Q20.*<br>Q21/);assert.match(A.questions['dse2021-q16'].focus,/一篇最高3分.*最高1分/);assert.match(A.questions['dse2021-q22'].focus,/結果最高4分.*孝行最高3分.*最高1分/);
});
test('38 options across 10 parts preserve keys, with original specified character locations in Q17/Q18',()=>{
 let parts=0,count=0;for(const q of qs){const html=render(q.number);for(const p of q.answerParts.filter(p=>p.kind==='choice')){parts++;for(const o of p.choices){const card=html.split('data-choice-analysis="'+q.id+'-'+p.key+'-'+o.value+'"')[1].split('</article>')[0];assert.ok(A.questions[q.id].choices[p.key][o.value].length>10);assert.ok(card.includes(C.choiceValues(p,p.answer).includes(o.value)?'>正確<':'>不選<'));count++;}}}assert.equal(count,38);assert.equal(parts,10);
 for(const n of [17,18]){const html=render(n),q=qs.find(q=>q.number===n);for(const o of q.answerParts[0].choices){const card=html.split('data-choice-analysis="'+q.id+'-answer-'+o.value+'"')[1].split('</article>')[0];assert.deepEqual([...card.matchAll(/class="ta-question-highlight">(.*?)<\/strong>/g)].map(m=>m[1]),o.highlightRanges.map(r=>o.text.slice(r.start,r.end)));}}
 const prompt=render(18).match(/class="ta-prompt">(.*?)<\/p>/s)[1];assert.equal((prompt.match(/ta-question-highlight/g)||[]).length,3);
});
test('all 414 original reference paragraphs and cells remain intact; current and unsupported routes are teacher gated',()=>{
 let count=0;for(const q of qs){const html=norm(plain(render(q.number)));for(const b of R.questions[q.id].blocks){if(b.examples||b.rows?.[0]?.[1]?.text==='答案舉隅')continue;for(const text of b.kind==='table'?b.rows.flatMap(row=>row.map(c=>c.text)):[b.text]){assert.ok(html.includes(norm(text)),q.id+':'+text.slice(0,30));count++;}}}assert.equal(count,414);
 assert.match(render(8),/15題 · 56分/);assert.match(render(22),/15 \/ 15/);assert.equal(T.hasYear(2021),true);assert.equal(T.hasYear(2018),false);assert.match(T.pageHTML(D,2021,10),/只供老師/);assert.doesNotMatch(T.pageHTML(D,2021,10),/data-answer-example/);
 for(const file of ['index.html','dist/index.html']){const html=fs.readFileSync(path.join(root,file),'utf8');assert.ok(html.indexOf('dse2021-marking-reference.js')<html.indexOf('dse2021-answer-analysis.js'));assert.ok(html.indexOf('dse2021-answer-analysis.js')<html.indexOf('teacher-answer-page.js'));}
});
