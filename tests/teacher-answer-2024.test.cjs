const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'..'),A=require('../dist/dse2024-answer-analysis.js'),R=require('../dist/dse2024-marking-reference.js'),T=require('../dist/teacher-answer-page.js'),C=require('../dist/self-study-core.js');
const c={window:{}};vm.createContext(c);for(const m of fs.readFileSync(path.join(root,'index.html'),'utf8').matchAll(/src="dist\/([^"?]+)\?/g)){if(m[1]==='self-study-core.js')break;if(!m[1].startsWith('vendor/'))vm.runInContext(fs.readFileSync(path.join(root,'dist',m[1]),'utf8'),c);}
const D=JSON.parse(JSON.stringify(c.window.SelfStudyData)),qs=D.questions.filter(q=>q.year===2024).sort((a,b)=>a.number-b.number),render=n=>T.pageHTML(D,2024,n,{teacher:true}),compact=t=>t.replace(/\s|<br>/g,''),plain=t=>t.replace(/<[^>]+>/g,'').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'"),norm=t=>t.replace(/[\s\uE000-\uF8FF−-]/g,'');
test('2024 teacher pages retain all 19 questions, 49 marks and 43 long examples with original scores and comments',()=>{
 assert.equal(qs.length,19);assert.equal(qs.reduce((s,q)=>s+q.marks,0),49);assert.deepEqual(Object.keys(A.questions),qs.map(q=>q.id));let count=0;
 for(const q of qs){const a=A.questions[q.id],html=render(q.number),es=R.questions[q.id].examples;assert.ok(a.focus&&a.answer);assert.ok(html.includes('data-answer-question="'+q.id+'"'));assert.equal(Object.keys(a.examples).length,es.length);
  for(const e of es){const card=html.split('data-answer-example="'+q.id+'-'+e.index+'"')[1].split('</article>')[0];assert.ok(compact(card).includes(compact(C.escapeHTML(e.text))),q.id+':'+e.index+' original');assert.ok(compact(card).includes(compact(C.escapeHTML(e.comment))),q.id+':'+e.index+' comment');assert.ok(card.includes('data-answer-score="'+e.score+'"'));for(const k of ['strength','judgement','improve'])assert.ok(a.examples[e.index][k].length>=8);count++;}
  assert.doesNotMatch(html,/<img|reference-original-pages|核卷樣本/);
 }assert.equal(count,43);
 const e2=render(20).split('data-answer-example="dse2024-q20-2"')[1].split('</article>')[0];assert.match(e2,/穿越百年/);assert.match(e2,/不是可以獨力/);assert.match(e2,/data-answer-score="4"/);
});
test('all 52 numbered short groups preserve the source table order, score category and complete alternative wording',()=>{
 let total=0;for(const n of [11,13,16,17]){const a=A.questions['dse2024-q'+n],html=render(n),tables=R.questions['dse2024-q'+n].blocks.filter(b=>b.kind==='table');
  for(const part of [...new Set(a.shortAnswers.map(e=>e.part))]){const es=a.shortAnswers.filter(e=>e.part===part),table=tables[part==='ii'?1:0],original=[];
   for(let col=0;col<table.rows[1].length;col++){const text=table.rows[1][col].text,starts=[...text.matchAll(/(?:^|\n)(\d+)\.\s*/g)];for(let i=0;i<starts.length;i++){const start=starts[i],end=starts[i+1]?.index??text.length;original.push({index:+start[1],score:(n===13?1:2)-col,text:compact(text.slice(start.index+start[0].length,end))});}}
   original.sort((a,b)=>a.index-b.index);assert.deepEqual(es.map(e=>({index:e.sourceIndex,score:e.score,text:e.text})),original);
   for(const e of es){assert.ok(e.analysis.length>=20&&e.improve.length>10);assert.ok(html.includes(C.escapeHTML(e.text)));}total+=es.length;
  }
 }assert.equal(total,52);assert.match(render(11),/全部 19 則示例/);assert.match(render(16),/全部 16 則示例/);
});
test('all 44 objective choices retain original answer keys and individual reasoning across 14 parts',()=>{
 let parts=0,options=0;for(const q of qs){const html=render(q.number);for(const p of q.answerParts.filter(p=>p.kind==='choice')){parts++;assert.notEqual(p.answerVerified,false);for(const o of p.choices){const card=html.split('data-choice-analysis="'+q.id+'-'+p.key+'-'+o.value+'"')[1].split('</article>')[0];assert.ok(A.questions[q.id].choices[p.key][o.value].length>15);assert.ok(card.includes(C.choiceValues(p,p.answer).includes(o.value)?'>正確<':'>不選<'));options++;}}}assert.equal(parts,14);assert.equal(options,44);
});
test('Q23 preserves seven accepted/rejected word comparisons without assigning marks to individual words',()=>{
 const a=A.questions['dse2024-q23'],html=render(23),table=R.questions['dse2024-q23'].blocks.find(b=>b.kind==='table');assert.equal(a.translationWords.length,7);assert.equal((html.match(/data-translation-word=/g)||[]).length,7);assert.doesNotMatch(html,/data-answer-score=|data-score-filter=/);
 for(let i=0;i<7;i++){const w=a.translationWords[i],row=table.rows[i+1];assert.equal(w.word,row[0].text);assert.equal(w.accepted,compact(row[1].text));assert.equal(w.rejected,compact(row[2].text));assert.ok(w.analysis.length>20);assert.ok(html.includes(C.escapeHTML(w.analysis)));}
 assert.match(html,/前後兩分句各1分/);assert.match(a.focus,/冗文僅在影響準確時扣1分.*錯別字不扣分/);assert.match(a.translationWords.find(w=>w.word==='報').analysis,/報復/);assert.match(a.translationWords.find(w=>w.word==='適').analysis,/答應/);
});
test('Q24/Q27 use 3-mark maxima, while Q13 independence and Q17 two-character/typo rules remain explicit',()=>{
 for(const n of [24,27]){const html=render(n);assert.equal((html.match(/aria-label="[0-3]分，滿分3分"/g)||[]).length,7);assert.doesNotMatch(html,/data-score-filter="4"|aria-label="[0-4]分，滿分4分"/);}
 assert.match(A.questions['dse2024-q13'].focus,/獨立評改.*最高3分.*最高2分/);assert.match(A.questions['dse2024-q13'].examples['5'].judgement,/對象.*人民.*最高3分/);
 assert.match(A.questions['dse2024-q17'].focus,/非兩字0分.*錯別字扣1分.*最多扣1分/);
 assert.match(A.questions['dse2024-q27'].focus,/不害為達.*最高3分.*何必更埋.*最高2分.*完全錯誤即0分/);assert.match(A.questions['dse2024-q27'].examples['7'].judgement,/完全錯誤.*0分.*不能保住部分分/);
 assert.match(A.questions['dse2024-q20'].examples['9'].judgement,/首尾呼應.*不是保底1分/);
});
test('every non-example original reference paragraph and table cell remains available as formatted text',()=>{
 let count=0;for(const q of qs){const html=norm(plain(render(q.number)));for(const b of R.questions[q.id].blocks){if(b.examples||b.rows?.[0]?.[1]?.text==='答案舉隅')continue;const texts=b.kind==='table'?b.rows.flatMap(row=>row.map(cell=>cell.text)):[b.text];for(const text of texts){assert.ok(html.includes(norm(text)),q.id+':'+text.slice(0,30));count++;}}}assert.equal(count,380);
});
test('2024 data dependencies load in both entries and unsupported/student requests reveal no answer cards',()=>{
 for(const file of ['index.html','dist/index.html']){const html=fs.readFileSync(path.join(root,file),'utf8');assert.ok(html.indexOf('dse2024-marking-reference.js')<html.indexOf('dse2024-answer-analysis.js'));assert.ok(html.indexOf('dse2024-answer-analysis.js')<html.indexOf('teacher-answer-page.js'));}
 assert.equal(T.hasYear(2024),true);assert.equal(T.hasYear(2016),false);assert.doesNotMatch(T.pageHTML(D,2024,13),/data-answer-example|可取之處/);assert.match(T.pageHTML(D,2024,13),/只供老師/);assert.match(T.pageHTML(D,2016,9,{teacher:true}),/找不到/);
});
