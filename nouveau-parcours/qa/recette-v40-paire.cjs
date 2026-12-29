const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),http=require('http'),assert=require('assert/strict');
const root=path.resolve(__dirname,'..'),data=JSON.parse(fs.readFileSync(path.join(root,'data.js'),'utf8').replace(/^window.QPJB2_ORIGINAL_B1=/,'').replace(/;\s*$/,'')),prior=JSON.parse(fs.readFileSync(path.join(__dirname,'v40-previous-state.json'),'utf8')).oldBeta;
const srv=http.createServer((req,res)=>{const u=new URL(req.url,'http://127.0.0.1'),n=u.pathname.slice(1)||'index.html';if(!['index.html','app.js','data.js','style.css','qpjb-design-tokens.css'].includes(n)){res.writeHead(404);res.end();return}res.setHeader('content-type',n.endsWith('.html')?'text/html':n.endsWith('.css')?'text/css':'application/javascript');res.end(fs.readFileSync(path.join(root,n)))});
(async()=>{await new Promise(r=>srv.listen(0,'127.0.0.1',r));const base='http://127.0.0.1:'+srv.address().port;const b=await chromium.launch({executablePath:process.env.CHROMIUM_BIN,args:['--no-sandbox','--disable-dev-shm-usage']});try{
 const p=await b.newPage({viewport:{width:320,height:568}});await p.goto(base+'/?cheat=1');await p.evaluate(s=>localStorage.setItem('qpjb2-encheres-v39:beta',JSON.stringify(s)),prior);await p.reload();await p.locator('#entry').click();
 for(let n=46;n<=48;n++){for(const q of data.sessions[n-1].questions){await p.locator('#cheat-answer').click();await p.locator('#next').click()}await p.getByRole('button',{name:'Continuer · séance '+(n+1)}).click()}
 await p.locator('#cheat-answer').click();await p.locator('#next').click();
 const first=data.sessions[48].questions[1],second=data.sessions[48].questions[2],ranks=()=>p.locator('.hand-row .ranks').allTextContents();
 assert.deepEqual(await ranks(),first.hand.map(x=>x.join(' ')||'—'));assert.match(await p.locator('.question-prompt').innerText(),/Donne 1 · 1\/2/);
 await p.locator('#cheat-answer').click();await p.locator('#next').click();
 assert.deepEqual(await ranks(),second.hand.map(x=>x.join(' ')||'—'));assert.notDeepEqual(first.hand,second.hand);assert.match(await p.locator('.question-prompt').innerText(),/Donne 1 · 2\/2/);
 assert.equal(await p.locator('.auction').getAttribute('aria-label'),'Séquence : '+second.auction.join(', ')+' ; Sud à toi de parler');
 await p.locator('#suspend').click();await p.reload();await p.locator('#entry').click();assert.deepEqual(await ranks(),second.hand.map(x=>x.join(' ')||'—'));
 console.log('PASS 7 contrôles paire : rangs réels des deux mains, bonne enchère précédente, rotation et reprise exacte')
 }finally{await b.close();srv.close()}})().catch(e=>{console.error(e);process.exitCode=1;srv.close()})
