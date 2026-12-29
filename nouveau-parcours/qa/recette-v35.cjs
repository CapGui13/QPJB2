const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),http=require('http');
const dir=path.resolve(__dirname,'..'),old=path.resolve(dir,'../candidat-v34'),D=JSON.parse(fs.readFileSync(path.join(dir,'data.js'),'utf8').replace(/^window.QPJB2_ORIGINAL_B1=/,'').replace(/;\s*$/,''));
const questions=new Map([...D.sessions.flatMap(x=>x.questions),...D.remediation].map(x=>[x.id,x]));
const out=[],measure=[];
function check(label,success,details){out.push({label,pass:!!success});if(!success)throw Error(label+' '+JSON.stringify(details||{}))}
function serve(req,res){const u=new URL(req.url,'http://127.0.0.1');const m=/^\/(old|new)\/(index\.html|app\.js|data\.js|style\.css|qpjb-design-tokens\.css)?$/.exec(u.pathname);if(!m){res.writeHead(404);res.end();return;}const f=path.join(m[1]==='old'?old:dir,m[2]||'index.html');const mime={'.html':'text/html;charset=utf-8','.css':'text/css;charset=utf-8','.js':'application/javascript;charset=utf-8'}[path.extname(f)];try{res.writeHead(200,{'Content-Type':mime,'Cache-Control':'no-store'});res.end(fs.readFileSync(f))}catch(_){res.writeHead(404);res.end()}}
const state=(p,mode,key='v35')=>p.evaluate(({mode,key})=>JSON.parse(localStorage.getItem('qpjb2-encheres-'+key+':'+mode)),{mode,key});
async function choose(p,a){if(await p.locator('.options').count()){await p.locator('.options').getByRole('button',{name:a,exact:true}).click()}else if(a==='Passe'){await p.locator('.call-actions').getByRole('button',{name:'Passe',exact:true}).click()}else{await p.locator('.levels').getByRole('button',{name:a[0],exact:true}).click();await p.locator('.strains').getByRole('button',{name:a,exact:true}).click()}}
async function metrics(p,w,h,label,correction=false){const m=await p.evaluate(()=>{let o={};for(const s of ['.hand','.auction','.options','.levels','.strains','.call-actions','#cheat-answer','#next','.feedback']){let el=document.querySelector(s);if(el){let b=el.getBoundingClientRect();o[s]={top:b.top,bottom:b.bottom,height:b.height};}}return{...o,overflow:document.documentElement.scrollWidth>innerWidth+1}});measure.push({w,h,label,...m});check(w+' '+label+' no overflow',!m.overflow,m);if(!correction){check(w+' '+label+' hand visible',m['.hand'].bottom<=h,m);const b=m['.options']||m['.call-actions'];check(w+' '+label+' decision visible',b.bottom<=h,m);if(m['#cheat-answer'])check(w+' '+label+' reveal visible',m['#cheat-answer'].bottom<=h,m)}else check(w+' '+label+' next visible',m['#next'].bottom<=h,m);return m}
(async()=>{let server=http.createServer(serve);await new Promise(r=>server.listen(0,'127.0.0.1',r));const base='http://127.0.0.1:'+server.address().port;let browser=await chromium.launch({executablePath:process.env.CHROMIUM_BIN||'/usr/bin/chromium',args:['--no-sandbox','--disable-dev-shm-usage']});try{
 for(const [w,h,touch] of [[320,568,true],[390,844,true],[1024,768,true],[1366,768,false]]){
  const c=await browser.newContext({viewport:{width:w,height:h},isMobile:touch,hasTouch:touch,reducedMotion:'reduce'}),p=await c.newPage(),errors=[],ext=[];p.on('pageerror',e=>errors.push(String(e)));await c.route('**/*',r=>r.request().url().startsWith(base)?r.continue():(ext.push(r.request().url()),r.abort()));
  await p.goto(base+'/new/');check(w+' default beta',await p.getByRole('button',{name:'Mode élève'}).isVisible());check(w+' clear full curriculum availability',await p.getByText('25 séances disponibles sur les 95 prévues.').isVisible());
  if(w===320||w===1366)await p.screenshot({path:path.join(__dirname,'v35-'+w+'-accueil.png'),fullPage:true});
  await p.locator('#entry').click();await metrics(p,w,h,'S01Q01');
  check(w+' QPJB table seats',JSON.stringify(await p.locator('.auction th').allTextContents())===JSON.stringify(['Sud','Ouest','Nord','Est']));
  check(w+' QPJB NS/EO axes & ask',await p.evaluate(()=>{let x=[...document.querySelectorAll('.auction th')].map(e=>getComputedStyle(e).backgroundColor);let ask=document.querySelector('.auction td.ask');return x[0]===x[2]&&x[1]===x[3]&&x[0]!==x[1]&&ask&&getComputedStyle(ask).backgroundColor==='rgb(98, 69, 117)'}));
  check(w+' hand first, auction second',await p.evaluate(()=>document.querySelector('.hand').getBoundingClientRect().bottom<=document.querySelector('.auction').getBoundingClientRect().top));
  for(let n=1;n<=25;n++){
   for(let i=0;i<D.sessions[n-1].questions.length;i++){
    if((n===1&&i===2)||(n>=21&&i<3)||(n===24&&i>=7)){await metrics(p,w,h,'S'+n+'Q'+(i+1));if((w===320||w===1366)&&n===22&&i===1)await p.screenshot({path:path.join(__dirname,'v35-'+w+'-texas2.png'),fullPage:true})}
    await p.locator('#cheat-answer').click();check(w+' beta correct reveal '+n+'.'+(i+1),await p.locator('#feedback').innerText().then(s=>s.includes('Réponse révélée · '+D.sessions[n-1].questions[i].answer)));
    if(n===1&&i===0||n===24&&i===1){await metrics(p,w,h,'S'+n+'Q'+(i+1)+' correction',true);if((w===320||w===1366)&&n===24&&i===1)await p.screenshot({path:path.join(__dirname,'v35-'+w+'-correction.png'),fullPage:true})}
    await p.locator('#next').click();
   }
   check(w+' summary beta '+n,await p.getByRole('heading',{name:'Séance '+n+' terminée'}).isVisible());if(n<25)await p.getByRole('button',{name:'Continuer · séance '+(n+1)}).click();
  }
  let beta=await state(p,'beta');check(w+' 276 reveals, no autonomous credit',beta.history.length===276&&beta.history.every(x=>x.revealed&&x.assisted)&&Object.values(beta.completed).every(x=>x.autonomous===0));
  await p.getByRole('button',{name:'Accueil',exact:true}).click();await p.reload();check(w+' 25 sessions persist',await p.getByText('25 / 25 séances terminées').isVisible());await p.getByRole('button',{name:'Mode élève'}).click();await p.getByText('0 / 25 séances terminées').waitFor({state:'visible'});check(w+' normal isolated',await p.getByText('0 / 25 séances terminées').isVisible());await p.locator('#entry').click();check(w+' no cheat in normal',await p.locator('#cheat-answer').count()===0);
  let errs=new Set();
  for(let n=1;n<=25;n++){
   while(true){
    const st=await state(p,'normal'),r=st.current;if(!r||r.number!==n)throw Error('wrong lesson');
    const q=questions.get(r.ids[r.pos]),isrem=r.pos>=D.sessions[n-1].questions.length;
    const target=['fitBasic','supportRaise','supportGame','responseMajor','responseMinor','forcing2','stayman','staymanSuite','texas','texasSuite','nt2Conventions','intervention','competitiveFit'].includes(q.kind)&&!errs.has(q.kind)&&q.teaching==='practice'&&!isrem;
    let a=q.answer;if(target){a=q.choices.find(x=>x!==q.answer&&x==='Passe')||q.choices.find(x=>x!==q.answer);errs.add(q.kind)}
    await choose(p,a);const f=await p.locator('#feedback').innerText();check(w+' normal '+n+'.'+(r.pos+1),f.includes(target?'Correct :':'Juste ·'));
    if(target)check(w+' fresh remediation '+q.kind,f.includes('main nouvelle'));
    if(isrem)check(w+' actual remediation '+q.kind,[2912261135,2912261620,2912262125].includes(q.origin.seed)&&q.teaching==='remediation');
    await p.locator('#next').click();if(await p.getByRole('heading',{name:'Séance '+n+' terminée'}).isVisible())break;
   }
   check(w+' summary normal '+n,await p.getByRole('heading',{name:'Séance '+n+' terminée'}).isVisible());if(n<25)await p.getByRole('button',{name:'Continuer · séance '+(n+1)}).click();
  }
  const norm=await state(p,'normal');check(w+' normal history exactly 289',norm.history.length===289&&norm.history.filter(x=>!x.correct).length===13&&norm.history.filter(x=>x.remediation).length===13&&norm.history.every(x=>!x.revealed));check(w+' guided 40 decisions',norm.history.filter(x=>x.reasons.includes('guidée')).length===40);check(w+' no credit for guided',Object.values(norm.completed).every(x=>x.autonomous<=x.total));
  await p.getByRole('button',{name:'Accueil',exact:true}).click();await p.reload();check(w+' history persisted',await p.getByText('Historique · 289 tentatives').isVisible());check(w+' no errors or network',errors.length===0&&ext.length===0,{errors,ext});await c.close();
 }
 // Actual same-origin migration from exact V3.4, not fixture-dependent.
 let c=await browser.newContext({viewport:{width:320,height:568},hasTouch:true}),p=await c.newPage();await c.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
 await p.goto(base+'/old/?cheat=0');await p.locator('#entry').click();for(let i=0;i<2;i++){let q=D.sessions[0].questions[i];await choose(p,q.answer);await p.locator('#next').click()}await p.locator('.levels').getByRole('button',{name:'2',exact:true}).click();await p.locator('#suspend').click();let prior=await state(p,'normal','v34');
 await p.goto(base+'/new/?cheat=0');await p.locator('#entry').click();let migrated=await state(p,'normal');check('actual V3.4 migration exact',JSON.stringify(migrated)===JSON.stringify(prior));check('level preserved',await p.locator('.levels [aria-pressed=true]').textContent()==='2');check('old state unchanged',JSON.stringify(await state(p,'normal','v34'))===JSON.stringify(prior));
 await p.locator('#suspend').click();check('active run not overwritten',await p.locator('#review').count()===0);await p.locator('#entry').click();check('resume same question',await p.getByText('3 / 10',{exact:true}).isVisible());
 // Test migration from a completed predecessor without needing to
 // manufacture credited proofs: use a real V3.4 beta traversal.
 await p.goto(base+'/old/?cheat=1');await p.locator('#entry').click();
 for(let n=1;n<=20;n++){
   for(let j=0;j<D.sessions[n-1].questions.length;j++){
    await p.locator('#cheat-answer').click();await p.locator('#next').click();
    if(n===18&&j===7){
      const mid=await state(p,'beta','v34');check('real old corrected answer before migration',mid.current.pos===8&&mid.current.results[7].pick==='4♥');
      await p.goto(base+'/new/?cheat=1');await p.locator('#entry').click();const revised=await state(p,'beta');
      check('rewind only corrected active item',revised.current.pos===7&&!revised.current.results[7]&&Object.keys(revised.current.results).length===7);
      check('archived old answer has no proof',revised.history.at(-1).id==='ORIG-CALL-V34-E18-08'&&revised.history.at(-1).legacy&&revised.history.at(-1).correctionVersion==='v35');
      check('unchanged prior answers',Object.entries(revised.current.results).every(([k,v])=>JSON.stringify(v)===JSON.stringify(mid.current.results[k])));
      await p.locator('#cheat-answer').click();check('new actual correct transfer',await p.locator('#feedback').textContent().then(x=>x.includes('4♣')));
      check('old V34 state untouched by V35 migration',JSON.stringify(await state(p,'beta','v34'))===JSON.stringify(mid));
      await p.goto(base+'/old/?cheat=1');await p.locator('#entry').click();
    }
   }
   if(n<20)await p.getByRole('button',{name:'Continuer · séance '+(n+1)}).click();
 }
 const oldBeta=await state(p,'beta','v34');
 // Clear only the disposable V35 test state so the same-origin complete V34
 // progression can be migrated again. Never mutate the predecessor record.
 await p.evaluate(()=>localStorage.removeItem('qpjb2-encheres-v35:beta'));
 await p.goto(base+'/new/?cheat=1');const newBeta=await state(p,'beta');
 check('20 completed sessions preserved',Object.keys(newBeta.completed).length===20&&newBeta.history.length===216);
 check('exact three prior main decisions archived',newBeta.history.filter(x=>x.correctionVersion==='v35').map(x=>x.id).join(',')==='ORIG-CALL-V34-E18-08,ORIG-CALL-V34-E18-09,ORIG-CALL-V34-E20-09'&&newBeta.history.filter(x=>x.correctionVersion==='v35').every(x=>x.legacy));
 check('old history untouched and other records identical',JSON.stringify(await state(p,'beta','v34'))===JSON.stringify(oldBeta)&&newBeta.history.every((x,j)=>x.correctionVersion==='v35'||JSON.stringify(x)===JSON.stringify(oldBeta.history[j])));
 check('entry now lesson 21 without reset',await p.locator('#entry').textContent()==='Continuer · séance 21');await p.locator('#entry').click();check('S21 first item active recap',await p.locator('.mode-chip').textContent()==='Rappel'&&await p.locator('.levels').count()===1);await c.close();
 }finally{await browser.close();server.close();fs.writeFileSync(path.join(__dirname,'recette-v35.json'),JSON.stringify(out,null,2));fs.writeFileSync(path.join(__dirname,'mesures-v35.json'),JSON.stringify(measure,null,2));console.log('assertions',out.filter(x=>x.pass).length,'/',out.length)}
})().catch(e=>{console.error(e);process.exitCode=1});
