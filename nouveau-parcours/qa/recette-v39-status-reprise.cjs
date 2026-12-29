const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),http=require('http'),assert=require('assert/strict');
const root=path.resolve(__dirname,'..'),prior=JSON.parse(fs.readFileSync(path.join(__dirname,'v39-previous-state.json'),'utf8')).oldNormal;
const server=http.createServer((req,res)=>{const u=new URL(req.url,'http://127.0.0.1'),n=u.pathname.slice(1)||'index.html';if(!['index.html','app.js','data.js','style.css','qpjb-design-tokens.css'].includes(n)){res.writeHead(404);res.end();return}res.setHeader('content-type',n.endsWith('.html')?'text/html':n.endsWith('.css')?'text/css':'application/javascript');res.end(fs.readFileSync(path.join(root,n)))});
(async()=>{await new Promise(r=>server.listen(0,'127.0.0.1',r));const base='http://127.0.0.1:'+server.address().port;const b=await chromium.launch({executablePath:process.env.CHROMIUM_BIN,args:['--no-sandbox','--disable-dev-shm-usage']});try{
 const p=await b.newPage({viewport:{width:320,height:568}});await p.goto(base+'/?cheat=0');
 await p.evaluate(s=>localStorage.setItem('qpjb2-encheres-v38:normal',JSON.stringify(s)),prior);await p.reload();await p.locator('#entry').click();
 await p.locator('.levels').getByRole('button',{name:'3',exact:true}).click();await p.locator('.strains').getByRole('button',{name:'3♦',exact:true}).click();await p.locator('#next').click();
 await p.locator('.status-options').getByRole('button',{name:'Auto-forcing',exact:true}).click();assert.match(await p.locator('#feedback').innerText(),/Juste · Auto-forcing/);
 const saved=await p.evaluate(()=>JSON.parse(localStorage.getItem('qpjb2-encheres-v39:normal')));assert.equal(saved.current.results[1].pick,'Auto-forcing');
 await p.locator('#suspend').click();await p.reload();await p.locator('#entry').click();assert.match(await p.locator('#feedback').innerText(),/Juste · Auto-forcing/);
 assert.deepEqual(await p.evaluate(()=>JSON.parse(localStorage.getItem('qpjb2-encheres-v39:normal'))),saved);
 await p.locator('#next').click();await p.locator('.status-options').getByRole('button',{name:'Forcing un tour',exact:true}).click();await p.locator('#next').click();
 await p.locator('.status-options').getByRole('button',{name:'Non forcing',exact:true}).click();const st=await p.evaluate(()=>JSON.parse(localStorage.getItem('qpjb2-encheres-v39:normal')));assert.equal(st.current.results[3].correct,true);assert.equal(st.current.results[3].assisted,false);
 assert.equal(st.history.at(-1).reasons.length,0);console.log('PASS 6 contrôles spécifiques statut : reprise active exacte et crédit indépendant')
 }finally{await b.close();server.close()}})().catch(e=>{console.error(e);process.exitCode=1;server.close()})
