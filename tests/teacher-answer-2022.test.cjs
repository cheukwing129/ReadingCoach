const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'..'),A=require('../dist/dse2022-answer-analysis.js'),R=require('../dist/dse2022-marking-reference.js'),T=require('../dist/teacher-answer-page.js'),C=require('../dist/self-study-core.js');
const c={window:{}};vm.createContext(c);for(const m of fs.readFileSync(path.join(root,'index.html'),'utf8').matchAll(/src="dist\/([^"?]+)\?/g)){if(m[1]==='self-study-core.js')break;if(!m[1].startsWith('vendor/'))vm.runInContext(fs.readFileSync(path.join(root,'dist',m[1]),'utf8'),c);}
const D=JSON.parse(JSON.stringify(c.window.SelfStudyData)),qs=D.questions.filter(q=>q.year===2022).sort((a,b)=>a.number-b.number),render=n=>T.pageHTML(D,2022,n,{teacher:true}),compact=t=>t.replace(/\s/g,''),plain=t=>t.replace(/<[^>]+>/g,'').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'"),norm=t=>t.replace(/[\s\uE000-\uF8FF−-]/g,'');
test('2022 teacher pages preserve 17 questions, 56 marks and all 81 written examples with original text, grades and comments',()=>{
 assert.equal(qs.length,17);assert.equal(qs.reduce((s,q)=>s+q.marks,0),56);assert.deepEqual(Object.keys(A.questions),qs.map(q=>q.id));let count=0;
 for(const q of qs){const a=A.questions[q.id],html=render(q.number),es=R.questions[q.id].examples;assert.ok(a.focus&&a.answer);assert.ok(html.includes('data-answer-question="'+q.id+'"'));assert.equal(Object.keys(a.examples).length,es.length);
  for(const e of es){const card=html.split('data-answer-example="'+q.id+'-'+e.index+'"')[1].split('</article>')[0];assert.ok(norm(plain(card)).includes(norm(e.text)),q.id+':'+e.index+' original');assert.ok(norm(plain(card)).includes(norm(e.comment)),q.id+':'+e.index+' comment');assert.ok(card.includes('data-answer-score="'+e.score+'"'));for(const k of ['strength','judgement','improve'])assert.ok(a.examples[e.index][k].length>=8);count++;}
  assert.doesNotMatch(html,/<img|reference-original-pages|核卷樣本/);
 }assert.equal(count,81);
 for(const [n,max,length]of [[11,3,11],[20,2,7],[21,3,13]]){const html=render(n);assert.equal((html.match(new RegExp('aria-label="[0-'+max+']分，滿分'+max+'分"','g'))||[]).length,length);assert.doesNotMatch(html,/data-score-filter="4"/);}
});
test('84 numbered short groups retain every source table category and alternative, with separate direction label',()=>{
 let count=0;for(const n of [7,8,12]){const a=A.questions['dse2022-q'+n],html=render(n),tables=R.questions['dse2022-q'+n].blocks.filter(b=>b.kind==='table');
  for(const part of [...new Set(a.shortAnswers.map(e=>e.part))]){const es=a.shortAnswers.filter(e=>e.part===part&&!e.sourceLabel),table=tables[['i','ii','iii'].indexOf(part)],original=[],cols=n===8?2:3;
   for(let col=0;col<cols;col++){const text=table.rows[1].slice(-cols)[col].text,starts=[...text.matchAll(/(?:^|\n)(\d+)\.\s*/g)];for(let i=0;i<starts.length;i++){const start=starts[i],end=starts[i+1]?.index??text.length;original.push({index:+start[1],score:(n===8?1:2)-col,text:compact(text.slice(start.index+start[0].length,end))});}}
   original.sort((a,b)=>a.index-b.index);assert.deepEqual(es.map(e=>({index:e.sourceIndex,score:e.score,text:e.text})),original);count+=es.length;
  }for(const e of a.shortAnswers){assert.ok(e.analysis.length>=15&&e.improve.length>10);assert.ok(html.includes(C.escapeHTML(e.text)));}
 }assert.equal(count,84);const extra=A.questions['dse2022-q8'].shortAnswers.find(e=>e.sourceLabel);assert.equal(extra.text,'功利掛帥');assert.equal(extra.score,1);assert.equal(extra.sourceLabel,'定稿參考表述');
});
test('Q7 original-table score and conflicting deduction remain distinct and visible before examples',()=>{
 const a=A.questions['dse2022-q7'],entry=a.shortAnswers.find(e=>e.text==='既主觀又客觀'),html=render(7);assert.equal(entry.score,2);assert.match(entry.analysis,/扣1分.*矛盾.*原表2分/);assert.match(a.notices[0],/矛盾.*扣1分.*2分欄/);assert.ok(html.indexOf('class="ta-source-notice"')<html.indexOf('data-short-example='));assert.ok(html.includes(C.escapeHTML(a.notices[0])));
 assert.equal(A.questions['dse2022-q12'].shortAnswers.find(e=>e.text==='應珍惜獨立自主的人格').score,1);assert.match(A.questions['dse2022-q12'].focus,/非名詞最高1分/);assert.match(A.questions['dse2022-q8'].focus,/剛好四字.*貶義/);
});
test('Q22 keeps both original columns, two-character maximum and the separately sourced 仁道 supplement',()=>{
 const a=A.questions['dse2022-q22'],html=render(22);assert.equal(a.shortAnswers.length,14);assert.match(a.focus,/不多於兩字.*並非必須剛好兩字/);
 assert.deepEqual(a.shortAnswers.filter(e=>e.part==='i'&&e.score===1).map(e=>e.text),['生死','生命／生存／求生']);assert.deepEqual(a.shortAnswers.filter(e=>e.part==='ii'&&e.score===1&&!e.sourceLabel).map(e=>e.text),['善惡／忠奸','道德／賢德','是非／對錯／榮辱','名譽／名聲／榮譽']);
 const supp=a.shortAnswers.find(e=>e.text==='仁道');assert.equal(supp.score,1);assert.equal(supp.sourceLabel,'會議補充接受答案');assert.match(supp.analysis,/第49頁/);assert.match(html,/會議補充接受答案/);assert.equal(a.shortAnswers.find(e=>e.text==='死亡').score,0);
});
test('40 objective alternatives across 11 parts retain original keys, including written-value judgement and metaphor options',()=>{
 let parts=0,options=0;for(const q of qs){const html=render(q.number);for(const p of q.answerParts.filter(p=>p.kind==='choice')){parts++;assert.notEqual(p.answerVerified,false);for(const o of p.choices){const card=html.split('data-choice-analysis="'+q.id+'-'+p.key+'-'+o.value+'"')[1].split('</article>')[0];assert.ok(A.questions[q.id].choices[p.key][o.value].length>15);assert.ok(card.includes(C.choiceValues(p,p.answer).includes(o.value)?'>正確<':'>不選<'));options++;}}}assert.equal(parts,11);assert.equal(options,40);
 assert.match(A.questions['dse2022-q16'].choices.iii['明喻'],/沒有不同性質的喻體/);assert.match(A.questions['dse2022-q15'].choices.answer.B,/忘卻/);
});
test('Q17 quality compensation and IR, Q23 3-mark route and shared original comment stay explicit',()=>{
 const a17=A.questions['dse2022-q17'];assert.match(a17.focus,/質量互補.*不機械.*最高2分/);assert.match(a17.notices[0],/IR.*最高2分.*不等於.*不予評閱/);for(const i of ['1','2'])assert.match(a17.examples[i].judgement,/4分/);assert.match(a17.examples['13'].judgement,/矛盾.*0分.*第10例/);
 const a23=A.questions['dse2022-q23'];assert.match(a23.focus,/欠獨立詮釋.*仍可3分.*不一律限2分/);assert.equal(R.questions['dse2022-q23'].examples[6].sharedSourceComment,true);assert.equal(R.questions['dse2022-q23'].examples[5].comment,R.questions['dse2022-q23'].examples[6].comment);
 const html=render(23);for(const i of [6,7]){const card=html.split('data-answer-example="dse2022-q23-'+i+'"')[1].split('</article>')[0];assert.ok(norm(plain(card)).includes(norm(R.questions['dse2022-q23'].examples[i-1].comment)));}
});
test('all 497 original source paragraphs and table cells survive formatted HTML, and year navigation starts at Q7',()=>{
 let count=0;for(const q of qs){const html=norm(plain(render(q.number)));for(const b of R.questions[q.id].blocks){if(b.examples||b.rows?.[0]?.[1]?.text==='答案舉隅')continue;for(const text of b.kind==='table'?b.rows.flatMap(row=>row.map(cell=>cell.text)):[b.text]){assert.ok(html.includes(norm(text)),q.id+':'+text.slice(0,35));count++;}}}assert.equal(count,497);assert.match(render(7),/17題 · 56分/);assert.match(render(7),/1 \/ 17/);assert.match(render(23),/17 \/ 17/);assert.doesNotMatch(render(23),/href="#answers\/2022\/24"/);
});
test('both public entries load 2022 dependencies and unsupported/student routes disclose no examples',()=>{
 for(const file of ['index.html','dist/index.html']){const html=fs.readFileSync(path.join(root,file),'utf8');assert.ok(html.indexOf('dse2022-marking-reference.js')<html.indexOf('dse2022-answer-analysis.js'));assert.ok(html.indexOf('dse2022-answer-analysis.js')<html.indexOf('teacher-answer-page.js'));}
 assert.equal(T.hasYear(2022),true);assert.equal(T.hasYear(2017),false);assert.doesNotMatch(T.pageHTML(D,2022,10),/data-answer-example|可取之處/);assert.match(T.pageHTML(D,2022,10),/只供老師/);assert.match(T.pageHTML(D,2017,9,{teacher:true}),/找不到/);assert.doesNotMatch(render(23),/2022.*\.docx/);
});
