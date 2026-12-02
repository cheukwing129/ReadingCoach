const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const A=require('../dist/dse2020-answer-analysis.js'),R=require('../dist/dse2020-marking-reference.js'),T=require('../dist/teacher-answer-page.js');
const c={window:{}};vm.createContext(c);for(const m of fs.readFileSync('index.html','utf8').matchAll(/src="dist\/([^"?]+)\?/g)){if(m[1]==='self-study-core.js')break;if(!m[1].startsWith('vendor/'))vm.runInContext(fs.readFileSync('dist/'+m[1],'utf8'),c);}
const D=JSON.parse(JSON.stringify(c.window.SelfStudyData)),qs=D.questions.filter(q=>q.year===2020).sort((a,b)=>a.number-b.number);
const plain=s=>s.replace(/<[^>]*>/g,'').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/[\s\uF0A0\uF0FA\uF09E]/gu,'');
test('2020 all 16 questions, 63 marks, 162 original examples retain text, scores, categories and individual analysis',()=>{
 assert.equal(qs.length,16);assert.equal(qs.reduce((s,q)=>s+q.marks,0),63);assert.deepEqual(Object.keys(A.questions),qs.map(q=>q.id));let total=0;
 for(const q of qs){const a=A.questions[q.id],html=T.pageHTML(D,2020,q.number,{teacher:true}),p=plain(html),ref=R.questions[q.id];assert.ok(a.answer&&a.focus);assert.equal(Object.keys(a.examples).length,ref.examples.length);assert.equal(a.shortAnswers.length,0);
  for(const e of ref.examples){const part=q.answerParts.find(p=>p.key===e.part);assert.ok(part);assert.ok(p.includes(plain(e.text)),e.id+' text');assert.ok(p.includes(plain(e.comment)),e.id+' comment');assert.ok(p.includes(plain(e.band)),e.id+' band');const card=html.split('data-answer-example="'+q.id+'-'+e.index+'"')[1]?.split('</article>')[0];assert.ok(card,e.id);assert.ok(card.includes('data-answer-score="'+e.score+'"'));assert.ok(card.includes('aria-label="'+e.score+'分，滿分'+part.marks+'分"'),e.id+' denominator');for(const k of ['strength','judgement','improve'])assert.ok(a.examples[e.index][k].length>=8,e.id+k);total++;}
  assert.doesNotMatch(html,/<img|reference-original-pages|核卷用樣本|undefined/);
 }assert.equal(total,162);
});
test('2020 objective options all have individual reasons and use source answer keys',()=>{
 let count=0;for(const q of qs){const html=T.pageHTML(D,2020,q.number,{teacher:true});for(const p of q.answerParts.filter(p=>p.kind==='choice'))for(const o of p.choices){assert.ok(A.questions[q.id].choices[p.key][o.value].length>10);const card=html.split('data-choice-analysis="'+q.id+'-'+p.key+'-'+o.value+'"')[1].split('</article>')[0];assert.equal(card.includes('class="ta-option-status">正確</span>'),o.value===p.answer);count++;}}
 assert.equal(count,38);
});
test('all non-example original paragraphs and table cells remain on the page',()=>{
 let count=0;for(const q of qs){const html=plain(T.pageHTML(D,2020,q.number,{teacher:true}));for(const b of R.questions[q.id].blocks){if(b.examples||b.rows?.[0]?.[1]?.text==='答案舉隅')continue;for(const text of b.kind==='table'?b.rows.flat().map(c=>c.text):[b.text]){assert.ok(html.includes(plain(text)),q.id+' '+text);count++;}}}assert.ok(count>300);
});
test('multi-part groups use correct labels and maxima even when the question parts are short answers',()=>{
 for(const [n,labels] of [[8,['(iv)第一部分','(v)第四部分']],[11,['①原因不同','②感覺相同']],[12,['(i)第8段','(ii)第10段']],[18,['(i) 遺','(ii) 之']],[19,['(i) 作者的筆','(ii) 友人的筆']]]){const html=T.pageHTML(D,2020,n,{teacher:true});assert.equal((html.match(/data-answer-group/g)||[]).length,2);for(const label of labels)assert.ok(html.includes(label));}
 const html=T.pageHTML(D,2020,8,{teacher:true});assert.ok(html.includes('原例 a'));assert.doesNotMatch(html,/原例 0a/);assert.match(html,/分數依原括註合計/);
});
test('2020 score exceptions and dependent marking boundaries remain explicit',()=>{
 const get=n=>A.questions['dse2020-q'+n];assert.match(get(8).examples['iv-h'].judgement,/1−1=0/);assert.match(get(10).examples.b.judgement,/不準確.*4分/);
 assert.match(get(11).examples['ii-2-f'].judgement,/不配對.*0分/);assert.match(get(12).examples['i-d'].judgement,/沒有.*感受.*0分/);assert.match(get(12).examples['ii-a'].judgement,/取高分/);
 assert.ok([...get(13).answer].length<=20);assert.match(get(13).focus,/標點/);assert.match(get(16).examples.j.judgement,/主題不等於自動2分/);
 assert.match(get(17).examples.g.judgement,/質量互補.*4分/);assert.match(get(17).examples.r.judgement,/局部.*1分/);assert.match(get(18).examples['ii-f'].judgement,/不重複扣/);assert.match(get(19).examples['ii-f'].judgement,/2−1=1/);assert.match(get(22).examples.d.judgement,/局部錯誤.*3分/);
});
