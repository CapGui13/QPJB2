const {chromium}=require('playwright'),assert=require('node:assert/strict'),http=require('node:http'),fs=require('node:fs'),path=require('node:path');
(async()=>{
 const root=__dirname,server=http.createServer((req,res)=>{const u=new URL(req.url,'http://127.0.0.1');const name=u.pathname.split('/').pop()||'index.html';if(!['index.html','app.js','data.js','style.css','qpjb-design-tokens.css'].includes(name)){res.writeHead(404).end();return}res.writeHead(200,{'Content-Type':name.endsWith('.html')?'text/html; charset=utf-8':name.endsWith('.js')?'application/javascript; charset=utf-8':'text/css; charset=utf-8','Cache-Control':'no-store'});fs.createReadStream(path.join(root,name)).pipe(res)});
 await new Promise(r=>server.listen(0,'127.0.0.1',r));const url='http://127.0.0.1:'+server.address().port+'/QPJB2-beta/';
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
 const ctx=await browser.newContext({viewport:{width:1366,height:768}}),p=await ctx.newPage();const errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.goto(url+'?cheat=1');const questions=await p.evaluate(()=>{const d=window.QPJB2_ORIGINAL_B1;return [...d.sessions.flatMap(s=>s.questions),...d.remediation].map(q=>({id:q.id,answer:q.answer,status:!!q.proof?.statusOnly,goal:!!q.proof?.goalOnly,score:!!q.proof?.scores}))});
 const key='qpjb2-encheres-v49:beta',seed=async(l,number=0)=>{await p.evaluate(({key,l,number})=>localStorage.setItem(key,JSON.stringify({version:2,completed:{},current:{number,ids:l,pos:0,results:{},help:{},choiceHelp:{},draft:{},levels:{}},history:[]})),{key,l,number});await p.reload();await p.locator('#entry').click();await p.locator('.hand').waitFor()};
 let tested=0,keyboard=0,status=0;
 for(let i=0;i<questions.length;i+=100){
  const batch=questions.slice(i,i+100);await seed(batch.map(q=>q.id));
  const result=await p.evaluate(({batch,key})=>{
   const out={keyboard:0,status:0};
   const fr=a=>a.replace(/♣/g,'T').replace(/♦/g,'K').replace(/♥/g,'C').replace(/♠/g,'P');
   for(const [i,q] of batch.entries()){
    if(q.status){
      if(document.getElementById('bid-entry'))throw Error('Keyboard on status-only '+q.id);
      const b=[...document.querySelectorAll('.options button')].find(x=>x.textContent===q.answer);
      if(!b)throw Error('Status missing '+q.id);b.click();out.status++;
    }else{
      const f=document.getElementById('bid-entry');
      if(!f)throw Error('Missing input '+q.id);f.value=fr(q.answer);f.dispatchEvent(new Event('input',{bubbles:true}));f.form.requestSubmit();out.keyboard++;
    }
    const s=JSON.parse(localStorage.getItem(key));const v=s.current.results[i];
    if(!v||v.pick!==q.answer||!v.correct||v.beta||s.history.at(-1).revealed)throw Error('Wrong result '+q.id+' '+JSON.stringify(v)+' '+document.querySelector('#bid-entry-error')?.textContent);
    if(document.getElementById('bid-entry'))throw Error('Input after answer');
    const next=document.getElementById('next');if(!next)throw Error('No next '+q.id);
    next.click();
   }return out;
  },{batch,key});tested+=batch.length;keyboard+=result.keyboard;status+=result.status;console.log('batch',i,batch.length,result);
 }
 assert.equal(tested,1457);
 // Physical keyboard in actual guided session #1; no auto-submission on partial input.
 const first=await p.evaluate(()=>window.QPJB2_ORIGINAL_B1.sessions[0].questions.map(q=>({id:q.id,answer:q.answer,choices:q.choices})));
 await seed(first.map(q=>q.id),1);assert.equal(await p.locator('#bid-entry').evaluate(el=>el===document.activeElement),true);
 await p.keyboard.type('8P');await p.keyboard.press('Enter');assert.equal(await p.locator('#feedback').count(),0);assert(await p.locator('#bid-entry-error').isVisible());
 await p.locator('#bid-entry').fill(first[0].answer.replace('♠','P').replace('♥','C').replace('♦','K').replace('♣','T'));
 // Preserve the draft across reload without changing the existing V49 key.
 const before=await p.evaluate(key=>JSON.parse(localStorage.getItem(key)),key);await p.reload();await p.locator('#entry').click();assert.equal(await p.locator('#bid-entry').inputValue(),before.current.draft[0]);
 await p.locator('#bid-entry').press('Enter');assert(await p.locator('#feedback').isVisible());assert.match(await p.locator('#feedback h3').innerText(),/Juste/);
 const got=await p.evaluate(key=>JSON.parse(localStorage.getItem(key)),key);assert.equal(got.current.results[0].pick,first[0].answer);assert.equal(got.current.results[0].assisted,true);
 await p.locator('#feedback').press('Enter');assert.equal(await p.locator('#bid-entry').inputValue(),'');
 // Existing data, normal and test storage isolation, 4 viewport classes and a long sequence/goal/status.
 for(const width of [1366,768,375,320]){
  await p.setViewportSize({width,height:width>=700?800:667});
  const targets=[questions.find(q=>q.goal),questions.find(q=>q.status),questions.find(q=>q.score),questions[0],questions.at(-1)];
  for(const q of targets){
   await seed([q.id]);const geom=await p.evaluate(()=>{const r=s=>{const x=document.querySelector(s)?.getBoundingClientRect();return x?{left:x.left,top:x.top,right:x.right,bottom:x.bottom}:null};return {h:r('.hand-column'),a:r('.auction-column'),d:r('.decision-panel'),table:r('.table-panel'),w:document.documentElement.scrollWidth,client:innerWidth}});
   assert(geom.d.top>=geom.table.bottom-1,JSON.stringify(geom));assert(geom.w<=geom.client+1,JSON.stringify(geom));
   if(q.goal)assert.equal(geom.a,null);else if(width>=700){assert(Math.abs(geom.h.top-geom.a.top)<2);assert(geom.a.left>=geom.h.right);}
   if(width===1366&&q.id===questions[0].id&&process.env.SCREENSHOT)await p.screenshot({path:process.env.SCREENSHOT});
  }
 }
 await p.goto(url);await p.locator('#entry').click();assert.equal(await p.locator('#cheat-answer').count(),0);
 assert.equal(await p.evaluate(()=>window.QPJB2_ORIGINAL_B1.sessions.length),95);assert.equal((await p.locator('footer').innerText()).includes('V5.0'),true);
 assert.deepEqual(errors,[]);console.log('PASS',tested,'questions,',keyboard,'keyboard answers,',status,'status buttons, 20 layout cases, actual physical keyboard, draft and mode isolation');
 await browser.close();server.close()
})().catch(e=>{console.error(e);process.exit(1)});
