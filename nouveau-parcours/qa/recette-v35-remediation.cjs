const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),http=require('http'),assert=require('assert/strict');
const root=path.resolve(__dirname,'..'),old=path.resolve(root,'../candidat-v34');let count=0;
function check(value,message){assert.ok(value,message);count++}
const server=http.createServer((req,res)=>{const u=new URL(req.url,'http://127.0.0.1');let m=/^\/(v34|v35)\/(index\.html|app\.js|data\.js|style\.css|qpjb-design-tokens\.css)?$/.exec(u.pathname);if(!m){res.writeHead(404).end();return}const f=path.join(m[1]==='v34'?old:root,m[2]||'index.html');const mime={'.html':'text/html;charset=utf-8','.css':'text/css;charset=utf-8','.js':'application/javascript;charset=utf-8'}[path.extname(f)];res.writeHead(200,{'Content-Type':mime,'Cache-Control':'no-store'});res.end(fs.readFileSync(f))});
(async()=>{await new Promise(r=>server.listen(0,'127.0.0.1',r));const base='http://127.0.0.1:'+server.address().port;let b=await chromium.launch({executablePath:process.env.CHROMIUM_BIN||'/usr/bin/chromium',args:['--no-sandbox','--disable-dev-shm-usage']});try{
 const c=await b.newContext({viewport:{width:1366,height:768}}),p=await c.newPage();await c.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
 await p.goto(base+'/v34/?cheat=0');
 // Supplemental fixture: only stage the exact old targeted-review queue.
 // The actual answer, correction and migration are executed through UI.
 await p.evaluate(()=>localStorage.setItem('qpjb2-encheres-v34:normal',JSON.stringify({version:2,completed:{},current:{number:0,ids:['ORIG-CALL-V34-E99-14'],pos:0,results:{},help:{},choiceHelp:{},draft:{},levels:{}},history:[]})));
 await p.reload();await p.locator('#entry').click();await p.locator('.levels').getByRole('button',{name:'4',exact:true}).click();await p.locator('.strains').getByRole('button',{name:'4♥',exact:true}).click();
 check((await p.locator('#feedback').textContent()).includes('Juste'),'old normal answer');
 const prior=await p.evaluate(()=>JSON.parse(localStorage.getItem('qpjb2-encheres-v34:normal')));
 check(prior.current.results[0].pick==='4♥'&&prior.history.length===1,'old real UI recorded');
 await p.goto(base+'/v35/?cheat=0');await p.locator('#entry').click();
 const migrated=await p.evaluate(()=>JSON.parse(localStorage.getItem('qpjb2-encheres-v35:normal')));
 check(migrated.current.pos===0&&!migrated.current.results[0],'active remediation reopened');
 check(migrated.history[0].legacy&&migrated.history[0].correctionVersion==='v35','no retrocredit');
 check(await p.locator('#feedback').count()===0,'no old feedback');
 await p.locator('.levels').getByRole('button',{name:'4',exact:true}).click();await p.locator('.strains').getByRole('button',{name:'4♣',exact:true}).click();
 check((await p.locator('#feedback').textContent()).includes('Juste'),'new normal answer');
 await p.locator('#next').click();
 const finish=await p.evaluate(()=>JSON.parse(localStorage.getItem('qpjb2-encheres-v35:normal')));
 check(finish.current===null&&finish.history.length===2&&finish.history[0].legacy&&!finish.history[1].legacy&&finish.history[1].correct,'separate new proof');
 check(JSON.stringify(await p.evaluate(()=>JSON.parse(localStorage.getItem('qpjb2-encheres-v34:normal'))))===JSON.stringify(prior),'old state unchanged');
 console.log('PASS',count,'targeted normal remediation migration');
 }finally{await b.close();server.close()}})().catch(e=>{console.error(e);process.exitCode=1;server.close()});
