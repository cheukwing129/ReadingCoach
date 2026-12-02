const {chromium}=require(process.env.PLAYWRIGHT_MODULE_PATH||'playwright-core'),fs=require('fs'),path=require('path'),http=require('http'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),output=process.env.BROWSER_QA_OUTPUT_DIR||'/tmp/readingcoach-teacher-answer-qa';fs.mkdirSync(output,{recursive:true});
(async()=>{
 const server=http.createServer((req,res)=>{try{const u=new URL(req.url,'http://localhost'),file=path.resolve(root,'.'+(u.pathname.endsWith('/')?u.pathname+'index.html':u.pathname));if(!file.startsWith(root+path.sep))throw Error();res.setHeader('Content-Type',file.endsWith('.js')?'application/javascript':file.endsWith('.css')?'text/css':file.endsWith('.png')?'image/png':file.endsWith('.woff2')?'font/woff2':'text/html');res.end(fs.readFileSync(file));}catch{res.writeHead(404);res.end();}});
 await new Promise(r=>server.listen(0,'127.0.0.1',r));const origin='http://127.0.0.1:'+server.address().port+'/',errors=[];let browser;
 try{
  browser=await chromium.launch({executablePath:process.env.BROWSER_EXECUTABLE_PATH,headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
  const page=await browser.newPage({viewport:{width:1440,height:1000}});page.on('pageerror',e=>errors.push(e.message));
  await page.goto(origin+'#answers/2026/26');await page.locator('#year-access-form').waitFor();assert.equal(await page.locator('[data-answer-example]').count(),0);assert.match(await page.locator('.year-gate-copy').innerText(),/教師通行碼/);
  // Unlocking the year as a student never grants access to the teacher answer route.
  await page.evaluate(()=>localStorage.setItem(ReadingCoachYearAccess.storageKey,JSON.stringify({version:1,teacherHash:'',years:{'2026':COACH_YEAR_ACCESS_CONFIG.years['2026']}})));await page.reload();await page.locator('#year-access-form').waitFor();assert.equal(await page.locator('.ta-page').count(),0);
  await page.goto(origin+'#year/2026');await page.locator('.directory').waitFor();assert.equal(await page.locator('.teacher-analysis-link').count(),0);
  // Reuse the existing persisted teacher access format without embedding a password.
  await page.evaluate(()=>localStorage.setItem(ReadingCoachYearAccess.storageKey,JSON.stringify({version:1,teacherHash:COACH_YEAR_ACCESS_CONFIG.teacher,years:{}})));await page.reload();await page.locator('.teacher-analysis-link').waitFor();assert.equal(await page.locator('.teacher-analysis-link').getAttribute('href'),'#answers/2026');
  const before=await page.evaluate(()=>JSON.stringify(JSON.parse(localStorage.getItem(SelfStudyCore.KEY)).questions));
  await page.locator('.teacher-analysis-link').click();await page.locator('[data-answer-question="dse2026-q9"]').waitFor();assert.equal(await page.locator('[data-answer-example]').count(),8);assert.equal(await page.locator('[data-choice-analysis]').count(),4);
  await page.locator('[data-score-filter="3"]').click();assert.equal(await page.locator('[data-answer-example]:visible').count(),2);assert.match(await page.locator('.ta-filter-count').innerText(),/2.*3分/);await page.locator('[data-score-filter="all"]').click();assert.equal(await page.locator('[data-answer-example]:visible').count(),8);
  await page.screenshot({path:path.join(output,'desktop-q9.png'),fullPage:true});
  let long=0,short=0,options=0;const qs=await page.evaluate(()=>SelfStudyData.questions.filter(q=>q.year===2026).map(q=>q.number).sort((a,b)=>a-b));
  for(const n of qs){await page.goto(origin+'#answers/2026/'+n);await page.locator('[data-answer-question="dse2026-q'+n+'"]').waitFor();long+=await page.locator('[data-answer-example]').count();short+=await page.locator('[data-short-example]').count();options+=await page.locator('[data-choice-analysis]').count();assert.equal(await page.locator('.ta-index [aria-current="page"]').innerText(),String(n));assert.equal(await page.locator('.ta-question').count(),1);assert.equal(await page.locator('.ta-page img').count(),0);}
  assert.equal(long,41);assert.equal(short,42);assert.equal(options,49);
  for(const width of [320,390,768,1440]){
   await page.setViewportSize({width,height:1000});
   for(const n of [9,10,14,25,26]){
    await page.goto(origin+'#answers/2026/'+n);await page.locator('[data-answer-question="dse2026-q'+n+'"]').waitFor();assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1),false,'page overflow '+width+' q'+n);
    assert.ok(await page.locator('.ta-content').evaluate(el=>el.clientWidth>0));
   }
  }
  await page.setViewportSize({width:390,height:900});await page.goto(origin+'#answers/2026/14');await page.locator('[data-short-example]').first().waitFor();await page.locator('[data-score-filter="0"]').click();assert.equal(await page.locator('[data-short-example]:visible').count(),2);await page.locator('[data-score-filter="all"]').click();await page.screenshot({path:path.join(output,'mobile-q14.png'),fullPage:true});
  // Second public entry and direct reload retain the teacher gate and correct question.
  await page.goto(origin+'dist/index.html#answers/2026/26');await page.locator('[data-answer-question="dse2026-q26"]').waitFor();assert.equal(await page.locator('[data-answer-example]').count(),9);assert.match(await page.locator('[data-answer-example="dse2026-q26-1"] .ta-analysis').innerText(),/財物掉出.*誤讀/);await page.reload();await page.locator('[data-answer-question="dse2026-q26"]').waitFor();
  assert.equal(await page.evaluate(()=>JSON.stringify(JSON.parse(localStorage.getItem(SelfStudyCore.KEY)).questions)),before,'reading answer analyses leaves student drafts intact');
  await page.goto(origin+'#answers/2024/9');await page.locator('.empty-page').waitFor();assert.equal(await page.locator('[data-answer-example]').count(),0);
  assert.deepEqual(errors,[]);console.log(JSON.stringify({questions:18,longExamples:long,shortExamples:short,objectiveOptions:options,widths:[320,390,768,1440],errors,output}));
 }finally{await browser?.close();await new Promise(r=>server.close(r));}
})().catch(e=>{console.error(e);process.exit(1)});
