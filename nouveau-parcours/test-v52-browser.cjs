const {chromium}=require('playwright'),assert=require('node:assert/strict'),http=require('node:http'),fs=require('node:fs'),path=require('node:path');
(async()=>{
 const baseline=path.resolve(process.env.QPJB51_BASELINE||path.resolve(__dirname,'../qpjb2-v51')),root=__dirname;let dir=baseline;
 const server=http.createServer((req,res)=>{const u=new URL(req.url,'http://127.0.0.1');const name=u.pathname.split('/').pop()||'index.html';if(!['index.html','app.js','data.js','session1-v52.js','style.css','qpjb-design-tokens.css'].includes(name)){res.writeHead(404).end();return}const file=path.join(dir,name);res.writeHead(200,{'Content-Type':name.endsWith('.html')?'text/html; charset=utf-8':name.endsWith('.js')?'application/javascript; charset=utf-8':'text/css; charset=utf-8','Cache-Control':'no-store'});fs.createReadStream(file).pipe(res)});
 await new Promise(r=>server.listen(0,'127.0.0.1',r));const url='http://127.0.0.1:'+server.address().port+'/QPJB2-beta/',browser=await chromium.launch({executablePath:process.env.CHROMIUM,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
 const ctx=await browser.newContext({viewport:{width:1366,height:800}}),a=await ctx.newPage(),b=await ctx.newPage(),c=await ctx.newPage();const oldKey='qpjb2-encheres-v49:beta',oldNormal='qpjb2-encheres-v49:normal',key='qpjb2-encheres-v52:beta',normal='qpjb2-encheres-v52:normal';
 const seeded={version:2,completed:{1:{total:10,autonomous:0}},current:null,history:[]};const read=(p,k)=>p.evaluate(k=>JSON.parse(localStorage.getItem(k)),k);
 await a.goto(url+'?cheat=1');await a.evaluate(({k,n,s})=>{localStorage.setItem(k,JSON.stringify(s));localStorage.setItem(n,JSON.stringify(s));localStorage.setItem('test-other-app','preserve')},{k:oldKey,n:oldNormal,s:seeded});
 await a.reload();await b.goto(url+'?cheat=1');await c.goto(url);
 // Reproduce V5.1 stale-tab resurrection on real Chromium.
 await a.locator('#reset-progress').click();await a.locator('#confirm-reset').click();assert.deepEqual((await read(a,oldKey)).completed,{});
 await b.locator('#entry').click();assert.equal((await read(a,oldKey)).completed['1'].total,10);console.log('V5.1 bug reproduced in two tabs, other mode untouched');
 // Capture an actually in-progress old lesson and its exact IDs/history for migration.
 await a.evaluate(k=>localStorage.removeItem(k),oldKey);await a.reload();await a.locator('#entry').click();
 await a.locator('#cheat-answer').click();await a.locator('#next').click();const legacy=await read(a,oldKey);
 assert.equal(legacy.current.number,1);assert.equal(legacy.current.pos,1);
 dir=root;await a.reload();assert.match(await a.locator('#entry').innerText(),/Reprendre/);await a.locator('#entry').click();
 assert.deepEqual(await read(a,key),legacy);assert.equal(await a.locator('.ranks').count(),4);await a.locator('#cheat-answer').click();await a.locator('#next').click();assert.equal((await read(a,key)).current.pos,2);
 // A previously stored V49 legacy run and original history continue to be accepted.
 await a.locator('#suspend').click();await a.locator('#reset-progress').click();await a.locator('#confirm-reset').click();
 const cleared=await read(a,key);assert.deepEqual(cleared.completed,{});assert.equal(cleared.current,null);assert(cleared.resetEpoch);await a.locator('#entry').click();
 const fresh=await read(a,key);const data=await a.evaluate(()=>window.QPJB2_ORIGINAL_B1.sessions[0].questions.map(q=>({id:q.id,a:q.answer})));assert.deepEqual(fresh.current.ids,data.map(q=>q.id));assert.deepEqual(data.map(x=>x.a),['Passe','1♣','1♠','1SA','1♦','Passe','1♥','1♣','2SA','1♦']);
 // Two tabs on updated version: a stale tab must abandon its old run on reset, and cannot restore it.
 await a.locator('#suspend').click();await b.reload();await b.locator('#entry').click();await b.locator('#bid-entry').fill('1T');
 const oldEpoch=(await read(b,key)).resetEpoch;
 await a.locator('#reset-progress').click();await a.locator('#confirm-reset').click();
 await b.locator('#entry').waitFor({timeout:5000});assert.match(await b.locator('#entry').innerText(),/séance 1/);
 const post=await read(a,key);assert.notEqual(post.resetEpoch,oldEpoch);assert.deepEqual(post.completed,{});assert.equal(post.current,null);assert.deepEqual(post.history,[]);
 // Simulate an already-open V5.1 tab still writing its obsolete snapshot.
 await c.evaluate(({k,s})=>localStorage.setItem(k,JSON.stringify(s)),{k:oldKey,s:seeded});
 assert.deepEqual(await read(a,key),post);assert.deepEqual(await read(a,oldKey),seeded);
 await b.locator('#entry').click();assert.equal((await read(a,key)).current.number,1);assert.deepEqual((await read(a,key)).completed,{});
 assert.deepEqual(await read(c,oldNormal),seeded);assert.equal(await read(c,normal),null);assert.equal(await a.evaluate(()=>localStorage.getItem('test-other-app')),'preserve');
 // A withheld storage event still cannot cause a stale save (pre-save check).
 await ctx.close();const ctx2=await browser.newContext();const x=await ctx2.newPage(),y=await ctx2.newPage();
 await y.addInitScript(()=>{window.addEventListener('storage',e=>e.stopImmediatePropagation(),true)});
 await x.goto(url+'?cheat=1');await x.evaluate(({k,s})=>localStorage.setItem(k,JSON.stringify(s)),{k:key,s:seeded});await x.reload();await y.goto(url+'?cheat=1');
 await x.locator('#reset-progress').click();await x.locator('#confirm-reset').click();
 assert.match(await y.locator('#entry').innerText(),/séance 2/);await y.locator('#entry').click();
 assert.equal((await read(x,key)).current,null);assert.deepEqual((await read(x,key)).completed,{});assert.match(await y.locator('#entry').innerText(),/séance 1/);
 console.log('PASS legacy active progress retained, balanced fresh session, same-mode reset sync, pre-save guard without storage event, other mode unaffected.');
 await ctx2.close();await browser.close();server.close();
})().catch(e=>{console.error(e);process.exit(1)});
