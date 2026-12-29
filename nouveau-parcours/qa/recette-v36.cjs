const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),http=require('http');
const dir=path.resolve(__dirname,'..'),old=path.resolve(dir,'../candidat-v35'),D=JSON.parse(fs.readFileSync(path.join(dir,'data.js'),'utf8').replace(/^window.QPJB2_ORIGINAL_B1=/,'').replace(/;\s*$/,''));
const questions=new Map([...D.sessions.flatMap(x=>x.questions),...D.remediation].map(x=>[x.id,x]));
const out=[],measure=[];
function check(label,success,details){out.push({label,pass:!!success});if(!success)throw Error(label+' '+JSON.stringify(details||{}))}
function serve(req,res){const u=new URL(req.url,'http://127.0.0.1');const m=/^\/(old|new)\/(index\.html|app\.js|data\.js|style\.css|qpjb-design-tokens\.css)?$/.exec(u.pathname);if(!m){res.writeHead(404);res.end();return;}const f=path.join(m[1]==='old'?old:dir,m[2]||'index.html');const mime={'.html':'text/html;charset=utf-8','.css':'text/css;charset=utf-8','.js':'application/javascript;charset=utf-8'}[path.extname(f)];try{res.writeHead(200,{'Content-Type':mime,'Cache-Control':'no-store'});res.end(fs.readFileSync(f))}catch(_){res.writeHead(404);res.end()}}
const state=(p,mode,key='v36')=>p.evaluate(({mode,key})=>JSON.parse(localStorage.getItem('qpjb2-encheres-'+key+':'+mode)),{mode,key});
async function choose(p,a){if(await p.locator('.options').count()){await p.locator('.options').getByRole('button',{name:a,exact:true}).click()}else if(a==='Passe'){await p.locator('.call-actions').getByRole('button',{name:'Passe',exact:true}).click()}else{await p.locator('.levels').getByRole('button',{name:a[0],exact:true}).click();await p.locator('.strains').getByRole('button',{name:a,exact:true}).click()}}
async function metrics(p,w,h,label,correction=false){const m=await p.evaluate(()=>{let o={};for(const s of ['.hand','.auction','.options','.levels','.strains','.call-actions','#cheat-answer','#next','.feedback']){let el=document.querySelector(s);if(el){let b=el.getBoundingClientRect();o[s]={top:b.top,bottom:b.bottom,height:b.height};}}return{...o,overflow:document.documentElement.scrollWidth>innerWidth+1}});measure.push({w,h,label,...m});check(w+' '+label+' no overflow',!m.overflow,m);if(!correction){check(w+' '+label+' hand visible',m['.hand'].bottom<=h,m);const b=m['.options']||m['.call-actions'];check(w+' '+label+' decision visible',b.bottom<=h,m);if(m['#cheat-answer'])check(w+' '+label+' reveal visible',m['#cheat-answer'].bottom<=h,m)}else check(w+' '+label+' next visible',m['#next'].bottom<=h,m)}
(async()=>{let server=http.createServer(serve);await new Promise(r=>server.listen(0,'127.0.0.1',r));const base='http://127.0.0.1:'+server.address().port;let browser=await chromium.launch({executablePath:process.env.CHROMIUM_BIN||'/usr/bin/chromium',args:['--no-sandbox','--disable-dev-shm-usage']});try{
 const errors=[],ext=[];
 async function context(w,h,touch){const c=await browser.newContext({viewport:{width:w,height:h},isMobile:touch,hasTouch:touch,reducedMotion:'reduce'}),p=await c.newPage();p.on('pageerror',e=>errors.push(String(e)));await c.route('**/*',r=>r.request().url().startsWith(base)?r.continue():(ext.push(r.request().url()),r.abort()));return[c,p]}
 let [c,p]=await context(1366,768,false);
 await p.goto(base+'/new/?cheat=1');check('initial group N1 open, N2 closed',await p.locator('[data-level="1"]').evaluate(e=>e.open)&&!await p.locator('[data-level="2"]').evaluate(e=>e.open));check('N2 locked prior to completing N1',await p.locator('[data-level="2"] button').count()===0);
 await p.goto(base+'/old/?cheat=1');await p.locator('#entry').click();let pre25;
 for(let n=1;n<=25;n++){
  for(let i=0;i<D.sessions[n-1].questions.length;i++){await p.locator('#cheat-answer').click();await p.locator('#next').click()}
  check('predecessor beta lesson '+n,await p.getByRole('heading',{name:'Séance '+n+' terminée'}).isVisible());
  if(n===24)pre25=await state(p,'beta','v35');
  if(n<25)await p.getByRole('button',{name:'Continuer · séance '+(n+1)}).click();
 }
 const oldBeta=await state(p,'beta','v35');check('actual predecessor beta complete',oldBeta.history.length===276&&Object.keys(oldBeta.completed).length===25&&oldBeta.history.every(x=>x.revealed));console.log('real predecessor beta complete');
 await p.goto(base+'/old/?cheat=0');await p.locator('#entry').click();
 for(let n=1;n<=25;n++){
  for(let i=0;i<D.sessions[n-1].questions.length;i++){
    const q=D.sessions[n-1].questions[i];await choose(p,q.answer);check('predecessor normal '+n+'.'+(i+1),await p.locator('#feedback').textContent().then(x=>x.includes('Juste ·')));await p.locator('#next').click();
    if(n===25&&i===1){
      await p.locator('.levels').getByRole('button',{name:'2',exact:true}).click();await p.locator('#suspend').click();const active=await state(p,'normal','v35');
      await p.goto(base+'/new/?cheat=0');await p.locator('#entry').click();
      check('actual active migration exact',JSON.stringify(await state(p,'normal'))===JSON.stringify(active));
      check('level draft preserved',await p.locator('.levels [aria-pressed=true]').textContent()==='2');
      check('old active state unchanged',JSON.stringify(await state(p,'normal','v35'))===JSON.stringify(active));
      await p.goto(base+'/old/?cheat=0');await p.locator('#entry').click();
    }
  }
  check('predecessor normal lesson '+n,await p.getByRole('heading',{name:'Séance '+n+' terminée'}).isVisible());if(n<25)await p.getByRole('button',{name:'Continuer · séance '+(n+1)}).click();
 }
 const oldNormal=await state(p,'normal','v35');check('actual predecessor normal complete',oldNormal.history.length===276&&Object.keys(oldNormal.completed).length===25&&oldNormal.history.every(x=>!x.revealed));console.log('real predecessor normal complete');
 await p.evaluate(()=>localStorage.removeItem('qpjb2-encheres-v36:normal'));
 await p.goto(base+'/new/?cheat=0');check('actual complete normal migration exact',JSON.stringify(await state(p,'normal'))===JSON.stringify(oldNormal));
 await p.goto(base+'/new/?cheat=1');check('actual complete beta migration exact',JSON.stringify(await state(p,'beta'))===JSON.stringify(oldBeta));
 check('old mode states both untouched',JSON.stringify(await state(p,'beta','v35'))===JSON.stringify(oldBeta)&&JSON.stringify(await state(p,'normal','v35'))===JSON.stringify(oldNormal));
 let [bridge,bridgePage]=await context(390,844,true);await bridgePage.goto(base+'/old/?cheat=1');
 await bridgePage.evaluate(x=>localStorage.setItem('qpjb2-encheres-v35:beta',JSON.stringify(x)),pre25);
 await bridgePage.goto(base+'/new/?cheat=1');check('actual 24-complete state migrates',JSON.stringify(await state(bridgePage,'beta'))===JSON.stringify(pre25));check('S25 gate active',await bridgePage.locator('#entry').textContent()==='Continuer · séance 25');check('N2 still collapsed and no shortcut',!await bridgePage.locator('[data-level="2"]').evaluate(e=>e.open)&&await bridgePage.locator('[data-level="2"] button').count()===0);
 await bridgePage.locator('#entry').click();for(let i=0;i<D.sessions[24].questions.length;i++){await bridgePage.locator('#cheat-answer').click();await bridgePage.locator('#next').click()}
 check('S25 final completion points S26',await bridgePage.getByRole('button',{name:'Continuer · séance 26'}).isVisible());await bridgePage.getByRole('button',{name:'Accueil',exact:true}).click();check('N1 closes N2 opens after actual S25',!await bridgePage.locator('[data-level="1"]').evaluate(e=>e.open)&&await bridgePage.locator('[data-level="2"]').evaluate(e=>e.open));await bridge.close();
 for(const [w,h,touch] of [[1366,768,false],[320,568,true],[390,844,true],[1024,768,false]]){
   let cx,pp;if(w===1366){cx=c;pp=p}else{[cx,pp]=await context(w,h,touch);await pp.goto(base+'/old/?cheat=1');await pp.evaluate(({a,b})=>{localStorage.setItem('qpjb2-encheres-v35:beta',JSON.stringify(a));localStorage.setItem('qpjb2-encheres-v35:normal',JSON.stringify(b))},{a:oldBeta,b:oldNormal});await pp.goto(base+'/new/?cheat=1')}
   check(w+' 30 sessions available',await pp.getByText('30 séances disponibles sur les 95 prévues.').isVisible());check(w+' correct N2 entry',await pp.locator('#entry').textContent()==='Continuer · séance 26');
   check(w+' group N1 closed N2 open',!await pp.locator('[data-level="1"]').evaluate(e=>e.open)&&await pp.locator('[data-level="2"]').evaluate(e=>e.open));
   check(w+' 5 of 25 N2 available',await pp.getByText('5 séances disponibles sur 25',{exact:true}).isVisible());
   if(w===320||w===1366)await pp.screenshot({path:path.join(__dirname,'v36-'+w+'-accueil.png'),fullPage:true});
   await pp.locator('#entry').click();check(w+' recap on entry N2',await pp.locator('.mode-chip').textContent()==='Rappel');check(w+' QPJB seat order',JSON.stringify(await pp.locator('.auction th').allTextContents())===JSON.stringify(['Sud','Ouest','Nord','Est']));
   for(let n=26;n<=30;n++){
    for(let i=0;i<D.sessions[n-1].questions.length;i++){
     if(i<3||n===30&&i===4)await metrics(pp,w,h,'S'+n+'Q'+(i+1));
     if((w===1366||w===320)&&n===29&&i===1)await pp.screenshot({path:path.join(__dirname,'v36-'+w+'-bicolore.png'),fullPage:true});
     await pp.locator('#cheat-answer').click();check(w+' beta reveal '+n+'.'+(i+1),await pp.locator('#feedback').innerText().then(x=>x.includes('Réponse révélée · '+D.sessions[n-1].questions[i].answer)));
     if(n===29&&i===2){await metrics(pp,w,h,'S29Q3 correction',true);if(w===320||w===1366)await pp.screenshot({path:path.join(__dirname,'v36-'+w+'-correction.png'),fullPage:true})}
     await pp.locator('#next').click();
    }
    check(w+' beta summary '+n,await pp.getByRole('heading',{name:'Séance '+n+' terminée'}).isVisible());if(n<30)await pp.getByRole('button',{name:'Continuer · séance '+(n+1)}).click();
   }
   const beta=await state(pp,'beta');check(w+' all 56 beta no independent credit',beta.history.length===332&&beta.history.slice(276).every(x=>x.revealed&&x.assisted)&&Object.values(beta.completed).every(x=>x.autonomous===0));
   await pp.getByRole('button',{name:'Accueil',exact:true}).click();await pp.reload();check(w+' complete persisted',await pp.getByText('30 / 30 séances terminées').isVisible());await pp.getByRole('button',{name:'Mode élève'}).click();await pp.getByText('25 / 30 séances terminées').waitFor({state:'visible'});check(w+' mode isolation exact',JSON.stringify(await state(pp,'normal'))===JSON.stringify(oldNormal));await pp.locator('#entry').click();check(w+' student no reveal',await pp.locator('#cheat-answer').count()===0);
   let errs=new Set();
   for(let n=26;n<=30;n++){
    while(true){
     const st=await state(pp,'normal'),r=st.current;check(w+' active new lesson '+n,r.number===n);
     const q=questions.get(r.ids[r.pos]),isrem=r.pos>=D.sessions[n-1].questions.length,target=['rebidNT','rebidSingle','rebidEco','rebidCostly'].includes(q.kind)&&!errs.has(q.kind)&&q.teaching==='practice'&&!isrem;
     let a=q.answer;if(target){a=q.choices.find(x=>x==='Passe'&&x!==q.answer)||q.choices.find(x=>x!==q.answer);errs.add(q.kind)}
     await choose(pp,a);const f=await pp.locator('#feedback').innerText();check(w+' normal '+n+'.'+(r.pos+1),f.includes(target?'Correct :':'Juste ·'));
     if(target)check(w+' fresh remediation '+q.kind,f.includes('main nouvelle'));if(isrem)check(w+' actual remediation '+q.kind,q.origin.seed===2912262630&&q.teaching==='remediation');
     await pp.locator('#next').click();if(await pp.getByRole('heading',{name:'Séance '+n+' terminée'}).isVisible())break;
    }
    check(w+' normal summary '+n,await pp.getByRole('heading',{name:'Séance '+n+' terminée'}).isVisible());if(n<30)await pp.getByRole('button',{name:'Continuer · séance '+(n+1)}).click();
   }
   const normal=await state(pp,'normal'),added=normal.history.slice(276);
   check(w+' 60 new student trials, 4 errors and remedies',added.length===60&&added.filter(x=>!x.correct).length===4&&added.filter(x=>x.remediation).length===4&&added.every(x=>!x.revealed));
   check(w+' 8 new guided assisted',added.filter(x=>x.reasons.includes('guidée')).length===8);
   await pp.getByRole('button',{name:'Accueil',exact:true}).click();await pp.reload();check(w+' student history persisted',await pp.getByText('Historique · 336 tentatives').isVisible());check(w+' old data unaffected',JSON.stringify(await state(pp,'normal','v35'))===JSON.stringify(oldNormal)&&JSON.stringify(await state(pp,'beta','v35'))===JSON.stringify(oldBeta));
   if(w===1366){await pp.locator('[data-level="1"] summary').click();check('N1 opens on click',await pp.locator('[data-level="1"]').evaluate(e=>e.open));await pp.locator('[data-level="1"] li').first().getByRole('button',{name:'Refaire'}).click();check('older lesson 1 reachable',await pp.locator('.question-meta').textContent().then(x=>x.includes('Séance 1 / 30')));await choose(pp,D.sessions[0].questions[0].answer);check('older correction preserved in new runtime',await pp.locator('#feedback').textContent().then(x=>x.includes('Juste ·')));await pp.locator('#suspend').click();check('active review preserves other lessons',Object.keys((await state(pp,'normal')).completed).length===30)}
   await cx.close();console.log('viewport complete',w);
 }
 check('zero external requests and page errors',errors.length===0&&ext.length===0,{errors,ext});
 }finally{await browser.close();server.close();fs.writeFileSync(path.join(__dirname,'recette-v36.json'),JSON.stringify(out,null,2));fs.writeFileSync(path.join(__dirname,'mesures-v36.json'),JSON.stringify(measure,null,2));console.log('assertions',out.filter(x=>x.pass).length,'/',out.length)}
})().catch(e=>{console.error(e);process.exitCode=1});
