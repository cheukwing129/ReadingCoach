const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'..'),A=require('../dist/dse2026-answer-analysis.js'),R=require('../dist/dse2026-marking-reference.js'),T=require('../dist/teacher-answer-page.js');
const c={window:{}};vm.createContext(c);for(const m of fs.readFileSync(path.join(root,'index.html'),'utf8').matchAll(/src="dist\/([^"?]+)\?/g)){if(m[1]==='self-study-core.js')break;if(!m[1].startsWith('vendor/'))vm.runInContext(fs.readFileSync(path.join(root,'dist',m[1]),'utf8'),c);}
const D=JSON.parse(JSON.stringify(c.window.SelfStudyData)),qs=D.questions.filter(q=>q.year===2026).sort((a,b)=>a.number-b.number);
test('2026 has all 18 original questions and analysis for all 41 long examples without changing original grades or comments',()=>{
 assert.equal(qs.length,18);assert.equal(qs.reduce((s,q)=>s+q.marks,0),56);assert.deepEqual(Object.keys(A.questions),qs.map(q=>q.id));let count=0;
 for(const q of qs){const a=A.questions[q.id];assert.ok(a.focus&&a.answer);const html=T.pageHTML(D,2026,q.number,{teacher:true});assert.ok(html.includes(q.prompt));
  for(const e of R.questions[q.id].examples){const explanation=a.examples[String(e.index)];assert.ok(explanation,q.id+':'+e.index);for(const k of ['strength','judgement','improve'])assert.ok(explanation[k].length>=12,q.id+k);assert.ok(html.includes(e.text.trim().replace(/\n/g,'<br>')));assert.ok(html.includes(e.comment.trim().replace(/\n/g,'<br>')));assert.ok(html.includes('data-answer-score="'+e.score+'"'));count++;}
  assert.equal(Object.keys(a.examples).length,R.questions[q.id].examples.length);
 }assert.equal(count,41);
});
test('all 42 short-answer entries match original score categories and include individual explanations',()=>{
 const a13=A.questions['dse2026-q13'].shortAnswers,a14=A.questions['dse2026-q14'].shortAnswers,a25=A.questions['dse2026-q25'].shortAnswers;
 assert.equal(a13.length,19);assert.equal(a14.length,12);assert.equal(a25.length,11);
 assert.deepEqual(a13.filter(e=>e.part==='i'&&e.score===0).map(e=>e.text),['簡單重複','動聽','輕聲吟唱','令人安心']);assert.equal(a13.filter(e=>e.score===1).length,12);
 assert.deepEqual(a14.filter(e=>e.score===1).map(e=>e.text),['善心','誠懇','老實','堅強','溫柔']);assert.deepEqual(a14.filter(e=>e.score===0).map(e=>e.text),['勇敢','冷靜']);
 const table=R.questions['dse2026-q25'].blocks.find(b=>b.kind==='table');for(let col=0;col<3;col++)assert.deepEqual(a25.filter(e=>e.score===2-col).map(e=>e.text),table.rows[1][col].text.split('\n'));
 for(const n of [13,14,25]){const a=A.questions['dse2026-q'+n],html=T.pageHTML(D,2026,n,{teacher:true});for(const e of a.shortAnswers){assert.ok(e.analysis.length>20);assert.ok(e.improve.length>10);assert.ok(html.includes(e.text));}}
 assert.match(A.questions['dse2026-q14'].focus,/只計較高分/);assert.match(A.questions['dse2026-q25'].focus,/超字最高1分/);
});
test('every original objective option has an explanation, correct flags use verified answer keys',()=>{
 let options=0,parts=0;for(const q of qs){const html=T.pageHTML(D,2026,q.number,{teacher:true});for(const p of q.answerParts.filter(p=>p.kind==='choice')){assert.equal(p.answerVerified,true);parts++;for(const option of p.choices){assert.ok(A.questions[q.id].choices[p.key][option.value].length>10);assert.ok(html.includes('data-choice-analysis="'+q.id+'-'+p.key+'-'+option.value+'"'));options++;}}}
 assert.equal(parts,14);assert.equal(options,49);
});
test('teacher gate denies unauthenticated or unsupported routes, raw image samples stay outside this page',()=>{
 const html=T.pageHTML(D,2026,9);assert.doesNotMatch(html,/data-answer-example|人工智能缺乏/);assert.match(html,/只供老師/);
 for(const args of [[2012,9],[2026,8],[2026,999]])assert.match(T.pageHTML(D,...args,{teacher:true}),/找不到/);
 for(const q of qs){const html=T.pageHTML(D,2026,q.number,{teacher:true});assert.doesNotMatch(html,/<img|reference-original-pages|核卷用樣本/);}
 const app=fs.readFileSync(path.join(root,'dist/self-study-app.js'),'utf8');assert.match(app,/route\(\).view==='answers'&&!teacherMode\(\)/);
});
test('high-score inaccuracies remain identified separately from official score, and known score boundaries are explicit',()=>{
 const e26=A.questions['dse2026-q26'].examples;assert.match(e26['1'].judgement,/財物掉出.*誤讀/);assert.match(e26['5'].judgement,/2分.*不能把大方當作準確判準/);assert.match(e26['9'].judgement,/開店.*整個情境.*錯/);
 assert.match(A.questions['dse2026-q19'].examples['2'].judgement,/安樂生活.*不合/);assert.match(A.questions['dse2026-q18'].examples['11'].judgement,/只有情節.*0分/);
 assert.match(A.questions['dse2026-q9'].examples['4'].judgement,/最高2分/);assert.match(A.questions['dse2026-q13'].shortAnswers.find(e=>e.text==='令人安心').improve,/接受歌聲的性質或感受/);
});
test('both public entries load analysis data and renderer after sources, before app, with matching asset versions',()=>{
 const urls=file=>[...fs.readFileSync(path.join(root,file),'utf8').matchAll(/(?:src|href)="([^"#]+\.(?:js|css)\?[^"#]+)"/g)].map(m=>m[1].replace(/^dist\//,''));assert.deepEqual(urls('index.html'),urls('dist/index.html'));
 const u=urls('index.html');for(const f of ['teacher-answers.css','dse2026-answer-analysis.js','teacher-answer-page.js'])assert.ok(u.some(url=>url.startsWith(f+'?')));assert.ok(u.findIndex(url=>url.startsWith('dse2026-marking-reference.js'))<u.findIndex(url=>url.startsWith('teacher-answer-page.js')));assert.ok(u.findIndex(url=>url.startsWith('teacher-answer-page.js'))<u.findIndex(url=>url.startsWith('self-study-app.js')));
});

function appHarness(access='none'){
 const nodes=new Map(),events={},storage=new Map(),crypto=require('node:crypto'),teacher=crypto.createHash('sha256').update('qa-teacher-only').digest('hex'),student=crypto.createHash('sha256').update('qa-year-only').digest('hex');
 const config={teacher,years:{'2026':student}};
 if(access!=='none')storage.set('readingcoach-year-access-v1',JSON.stringify({version:1,teacherHash:access==='teacher'?teacher:'',years:access==='student'?config.years:{}}));
 class El{constructor(){this.innerHTML='';this.textContent='';this.dataset={};this.value='';this.hidden=false;this.handlers={};this.classList={toggle(){},add(){},remove(){}};this.style={setProperty(){}};}addEventListener(n,f){(this.handlers[n]||=[]).push(f);}querySelector(){return null;}querySelectorAll(){return [];}focus(){}setAttribute(){}removeAttribute(){}}
 const node=id=>{if(!nodes.has(id))nodes.set(id,new El());return nodes.get(id);},main=node('main'),location={hash:'#answers/2026/26'};
 const document={getElementById:node,querySelector:selector=>selector==='.reader-content'?null:node(selector),querySelectorAll:()=>[],addEventListener(){},body:new El(),documentElement:new El()};
 const w={window:null,document,location,localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)},console,Intl,Date,Set,Map,URL,JSON,TextEncoder,Uint8Array,crypto:crypto.webcrypto,setTimeout:()=>0,clearTimeout(){},requestAnimationFrame:()=>0,matchMedia:()=>({matches:true,addEventListener(){}}),scrollTo(){},addEventListener(n,f){(events[n]||=[]).push(f);}};w.window=w;vm.createContext(w);
 const scripts=[...fs.readFileSync(path.join(root,'index.html'),'utf8').matchAll(/src="dist\/([^"?]+)\?/g)].map(m=>m[1]);
 for(const f of scripts){if(f.startsWith('vendor/'))continue;if(f==='year-access-config.js'){w.COACH_YEAR_ACCESS_CONFIG=config;continue;}if(f==='reading-support.js'){w.ReadingCoachReadingSupport={bind:()=>({close(){}})};continue;}vm.runInContext(fs.readFileSync(path.join(root,'dist',f),'utf8'),w,{filename:f});}
 return{main,w,storage,navigate(hash){location.hash=hash;for(const f of events.hashchange)f();},async login(password){const input=new El(),button=new El(),error=new El(),form=new El();input.value=password;form.dataset.year='2026';form.querySelector=s=>s==='[name="password"]'?input:button;main.querySelector=s=>s==='#year-access-error'?error:null;for(const f of main.handlers.submit)await f({target:{closest:()=>form},preventDefault(){}});return error;}};
}
test('actual app routes deny students, accept teacher login and preserve drafts across fourteen years and all 253 published answer pages',async()=>{
 const h=appHarness('student');assert.match(h.main.innerHTML,/請輸入教師通行碼/);assert.doesNotMatch(h.main.innerHTML,/data-answer-example/);
 const rejected=await h.login('qa-year-only');assert.match(rejected.textContent,/只供老師/);assert.doesNotMatch(h.main.innerHTML,/data-answer-example/);
 await h.login('qa-teacher-only');assert.match(h.main.innerHTML,/data-answer-question="dse2026-q26"/);assert.match(h.main.innerHTML,/data-answer-example="dse2026-q26-9"/);
 h.navigate('#year/2026');assert.match(h.main.innerHTML,/href="#answers\/2026"/);const before=JSON.stringify(JSON.parse(h.storage.get(h.w.SelfStudyCore.KEY)).questions);
 for(const year of [2026,2025,2024,2023,2022,2021,2020]){h.navigate('#year/'+year);assert.ok(h.main.innerHTML.includes('href="#answers/'+year+'"'));for(let n=year===2022?7:(year===2021||year===2020)?8:9;n<=(year===2024?27:year===2023?25:year===2022?23:year===2021?22:year===2020?23:26);n++){h.navigate('#answers/'+year+'/'+n);assert.ok(h.main.innerHTML.includes('data-answer-question="dse'+year+'-q'+n+'"'));}}
 h.navigate('#year/2019');assert.match(h.main.innerHTML,/href="#answers\/2019"/);for(const n of [7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22]){h.navigate('#answers/2019/'+n);assert.ok(h.main.innerHTML.includes('data-answer-question="dse2019-q'+n+'"'));}h.navigate('#answers/2019/23');assert.match(h.main.innerHTML,/找不到/);
 h.navigate('#year/2018');assert.match(h.main.innerHTML,/href="#answers\/2018"/);for(const n of [9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26]){h.navigate('#answers/2018/'+n);assert.ok(h.main.innerHTML.includes('data-answer-question="dse2018-q'+n+'"'));}h.navigate('#answers/2018/27');assert.match(h.main.innerHTML,/找不到/);
 h.navigate('#year/2017');assert.match(h.main.innerHTML,/href="#answers\/2017"/);for(let n=1;n<=21;n++){h.navigate('#answers/2017/'+n);assert.ok(h.main.innerHTML.includes('data-answer-question="dse2017-q'+n+'"'));}h.navigate('#answers/2017/22');assert.match(h.main.innerHTML,/找不到/);
 h.navigate('#year/2015');assert.match(h.main.innerHTML,/href="#answers\/2015"/);for(let n=1;n<=19;n++){h.navigate('#answers/2015/'+n);assert.ok(h.main.innerHTML.includes('data-answer-question="dse2015-q'+n+'"'));}h.navigate('#answers/2015/20');assert.match(h.main.innerHTML,/找不到/);
 h.navigate('#year/2016');assert.match(h.main.innerHTML,/href="#answers\/2016"/);for(let n=1;n<=20;n++){h.navigate('#answers/2016/'+n);assert.ok(h.main.innerHTML.includes('data-answer-question="dse2016-q'+n+'"'));}h.navigate('#answers/2016/21');assert.match(h.main.innerHTML,/找不到/);
 h.navigate('#year/2014');assert.match(h.main.innerHTML,/href="#answers\/2014"/);for(let n=1;n<=20;n++){h.navigate('#answers/2014/'+n);assert.ok(h.main.innerHTML.includes('data-answer-question="dse2014-q'+n+'"'));}h.navigate('#answers/2014/21');assert.match(h.main.innerHTML,/找不到/);
 h.navigate('#year/2013');assert.match(h.main.innerHTML,/href="#answers\/2013"/);for(let n=1;n<=19;n++){h.navigate('#answers/2013/'+n);assert.ok(h.main.innerHTML.includes('data-answer-question="dse2013-q'+n+'"'));}h.navigate('#answers/2013/19');assert.doesNotMatch(h.main.innerHTML,/仍在整理/);
 assert.equal(JSON.stringify(JSON.parse(h.storage.get(h.w.SelfStudyCore.KEY)).questions),before);
 const student=appHarness('student');for(const year of [2026,2025,2024,2023,2022,2021,2020,2019,2018,2017,2016,2015,2014,2013]){student.navigate('#answers/'+year+'/12');assert.match(student.main.innerHTML,/請輸入教師通行碼/);assert.doesNotMatch(student.main.innerHTML,/data-answer-example/);}student.navigate('#year/2026');assert.doesNotMatch(student.main.innerHTML,/teacher-analysis-link/);
});
test('score filter event hides unmatched cards and groups and updates accessible pressed state',()=>{
 const cards=[{dataset:{answerScore:'4'},hidden:false},{dataset:{answerScore:'0'},hidden:false},{dataset:{answerScore:'0'},hidden:false}],buttons=['all','4','0'].map(score=>({dataset:{scoreFilter:score},setAttribute(k,v){this[k]=v;}})),status={},group={hidden:false,querySelectorAll:()=>cards};let handler;
 const host={addEventListener(n,f){handler=f;},contains:()=>true,querySelector:s=>status,querySelectorAll:s=>s==='[data-score-filter]'?buttons:s==='[data-answer-score]'?cards:[group]};T.bind(host);
 handler({target:{closest:()=>buttons[2]}});assert.deepEqual(cards.map(c=>c.hidden),[true,false,false]);assert.equal(buttons[2]['aria-pressed'],'true');assert.match(status.textContent,/2.*0分/);
 handler({target:{closest:()=>buttons[0]}});assert.ok(cards.every(c=>!c.hidden));assert.equal(group.hidden,false);
});
