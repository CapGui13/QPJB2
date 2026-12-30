const {chromium}=require('playwright'),assert=require('node:assert/strict'),http=require('node:http'),fs=require('node:fs'),path=require('node:path');
(async()=>{
 const root=__dirname,server=http.createServer((req,res)=>{const u=new URL(req.url,'http://127.0.0.1');const name=u.pathname.split('/').pop()||'index.html';if(!['index.html','app.js','data.js','style.css','qpjb-design-tokens.css'].includes(name)){res.writeHead(404).end();return}res.writeHead(200,{'Content-Type':name.endsWith('.html')?'text/html; charset=utf-8':name.endsWith('.js')?'application/javascript; charset=utf-8':'text/css; charset=utf-8','Cache-Control':'no-store'});fs.createReadStream(path.join(root,name)).pipe(res)});
 await new Promise(r=>server.listen(0,'127.0.0.1',r));const url='http://127.0.0.1:'+server.address().port+'/QPJB2-beta/',browser=await chromium.launch({executablePath:process.env.CHROMIUM,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
 const empty={version:2,completed:{},current:null,history:[]};
 for(const width of [1366,375,320]){
  const context=await browser.newContext({viewport:{width,height:width>=700?800:667}}),p=await context.newPage();const errors=[];p.on('pageerror',e=>errors.push(e.message));await p.goto(url);
  const fixture=await p.evaluate(()=>{const d=window.QPJB2_ORIGINAL_B1.sessions[0].questions;const results=Object.fromEntries(d.map((q,i)=>[i,{pick:q.answer,correct:true,assisted:false,beta:false}]));return {version:2,completed:{},current:{number:1,ids:d.map(q=>q.id),pos:d.length,results,help:{},choiceHelp:{},draft:{},levels:{}},history:d.map(q=>({id:q.id,kind:q.kind,session:1,pick:q.answer,correct:true,assisted:false,revealed:false,mode:'normal',at:'2026-12-30T09:00:00Z',reasons:[],review:false,remediation:false}))}});
  const seed=async mode=>{const state=JSON.parse(JSON.stringify(fixture));state.history.forEach(e=>e.mode=mode);await p.evaluate(({state,mode})=>{localStorage.setItem('qpjb2-encheres-v49:'+mode,JSON.stringify(state));localStorage.setItem('qpjb2-encheres-v48:'+mode,JSON.stringify(state));localStorage.setItem('unrelated-app','keep')},{state,mode})}
  const read=async mode=>p.evaluate(mode=>JSON.parse(localStorage.getItem('qpjb2-encheres-v49:'+mode)),mode);
  // Complete a session in each mode via the normal resume path and press Enter on the summary body.
  await seed('normal');await seed('beta');
  for(const [suffix,mode] of [['','normal'],['?cheat=1','beta']]){
   await p.goto(url+suffix);await p.locator('#entry').click();await p.locator('#continue-session').waitFor();
   assert.match(await p.locator('#continue-session').innerText(),/séance 2/);
   await p.locator('body').press('Enter');await p.locator('.hand').waitFor();let s=await read(mode);assert.equal(s.current.number,2);assert.equal(s.current.pos,0);assert.equal(s.completed[1].total,fixture.current.ids.length);
   await p.locator('#suspend').click();
   await p.locator('#reset-progress').click();await p.locator('dialog[open]').waitFor();assert.equal(await p.locator('#cancel-reset').evaluate(x=>document.activeElement===x),true);
   assert.match(await p.locator('dialog').innerText(),mode==='beta'?/mode test/:/mode test ne sera pas touché/);
   assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
   const before=await read(mode);await p.keyboard.press('Escape');assert.equal(await p.locator('dialog[open]').count(),0);assert.deepEqual(await read(mode),before);
   await p.locator('#reset-progress').click();await p.keyboard.press('Enter');assert.equal(await p.locator('dialog[open]').count(),0);assert.deepEqual(await read(mode),before);
  }
  // The other mode remains byte-identical across reset; historical fallback keys cannot revive cleared progress.
  let normalBefore=await read('normal');
  await p.locator('#reset-progress').click();await p.locator('#confirm-reset').click();await p.locator('#reset-progress-status').waitFor();
  assert.deepEqual(await read('beta'),empty);assert.deepEqual(await read('normal'),normalBefore);assert.match(await p.locator('#entry').innerText(),/séance 1/);assert(await p.locator('#reset-progress').isDisabled());
  await p.reload();assert.match(await p.locator('#entry').innerText(),/séance 1/);assert.deepEqual(await read('beta'),empty);
  await p.goto(url);const normalState=await read('normal');
  // Simulate persistence failure: show explicit error, never clear in-memory progress.
  await p.evaluate(()=>{const original=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k==='qpjb2-encheres-v49:normal')throw Error('quota');return original.call(this,k,v)}});
  await p.locator('#reset-progress').click();await p.locator('#confirm-reset').click();assert.match(await p.locator('.reset-progress-error').innerText(),/conservée/);assert.deepEqual(await read('normal'),normalState);
  await p.locator('#cancel-reset').click();await p.reload();await p.locator('#reset-progress').click();await p.locator('#confirm-reset').click();assert.deepEqual(await read('normal'),empty);assert.deepEqual(await read('beta'),empty);assert.equal(await p.evaluate(()=>localStorage.getItem('unrelated-app')),'keep');
  await p.reload();assert.match(await p.locator('#entry').innerText(),/séance 1/);
  assert.deepEqual(errors,[]);await context.close();console.log(width,'PASS summary Enter x2; Escape/Enter cancellation; test/élève isolation; reload; failure path');
 }
 await browser.close();server.close()
})().catch(e=>{console.error(e);process.exit(1)});
