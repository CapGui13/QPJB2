
const PLAY_TOPICS=[{"id":"plan-libre","name":"Construire son plan de jeu","description":"Situations ouvertes : réfléchir au plan complet, puis comparer son analyse au corrigé.","group":"Jeu du déclarant"},{"id":"plan-qcm","name":"Décisions de plan de jeu · QCM","description":"Choisir le meilleur plan parmi plusieurs propositions.","group":"Jeu du déclarant"},{"id":"impasses","name":"Impasses","description":"Placement des honneurs, impasses directes et indirectes.","group":"Jeu du déclarant"},{"id":"maniements","name":"Maniements de couleur","description":"Organiser les honneurs, préserver les fourchettes et jouer les couleurs.","group":"Jeu du déclarant"},{"id":"communications","name":"Communications et blocages","description":"Conserver les reprises et éviter de bloquer une couleur.","group":"Jeu du déclarant"},{"id":"entames","name":"Choisir l’entame","description":"Décider quelle carte entamer selon le contrat et la séquence.","group":"Jeu de la défense"},{"id":"defense","name":"Défense et signalisation","description":"Choisir la bonne carte en défense et coopérer avec son partenaire.","group":"Jeu de la défense"}];
const KEY=QPJB2Test.key('QPJB2_TRAINING_QCM_V19');let saved={},storageWarning=false;
const TRAINING_RESTORE_EPOCH=QPJB2Test.key('qpjb2-card-restore-revision'),TRAINING_RESTORE_BUSY=QPJB2Test.key('qpjb2-card-restore-inflight');
let trainingRestoreEpoch=null,trainingRestoreConflict=false;
try{trainingRestoreEpoch=localStorage.getItem(TRAINING_RESTORE_EPOCH)}catch(_){}
function trainingProgressWriteAllowed(){
 try{trainingRestoreConflict=localStorage.getItem(TRAINING_RESTORE_EPOCH)!==trainingRestoreEpoch||!!localStorage.getItem(TRAINING_RESTORE_BUSY)}catch(_){return true}
 if(trainingRestoreConflict){storageWarning=true;syncStorageNotice();return false}
 return true;
}
const SYNC_TAB=Date.now().toString(36)+'-'+Math.random().toString(36).slice(2);
let syncSeq=0,activeVisitId=null;
function syncId(){return SYNC_TAB+'-'+(++syncSeq)}
function cleanProgress(v){return v&&typeof v==='object'&&!Array.isArray(v)?v:{}}
try{const raw=localStorage.getItem(KEY);saved=raw?cleanProgress(JSON.parse(raw)):{}}
catch(e){saved={};storageWarning=true}
const initialMode='play';
let curriculumActive=false, guidedCardReturn=false, mixedCardRevision=false;
const integratedMode=initialMode==='bidding'||initialMode==='play';
const embeddedMode=window.parent!==window&&new URLSearchParams(location.search).get('embedded')==='1';
// Une iframe préchargée n'est pas encore une session élève : aucun événement
// de stockage ne doit fusionner sa copie tant que l'utilisateur n'est pas entré.
let trainingOpened=!embeddedMode;
function activateTraining(){
 if(trainingOpened)return;
 trainingOpened=true;
 try{
   const fresh=cleanProgress(JSON.parse(localStorage.getItem(KEY)||'{}'));
   const changed=JSON.stringify(fresh)!==JSON.stringify(saved);
   saved=fresh;trainingRestoreEpoch=localStorage.getItem(TRAINING_RESTORE_EPOCH);
   trainingRestoreConflict=!!localStorage.getItem(TRAINING_RESTORE_BUSY);
   storageWarning=trainingRestoreConflict;
   if(changed)render();
   else syncStorageNotice();
 }catch(_){storageWarning=true;syncStorageNotice()}
}
if(embeddedMode)document.documentElement.classList.add('qpjb-embedded');
let trainingOuterScroll=embeddedMode&&window.parent.matchMedia('(min-width: 768px) and (pointer: fine)').matches;
if(trainingOuterScroll){
 document.documentElement.classList.add('qpjb-parent-scroll');
 document.documentElement.style.setProperty('--qpjb-training-viewport-height',window.parent.innerHeight+'px');
}
function trainingScrollY(){return trainingOuterScroll?window.parent.scrollY:window.scrollY}
function trainingScrollTo(y){(trainingOuterScroll?window.parent:window).scrollTo({top:y,left:0,behavior:'instant'})}
// Les déplacements d'accompagnement sont réservés aux enchères sur écran tactile.
// Le navigateur garde le contrôle du geste si l'élève touche ou fait défiler.
let biddingScrollTimer=0;
function cancelBiddingScroll(){if(biddingScrollTimer)clearTimeout(biddingScrollTimer);biddingScrollTimer=0;}
for(const type of ['pointerdown','touchstart','wheel','keydown'])window.addEventListener(type,cancelBiddingScroll,{passive:true});
function mobileBiddingScroll(){
 return embeddedMode&&!trainingOuterScroll&&view==='quiz'&&cat!=='play'&&
  window.matchMedia('(max-width:767px), (pointer:coarse)').matches;
}
function scheduleBiddingScroll(kind,delay=0){
 cancelBiddingScroll();
 if(!mobileBiddingScroll())return;
 const exercise=id,quiz=document.querySelector('.bidding-unified');
 biddingScrollTimer=setTimeout(()=>{
   biddingScrollTimer=0;
   if(!mobileBiddingScroll()||id!==exercise||!quiz?.isConnected||trainingPendingNav)return;
   const nav=document.querySelector('#root>.footnav');
   const usable=Math.min(window.innerHeight,nav?.getBoundingClientRect().top||window.innerHeight);
   let target=null;
   if(kind==='entry'){
     const keyboard=quiz.querySelector('.bidding-free-form');
     const prompt=quiz.querySelector('.bidding-prompt')?.textContent.trim();
     const response=keyboard||(prompt==='Quelle est votre enchère ?'?quiz.querySelector('.choices'):null);
     const hand=quiz.querySelector('.suits');
     // Ne jamais masquer une consigne spécifique, ni déplacer un exercice qui tient.
     if(!response||!hand||response.getBoundingClientRect().bottom<=usable-6)return;
     // Faire apparaître le plus de contenu utile sans dépasser la main.
     target=Math.min(hand.getBoundingClientRect().top-6,response.getBoundingClientRect().bottom-usable+8);
     if(target<8)return;
   }else{
     const feedback=quiz.querySelector('.qpjb-bidding-answer-area.is-open .feedback,#bidding-free-analysis');
     if(!feedback)return;
     const r=feedback.getBoundingClientRect();
     const wanted=Math.min(r.height,Math.max(130,usable-16));
     if(r.top>=6&&r.top+wanted<=usable-6)return;
     target=r.top-8;
   }
   window.scrollTo({top:Math.max(0,window.scrollY+target),left:0,behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
 },delay);
}


// Accompagner uniquement un corrigé que l'élève vient d'ouvrir en jeu de la carte.
// L'aperçu autonome (sans iframe) et l'iframe mobile utilisent le même défilement.
let cardScrollTimer=0;
function cancelCardScroll(){if(cardScrollTimer)clearTimeout(cardScrollTimer);cardScrollTimer=0;}
for(const type of ['pointerdown','touchstart','wheel','keydown'])window.addEventListener(type,cancelCardScroll,{passive:true});
function mobileCardScroll(){
 return !trainingOuterScroll&&view==='quiz'&&cat==='play'&&
  window.matchMedia('(max-width:767px), (pointer:coarse)').matches;
}
function scheduleCardScroll(){
 cancelCardScroll();
 if(!mobileCardScroll())return;
 const exercise=id,fromY=window.scrollY;
 const reduced=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
 // Attendre la fin de l'ouverture CSS du corrigé QCM (280 ms).
 cardScrollTimer=setTimeout(()=>{
  cardScrollTimer=0;
  if(!mobileCardScroll()||id!==exercise||trainingPendingNav||Math.abs(window.scrollY-fromY)>3)return;
  const feedback=document.querySelector('#root .feedback');
  if(!feedback||!feedback.isConnected)return;
  const area=feedback.closest('.qpjb-card-answer-area');
  if(area&&(!area.classList.contains('is-open')||area.inert))return;
  const r=feedback.getBoundingClientRect();
  const nav=document.querySelector('#root>.footnav');
  const navTop=nav?.getBoundingClientRect().top;
  const usable=Math.min(window.innerHeight,navTop>20?navTop:window.innerHeight);
  if(!r.height||usable<100)return;
  const margin=8;
  // Si le bloc tient, révéler seulement la partie manquante. Pour un long texte,
  // présenter le début en laissant la lecture de la suite au geste de l'élève.
  const available=usable-2*margin;
  if(r.top>=margin&&r.bottom<=usable-margin)return;
  let delta=r.height<=available&&r.top>=margin
   ?r.bottom-usable+margin:r.top-margin;
  const maxY=Math.max(0,document.documentElement.scrollHeight-window.innerHeight);
  const target=Math.max(0,Math.min(maxY,window.scrollY+delta));
  if(Math.abs(target-window.scrollY)<4)return;
  window.scrollTo({top:target,left:0,behavior:reduced?'instant':'smooth'});
 },reduced?30:340);
}

function trainingReportHeight(){
 if(!trainingOuterScroll||!embeddedMode)return;
 const root=document.getElementById('root');if(!root)return;
 const height=Math.max(240,Math.ceil(root.getBoundingClientRect().bottom+3));
 window.parent.postMessage({type:'qpjb-training-content-height',height},location.origin);
}
let view=initialMode==='bidding'?'topics':initialMode==='play'?'playtopics':'home',cat=initialMode==='play'?'play':'',id='',status='all',ptopic='all',sessionIds=[],chosen=null,revealed=false,playSeen=false,redoAttempt=null,redoAnswered=false,forcingChoice=null,distributionChoice=null;
let biddingDraft='',biddingSequenceDraft=[],biddingSubmitted=null;
function esc(v){return String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
// Idempotente et indépendante de l'ordre de réception des événements storage.
function mergeExercise(a,b){
 if(!a||typeof a!=='object'||Array.isArray(a))return b;
 if(!b||typeof b!=='object'||Array.isArray(b))return a;
 if(JSON.stringify(a)===JSON.stringify(b))return a;
 const rev=r=>String(r._syncAt||r.history?.at(-1)?.at||r.lastAttemptAt||'')+'|'+String(r._syncId||'');
 const ra=rev(a),rb=rev(b);
 const preferred=ra===rb?(JSON.stringify(a)>=JSON.stringify(b)?a:b):(ra>rb?a:b);
 const history=new Map();
 for(const h of [...(Array.isArray(a.history)?a.history:[]),...(Array.isArray(b.history)?b.history:[])]){
   if(!h||typeof h!=='object')continue;
   const k=h.syncId?'id:'+h.syncId:'old:'+JSON.stringify([h.at,h.pick,h.ok]);
   if(!history.has(k))history.set(k,h);
 }
 const result={...(preferred===a?b:a),...preferred,history:[...history.values()].sort((x,y)=>
   String(x.at||'').localeCompare(String(y.at||''))||String(x.syncId||'').localeCompare(String(y.syncId||''))).slice(-30)};
 if(a._syncVisits||b._syncVisits){
   const visits=[...new Set([...(Array.isArray(a._syncVisits)?a._syncVisits:[]),...(Array.isArray(b._syncVisits)?b._syncVisits:[])])].sort();
   const base=Math.max(...[a,b].map(r=>Number.isInteger(r._syncBaseAttempts)?r._syncBaseAttempts:(Number.isInteger(r.attempts)?r.attempts:0)));
   result._syncBaseAttempts=base;result._syncVisits=visits;result.attempts=base+visits.length;
 }
 return result;
}
function mergeProgress(a,b){
 a=cleanProgress(a);b=cleanProgress(b);const out={};
 for(const id of [...new Set([...Object.keys(a),...Object.keys(b)])].sort())out[id]=mergeExercise(a[id],b[id]);
 return out;
}
function update(){
 if(!trainingProgressWriteAllowed())return false;
 try{
   saved=mergeProgress(saved,cleanProgress(JSON.parse(localStorage.getItem(KEY)||'{}')));
   const raw=JSON.stringify(saved);
   if(!trainingProgressWriteAllowed())return false;
   if(localStorage.getItem(KEY)!==raw)localStorage.setItem(KEY,raw);
   if(localStorage.getItem(KEY)!==raw)throw Error('storage readback mismatch');
   storageWarning=false;syncStorageNotice();return true;
 }catch(e){storageWarning=true;syncStorageNotice();return false}
}

// La progression est sauvegardée automatiquement dans ce navigateur.
function storageNotice(){if(trainingRestoreConflict)return '<div class="storage-warning" role="alert"><strong>Progression restaurée dans un autre onglet.</strong> Fermez ou rechargez cet onglet avant de continuer : aucune réponse ici ne sera enregistrée.</div>';return storageWarning?`<div class="storage-warning" role="alert"><strong>Enregistrement automatique indisponible dans ce navigateur.</strong> Vos résultats pourraient être perdus à la fermeture.</div>`:''}
// Les QCM ne sont plus reconstruits après chaque choix : synchroniser le bandeau localement.
function syncStorageNotice(){
 const root=document.getElementById('root');if(!root)return;
 const notice=root.querySelector('.storage-warning');
 if(storageWarning){if(notice&&trainingRestoreConflict)notice.outerHTML=storageNotice();else if(!notice)root.insertAdjacentHTML('afterbegin',storageNotice())}
 else if(notice)notice.remove();
}

// V7.16: preserve legacy V1 progress. Only attempts observed from now are counted
// on a legacy record; historic first-try status is unknowable, not inferred.
// V7.41 : préserver les résultats des versions antérieures.
 // Statut du dernier premier essai; compatibilité avec les résultats des anciennes versions.
function validatedState(r){
 if(!r||r.done!==true)return null;
 if(typeof r.validated==='boolean')return r.validated;
 if(r.reviewMastered===true||r.needsReview===false)return true;
 if(r.needsReview===true)return false;
 if(typeof r.firstTryOk==='boolean')return r.firstTryOk;
 return r.ok===true;
}
// Une visite sur la fiche = une nouvelle tentative. Seul son premier choix
// (ou l'autoévaluation explicite) détermine le statut validé/non validé.
function persistResult(exId,choice,correct,first,meta=null){
 const prev=(saved[exId]&&typeof saved[exId]==='object')?saved[exId]:{};
 const at=new Date().toISOString();
 if(first||!activeVisitId)activeVisitId=syncId();
 const changeId=syncId(),history=Array.isArray(prev.history)?prev.history.slice(-29):[];
 history.push({pick:choice===undefined?null:choice,ok:correct,at,syncId:changeId,...(meta||{})});
 // La base historique est inchangée ; les nouvelles visites ont des identifiants stables.
 const base=Number.isInteger(prev._syncBaseAttempts)?prev._syncBaseAttempts:(Number.isInteger(prev.attempts)?prev.attempts:0);
 const visits=Array.isArray(prev._syncVisits)?prev._syncVisits.slice():[];
 if(first&&!visits.includes(activeVisitId))visits.push(activeVisitId);
 const result={...prev,done:true,ok:correct,attempts:base+visits.length,history,
   _syncBaseAttempts:base,_syncVisits:visits,_syncAt:at,_syncId:changeId};
 if(choice!==null&&choice!==undefined)result.pick=choice;
 if(meta?.forcingPick)result.forcingPick=meta.forcingPick;
 if(meta?.distributionPick)result.distributionPick=meta.distributionPick;
 if(first){result.validated=correct;result.lastAttemptAt=at;}
 saved[exId]=result;update();return saved[exId];
}
function recordAnswer(exId,choice,correct,meta=null){
 const first=!redoAnswered;
 redoAnswered=true;
 redoAttempt={done:true,ok:correct,pick:choice,...(meta||{})};
 const record=persistResult(exId,choice,correct,first,meta);
 return {changed:true,record};
}
// N'utiliser JAMAIS le choix de la visite précédente pour dessiner la fiche.
function visibleAnswer(exId){return redoAttempt}
function restoreChoiceFocus(kind,choiceIndex,ok){
 const el=document.querySelector(`${kind==='bid'?'.choice':'.cq-option'}[data-answer-index="${choiceIndex}"]`);
 if(el&&typeof el.focus==='function')el.focus({preventScroll:true});
 let live=document.getElementById('qpjb-answer-announcement');
 if(!live){live=document.createElement('div');live.id='qpjb-answer-announcement';live.className='sr-only';live.setAttribute('role','status');live.setAttribute('aria-live','polite');live.setAttribute('aria-atomic','true');document.body.appendChild(live)}
 live.textContent='';live.textContent=ok?'Bonne réponse. Vous pouvez encore changer de choix.':'Réponse incorrecte. Vous pouvez sélectionner une autre proposition.';
}

function quitTraining(){if(embeddedMode){window.parent.postMessage({type:'qpjb-training-exit'},location.origin);return}location.assign('../')}
// Garder l'état visuel de chaque exercice pendant la navigation Précédent/Suivant.
const sessionQuizStates=new Map();
function rememberCurrentQuiz(){
 if(view!=='quiz'||!id)return;
 sessionQuizStates.set(id,{
  redoAttempt:redoAttempt?{...redoAttempt}:null,redoAnswered,
  activeVisitId,chosen,revealed,playSeen,forcingChoice,distributionChoice,biddingDraft,biddingSequenceDraft:biddingSequenceDraft.slice(),biddingSubmitted,
  alternativesOpen:!!document.querySelector('.postsolution-notes.is-open')
 });
}
function restoreQuizDetails(s){
 if(!s)return;
 if(s.alternativesOpen){
  const box=document.querySelector('.postsolution-notes');
  const button=box?.querySelector('.postsolution-trigger'),body=box?.querySelector('.postsolution-body');
  if(button&&body){box.classList.add('is-open');button.setAttribute('aria-expanded','true');body.inert=false;body.setAttribute('aria-hidden','false')}
 }
}
let trainingNavSeq=0,trainingPendingNav=null,trainingQueuedNav=null,trainingSelectSeq=0;
let trainingListScroll=0,trainingListScope='';
function trainingScope(){return cat+'|'+ptopic+'|'+status}
function trainingNavigate(action){
 if(!embeddedMode){action();return}
 if(trainingPendingNav){trainingQueuedNav=action;return}
 const seq=++trainingNavSeq;
 trainingPendingNav={seq,action};
 window.parent.postMessage({type:'qpjb-training-nav-request',seq},location.origin);
}
// Annoncer les changements d'écran aux lecteurs d'écran sans décaler la page.
// Le <main> a tabindex=-1, et Tab retourne dans l'ordre normal des contrôles.
function focusTrainingPage(){
 if(typeof document==='undefined')return;
 const root=document.getElementById('root');if(!root)return;
 const label=view==='quiz'&&current()
   ?'Exercice '+seqNum(current())+' — '+title()
   :view==='list'||view==='plays'?'Liste des exercices — '+title()
   :view==='topics'?'Thèmes des enchères'
   :view==='playtopics'?'Thèmes du jeu de la carte':'Accueil de l’entraînement';
 root.setAttribute('aria-label',label);
 root.focus({preventScroll:true});
}
let trainingTopicsScroll={topics:0,playtopics:0};
function trainingApplyPage(next,restoreList=false,recordRoute=true){
 cancelBiddingScroll();cancelCardScroll();
 // An old browser route must never reopen a quarantined or unknown exercise.
 if(next==='quiz'&&!availableExercise(id)){next='list';id='';sessionIds=[];}
 view=next;redoAttempt=null;redoAnswered=false;activeVisitId=null;chosen=null;revealed=false;playSeen=false;forcingChoice=null;distributionChoice=null;biddingDraft='';biddingSequenceDraft=[];biddingSubmitted=null;
 const previous=next==='quiz'?sessionQuizStates.get(id):null;
 if(previous){
  redoAttempt=previous.redoAttempt?{...previous.redoAttempt}:null;
  redoAnswered=previous.redoAnswered;activeVisitId=previous.activeVisitId;
  chosen=previous.chosen;revealed=previous.revealed;playSeen=previous.playSeen;forcingChoice=previous.forcingChoice||null;distributionChoice=previous.distributionChoice||null;biddingDraft=previous.biddingDraft||'';biddingSequenceDraft=previous.biddingSequenceDraft||[];biddingSubmitted=previous.biddingSubmitted||null;
 }
 render();restoreQuizDetails(previous);
 if(restoreList&&trainingListScope===trainingScope()){
   requestAnimationFrame(()=>trainingScrollTo(trainingListScroll));
 }else if(next==='topics'||next==='playtopics'){
   requestAnimationFrame(()=>trainingScrollTo(trainingTopicsScroll[next]||0));
 }else trainingScrollTo(0);
 requestAnimationFrame(focusTrainingPage);
 if(next==='quiz'&&cat!=='play')scheduleBiddingScroll('entry',210);
 if(recordRoute&&embeddedMode){
   window.parent.postMessage({type:'qpjb-training-route',route:{
     view,cat,id,status,ptopic,randomMode,sessionIds:sessionIds.slice()
   }},location.origin);
 }
}
function go(v){
 if(curriculumActive&&(v==='list'||v==='playtopics'||v==='home')){location.assign(guidedCardReturn?'../quizz-parcours-fixe-preview-v17.html':'../card-curriculum.html');return}
 if(v==='home'&&integratedMode){quitTraining();return}
 const restore=v==='list'&&view==='quiz';
 if((v==='topics'||v==='playtopics')&&view==='list')trainingTopicsScroll[v]=trainingTopicsScroll[v]||0;
 trainingNavigate(()=>{if(v==='topics'||v==='playtopics')randomMode=false;trainingApplyPage(v,restore)});
}
function trainingDataFailure(error){
 const root=document.getElementById('root');
 if(root)root.innerHTML='<section class="panel" role="alert"><h2>Chargement impossible</h2><p>Les exercices ne sont pas disponibles pour le moment. Vérifiez votre connexion, puis réessayez.</p><button class="btn" onclick="location.reload()">Réessayer</button></section>';
 console.error('QPJB data loading',error);
 trainingReportHeight();
 if(embeddedMode)window.parent.postMessage({type:'qpjb-training-error'},location.origin);
}
function typ(v,immediate=false){
 const apply=()=>{
   cat=v;status='all';ptopic='all';sessionIds=[];randomMode=false;sessionQuizStates.clear();
   trainingTopicsScroll[v==='play'?'playtopics':'topics']=0;
   trainingApplyPage(v==='play'?'playtopics':'topics',false,!immediate);
 };
 const next=()=>{if(immediate)apply();else trainingNavigate(apply)};
 if(trainingDataReady(v))next();
 else ensureTrainingData(v).then(next).catch(trainingDataFailure);
}
function topic(v){
 if(!trainingDataReady('bidding')){
  ensureTrainingData('bidding').then(()=>topic(v)).catch(trainingDataFailure);return;
 }
 trainingTopicsScroll.topics=trainingScrollY();
 trainingNavigate(()=>{cat=v;status='all';sessionIds=[];randomMode=false;sessionQuizStates.clear();trainingApplyPage('list')});
}
function playTopic(v){
 if(!trainingDataReady('play')){
  ensureTrainingData('play').then(()=>playTopic(v)).catch(trainingDataFailure);return;
 }
 trainingTopicsScroll.playtopics=trainingScrollY();
 trainingNavigate(()=>{cat='play';ptopic=v;status='all';sessionIds=[];randomMode=false;sessionQuizStates.clear();trainingApplyPage('list')});
}
function playTopicId(x){if(x.exerciseFormat==='original_free')return x.playTopic;if(x.exerciseFormat!=='carte_qcm')return x.type==='defense'?'defense':'plan-libre';return {'Plan de jeu':'plan-qcm','Impasses':'impasses','Maniements de couleur':'maniements','Communications':'communications','Entame':'entames','Défense':'defense'}[x.topic]||'plan-qcm'}
let randomMode=false;
function shuffleExercises(items){
 const a=items.slice();
 for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}
 return a;
}
function startRandomBidding(){
 const all=D.bidding.filter(x=>x.reviewStatus!=='a_verifier');
 const fresh=shuffleExercises(all.filter(x=>!saved[x.id]?.done));
 const seen=shuffleExercises(all.filter(x=>!!saved[x.id]?.done));
 const deck=[...fresh,...seen].map(x=>x.id);
 if(!deck.length)return;
 trainingNavigate(()=>{
   cat='all';status='all';ptopic='all';randomMode=true;sessionQuizStates.clear();
   sessionIds=deck;id=deck[0];trainingApplyPage('quiz');
 });
}
function startRandomPlay(){
  const all=D.play.filter(x=>x.reviewStatus!=='a_verifier');
  const fresh=shuffleExercises(all.filter(x=>!saved[x.id]?.done));
  const seen=shuffleExercises(all.filter(x=>!!saved[x.id]?.done));
  const deck=[...fresh,...seen].map(x=>x.id);
  if(!deck.length)return;
  trainingTopicsScroll.playtopics=trainingScrollY();
  trainingNavigate(()=>{
    cat='play';status='all';ptopic='all';randomMode=true;sessionQuizStates.clear();
    sessionIds=deck;id=deck[0];trainingApplyPage('quiz');
  });
}
function playBackTarget(){return randomMode?'playtopics':'list'}
function biddingBackTarget(){return randomMode?'topics':'list'}
function item(v){
 // Lists are filtered, but old routes and direct navigation can still carry an ID.
 if(!availableExercise(v))return;
 const fromList=view==='list'||view==='plays';
 if(fromList){trainingListScroll=trainingScrollY();trainingListScope=trainingScope()}
 trainingNavigate(()=>{
   if(fromList){sessionIds=filtered().map(x=>x.id);randomMode=false;sessionQuizStates.clear();}
   else rememberCurrentQuiz();
   id=v;trainingApplyPage('quiz');
 });
}
function availableExercise(v){
 const x=(cat==='play'?D.play:D.bidding).find(x=>x.id===v);
 return x&&x.reviewStatus!=='a_verifier'?x:null;
}
function current(){return availableExercise(id)}
function byDifficulty(arr){return arr.slice().sort((a,b)=>(Number(a.level)||1)-(Number(b.level)||1))}
function rel(){if(cat==='play')return byDifficulty(D.play.filter(x=>x.reviewStatus!=='a_verifier'&&(ptopic==='all'||playTopicId(x)===ptopic)));if(cat==='all')return D.categories.flatMap(c=>counted(c.id));return counted(cat)}
function seqNum(x){return String(curriculumActive?sessionIds.indexOf(x.id)+1:rel().findIndex(a=>a.id===x.id)+1).padStart(2,'0')}
function progress(arr){return arr.filter(x=>x.reviewStatus!=='a_verifier'&&saved[x.id]?.done).length}
function validatedCount(arr){return arr.filter(x=>validatedState(saved[x.id])===true).length}
function trainingBiddingTheme(x){
 if(x.theme!=='bicolore')return x.theme;
 const n=Number(x.id.match(/-(\d+)$/)?.[1]);
 return n<=2?'1m':n<=5?'redemande':'suite-repondant';
}
function counted(k){return byDifficulty(D.bidding.filter(x=>x.reviewStatus!=='a_verifier'&&trainingBiddingTheme(x)===k))}
function title(){return cat==='all'?'Toutes les enchères':cat==='play'?(PLAY_TOPICS.find(x=>x.id===ptopic)?.name||'Tout le jeu de la carte'):(D.categories.find(x=>x.id===cat)?.name||'Enchères')}
// Révisions sans altérer le statut historique « validé au premier choix ».
const REVIEW_AFTER_DAYS=30;
function reviewInformation(x,now=Date.now()){
 const record=saved[x.id],state=validatedState(record);
 if(state===false){
   const parsed=Date.parse(record?.lastAttemptAt||record?._syncAt||'');
   return {priority:0,age:Number.isFinite(parsed)?parsed:0};
 }
 if(state!==true)return null;
 // Ne pas inventer une date pour les résultats anciens sans horodatage fiable.
 const last=Date.parse(record?.lastAttemptAt||record?._syncAt||'');
 return Number.isFinite(last)&&last>0&&now-last>=REVIEW_AFTER_DAYS*86400000
   ?{priority:1,age:last}:null;
}
function orderedReview(arr){
 return arr.slice().sort((a,b)=>{
   const ra=reviewInformation(a),rb=reviewInformation(b);
   return (ra?.priority??9)-(rb?.priority??9)||
     (ra?.age??0)-(rb?.age??0)||
     (Number(a.level)||1)-(Number(b.level)||1)||
     String(a.id).localeCompare(String(b.id));
 });
}
function stat(x){const s=validatedState(saved[x.id]);return s===null?'→':s?(reviewInformation(x)?'↻':'✓'):'✕'}
function resultLabel(x){
 const s=validatedState(saved[x.id]);
 if(x.exerciseFormat==='original_free')return s===null?'Pas encore commencé':s?(reviewInformation(x)?'Révision conseillée : auto-évaluation validée il y a au moins 30 jours':'Validé par auto-évaluation'):'À retravailler : auto-évaluation non validée';
 return s===null?'Pas encore commencé':s
   ?(reviewInformation(x)?'Révision conseillée : dernier premier choix validé il y a au moins 30 jours':'Validé au premier choix')
   :'À retravailler : premier choix non validé';
}
function filtered(){
 const all=rel();
 if(status==='failed')return orderedReview(all.filter(x=>reviewInformation(x)));
 return all.filter(x=>{const s=validatedState(saved[x.id]);return status==='all'||
   (status==='todo'&&s===null)||(status==='ok'&&s===true)});
}
function pageHome(){const nb=D.counts?.bidding??D.bidding.filter(x=>x.reviewStatus!=='a_verifier').length;return `<section class="hero"><span class="badge">QPJB · Entraînement · Bêta V7.43</span><h1>À vous de jouer !</h1><p>Choisissez l'un des <strong>deux espaces d'entraînement indépendants</strong> ci-dessous : les <strong>enchères</strong> ou le <strong>jeu de la carte</strong>.</p><p class="muted" style="font-size:12px;margin-bottom:0">Les exercices sont transposés à partir de leurs documents d’origine.</p></section><div class="home-intro"><strong>Choisissez votre entraînement</strong><span>Deux parcours distincts, dans l’esprit du QPJB.</span></div><div class="grid2 home-choices"><button type="button" class="tile home-tile home-bidding" aria-label="Enchères : choisir un thème parmi les ${D.categories.length} thématiques" onclick="typ('bidding')"><span class="home-kicker">ESPACE 1 · ENCHÈRES</span><span class="home-tile-title" style="color:#292244 !important;display:block !important;font-weight:850 !important;font-size:27px !important;line-height:1.2 !important">Enchères</span><span class="home-description">Entraînez-vous aux enchères avec <strong>${nb} exercices</strong> classés par thème : réponses à l'ouverture, interventions, redemandes, etc.</span><span class="home-action">Choisir un thème d’enchères <span aria-hidden="true">→</span></span></button><button type="button" class="tile home-tile home-play" aria-label="Jeu de la carte : accéder aux ${D.counts?.play??D.play.filter(x=>x.reviewStatus!=='a_verifier').length} exercices" onclick="typ('play')"><span class="home-kicker">ESPACE 2 · JEU DE LA CARTE</span><span class="home-tile-title" style="color:#292244 !important;display:block !important;font-weight:850 !important;font-size:27px !important;line-height:1.2 !important">Jeu de la carte</span><span class="home-description">Travaillez <strong>${D.counts?.play??D.play.filter(x=>x.reviewStatus!=='a_verifier').length} situations</strong> de jeu du déclarant et de défense : étudiez les mains, réfléchissez, puis découvrez l’analyse.</span><span class="home-action">Choisir un thème de carte <span aria-hidden="true">→</span></span></button></div>`}
// Les reclassements portent uniquement sur l'index : les exercices et leurs
// identifiants/progressions restent inchangés dans les données source.
for(const c of D.categories){
 if(c.id==='ouverture')c.description='Décider de l’enchère d’ouverture.';
 if(c.id==='suite-1sa')c.group='2 · Séquences approfondies';
 if(c.group==='2 · Construction des séquences')c.group='2 · Séquences approfondies';
 if(c.id==='suite-repondant')c.description='Décision du répondant après la redemande de l’ouvreur.';
 if(c.id==='intervention')c.name='Intervenir sur une ouverture adverse';
 if(c.id==='1m')c.name='Répondre à l’ouverture de 1♣ / 1♦';
 if(c.id==='rep1M')c.name='Répondre à l’ouverture de 1♥ / 1♠';
}
D.categories=D.categories.filter(c=>c.id!=='bicolore');
const TRAINING_SOURCE_DESCRIPTION='Ces exercices sont issus de l’ensemble des numéros de Bridge Hebdo et de Bridge & Mois destinés aux débutants.';
function trainingOverview(kind){
 const isPlay=kind==='play',arr=(isPlay?D.play:D.bidding).filter(x=>x.reviewStatus!=='a_verifier'),ok=validatedCount(arr);
 return `<section class="training-overview"><h1>${isPlay?'Jeu de la carte':'Enchères'}</h1><p>${TRAINING_SOURCE_DESCRIPTION}</p><div class="training-overview-stats"><span>${isPlay?PLAY_TOPICS.length:D.categories.length} thèmes</span><span>${ok}/${arr.length} validés</span></div></section>`
}
function pageTopics(){const groups=[...new Set(D.categories.map(c=>c.group))];const section=groups.map(g=>`<section class="topic-group"><h2>${esc(g)}</h2><div class="grid2">${D.categories.filter(c=>c.group===g).map(c=>{const a=counted(c.id),ok=validatedCount(a);return `<button class="tile" onclick="topic('${c.id}')"><div class="topic-meta"><span class="badge">${a.length} exercices</span><span class="badge topic-validated">${ok}/${a.length} validés</span></div><span class="topic-title">${esc(c.name)}</span><span class="topic-description">${esc(c.description)}</span><div class="topic-progress-track" aria-hidden="true"><div style="width:${a.length?100*ok/a.length:0}%"></div></div></button>`}).join('')}</div></section>`).join('');return `${embeddedMode?trainingOverview('bidding'):`<button class="back" onclick="go('home')">← Accueil</button><h1>Enchères</h1><p class="muted">${TRAINING_SOURCE_DESCRIPTION}</p>`}<div class="training-random-action"><button type="button" class="btn training-all-button" onclick="startRandomBidding()">Exercices aléatoires →</button></div>${section}`}
function pagePlayTopics(){const gs=[...new Set(PLAY_TOPICS.map(t=>t.group))];const sections=gs.map(g=>`<section class="topic-group"><h2>${esc(g)}</h2><div class="grid2">${PLAY_TOPICS.filter(t=>t.group===g).map(t=>{const all=D.play.filter(x=>x.reviewStatus!=='a_verifier'&&playTopicId(x)===t.id),ok=validatedCount(all);return `<button class="tile" onclick="playTopic('${t.id}')"><div class="topic-meta"><span class="badge">${all.length} exercices</span><span class="badge topic-validated">${ok}/${all.length} validés</span></div><span class="topic-title">${esc(t.name)}</span><span class="topic-description">${esc(t.description)}</span><div class="pbar"><div style="width:${all.length?100*ok/all.length:0}%"></div></div></button>`}).join('')}</div></section>`).join('');return `${embeddedMode?trainingOverview('play'):`<button class="back" onclick="go('home')">← Accueil</button><h1>Jeu de la carte</h1><p class="muted">${TRAINING_SOURCE_DESCRIPTION}</p>`}<div class="training-random-action"><button type="button" class="btn training-all-button" onclick="startRandomPlay()">Exercices aléatoires →</button></div><div class="training-random-action"><a class="btn training-all-button" href="../fondamentaux.html?g=c1" target="${embeddedMode?'_top':'_self'}">Fondamentaux : lire et jouer un pli →</a><a class="btn training-all-button" href="../fondamentaux.html?g=c2" target="${embeddedMode?'_top':'_self'}">Levées et communications →</a><a class="btn training-all-button" href="../fondamentaux.html?g=c3" target="${embeddedMode?'_top':'_self'}">Impasse et passages de main →</a><a class="btn training-all-button" href="../fondamentaux.html?g=c4" target="${embeddedMode?'_top':'_self'}">Levées sûres et arrêts →</a><a class="btn training-all-button" href="../fondamentaux.html?g=c5" target="${embeddedMode?'_top':'_self'}">Préparer le plan de jeu →</a><a class="btn training-all-button" href="../fondamentaux.html?category=plans" target="${embeddedMode?'_top':'_self'}">Plans de jeu progressifs · 20 situations →</a><a class="btn training-all-button" href="../fondamentaux.html?category=defense" target="${embeddedMode?'_top':'_self'}">Défense et signalisation · 20 situations →</a></div>${sections}`}
function miniAuction(x){const items=(x.auction||[]).flat().filter(v=>v&&v!=='?');return items.length?'Séquence : '+items.slice(0,7).join(' · '):'Quelle enchère choisir ?'}
// LOT 08 R8-H : prérequis de cours visibles avant les questions, y compris en mode aléatoire.
const LOT08_R8H_IDS=new Set(['EN-BH-097-02','EN-BH-097-03','EN-BH-097-05']);
function redemandeCourseNote(){return "<section class=\"panel redemande-course\" aria-label=\"Rappels de conventions avant les exercices\"><h2>Repères à connaître avant les redemandes</h2><p>Dans le système naturel étudié, une nouvelle couleur au palier de 2 est forcing et auto-forcing ; cela ne rend pas automatiquement la manche obligatoire.</p><ul><li>Après 1♠–2♦, répéter à 2♠ reste possible avec cinq Piques. Annoncer 3♣ avec 5♠ et 4♣ est un bicolore cher atténué qui requiert environ 16 HL dans les accords retenus.</li><li>Après 1♦–2♣, le 2SA mini-maxi du SEF 2024 décrit 12–14 H ou 18–19 H, et reste forcing.</li><li>Après 1♠–2♥ naturel (au moins cinq Cœurs), notre fast arrival prévoit 4♥ directement avec un fit minimum et 3♥ avec une main plus constructive.</li></ul><p class=\"muted\">Ces repères sont les accords enseignés ici ; d'autres méthodes de paire peuvent différer.</p></section>";}
function pageList(){let arr=filtered(), all=rel();return `<button class="back" onclick="go('${cat==='play'?'playtopics':'topics'}')">← ${cat==='play'?'Thèmes de carte':'Toutes les thématiques'}</button><section class="hero"><span class="badge">${all.length} exercices</span><h1>${esc(title())}</h1><p>${cat==='play'?'Étudiez les situations de jeu, de défense et d’entame avant de découvrir l’analyse.':'Répondez à la question, puis découvrez l’explication ou comparez votre raisonnement au corrigé.'}</p><div class="list-progress">${validatedCount(all)}/${all.length} validés</div></section>${cat==='redemande'?redemandeCourseNote():''}<div class="tools"><select class="field" aria-label="Progression" onchange="status=this.value;redrawList()"><option value="all">Tous les exercices</option><option value="todo" ${status==='todo'?'selected':''}>À faire</option><option value="ok" ${status==='ok'?'selected':''}>Validés</option><option value="failed" ${status==='failed'?'selected':''}>À retravailler</option></select></div><div id="count" class="muted training-count" role="status" aria-live="polite" aria-atomic="true">${arr.length} exercice(s)</div><p class="muted training-legend">✓ Validé · ✕ À retravailler · ↻ Révision à 30 jours · → Pas encore commencé</p><div id="entries" class="list">${rows(arr)}</div>`}
const LEGACY_SVG_CONTRACTS={"JC-BH-100-01":"3SA","JC-BH-060-01":"3SA","JC-BH-120-01":"3SA","JC-BH-044-01":"3SA","JC-BH-045-01":"4♥","JC-BH-046-01":"6♥","JC-BH-047-01":"4♠"};
function neutralPlayListTitle(x){
  const direct=String(x.contract||'').trim();
  if(direct)return 'Contrat : '+direct;
  if(LEGACY_SVG_CONTRACTS[x.id])return 'Contrat : '+LEGACY_SVG_CONTRACTS[x.id];
  const m=String(x.questionText||'').match(/Contrat\s*:\s*([1-7])\s*(Sans[- ]?Atout|SA|Piques?|Cœurs?|Coeurs?|Carreaux?|Trèfles?)/i);
  return m?'Contrat : '+m[1]+' '+m[2]:'Situation à analyser';
}
function rows(arr){const numbers=new Map(rel().map((x,i)=>[x.id,String(i+1).padStart(2,'0')]));return arr.map(x=>`<button class="item" onclick="item('${x.id}')"><span class="num">Ex. ${numbers.get(x.id)||seqNum(x)}</span><span class="desc"><span class="exercise-title">${cat!=='play'?esc(biddingQuestion(x)):x.exerciseFormat==='original_free'?esc(x.prompt.length>110?(x.playTopic==='entames'?'Quelle est votre entame ?':'Situation à analyser'):x.prompt):esc(neutralPlayListTitle(x))}</span>${x.exerciseFormat==='original_free'?'<small class="muted">Réponse libre · Niveau '+esc(x.level)+'</small>':''}</span><span class="state ${validatedState(saved[x.id])===true?'ok':validatedState(saved[x.id])===false?'no':''}" title="${resultLabel(x)}" aria-label="${resultLabel(x)}">${stat(x)}</span></button>`).join('')||'<div class="panel" style="padding:18px">Aucun exercice ne correspond à ces filtres.</div>'}
function redrawList(){
 // Le filtre ne change que la liste : conserver le select, le focus et le défilement.
 const entries=document.getElementById('entries'),count=document.getElementById('count');
 if(!entries||!count){render();return}
 const arr=filtered();
 entries.innerHTML=rows(arr);
 count.textContent=arr.length+' exercice(s)';
 colorAllSuits(entries);
}
function auction(x){let a=x.auction||[];return a.length?`<table class="auc"><thead><tr><th>Sud</th><th>Ouest</th><th>Nord</th><th>Est</th></tr></thead><tbody>${a.map(r=>'<tr>'+r.map(t=>`<td class="${t.includes('?')?'ask':''}">${esc(t||'—')}</td>`).join('')+'</tr>').join('')}</tbody></table>`:''}
function hand(x){return `<div class="suits">${x.hand.map((s,i)=>`<div class="suit"><span class="sym ${i===1||i===2?'red':'black'} ${i===2?'suit-diamond':i===3?'suit-club':''}">${'♠♥♦♣'[i]}</span><span>${esc(displayHandRanks(s))}</span></div>`).join('')}</div>`}
/* Actualiser uniquement les réponses : préserver la main, les enchères et le défilement. */
function updateBiddingAnswer(x,guided=false){
 const quiz=document.querySelector('.qpjb-bid-quiz');
 const group=quiz?.querySelector('.choices');
 if(!group||!Array.isArray(x?.choices))return false;
 const options=biddingChoices(x),p=visibleAnswer(id);
 const selected=guided?chosen:(p?.done?p.pick:chosen);
 for(const button of group.querySelectorAll('.choice[data-answer-index]')){
  const b=options[Number(button.dataset.answerIndex)];
  const active=b===selected;
  button.classList.toggle('selected',active);
  // Retour visuel selon les réponses attendues, sans changer l’auto-évaluation.
  const showGrade=active&&(guided||!!p?.done);
  const correct=guided||x.forcingClassification||x.distributionClassification?biddingBidCorrect(x,b):!!p?.ok;
  button.classList.toggle('correct',showGrade&&correct);
  button.classList.toggle('wrong',showGrade&&!correct);
  button.setAttribute('aria-pressed',String(active));
 }
 const area=quiz.querySelector('.qpjb-bidding-answer-area');
 if(!area)return false;
 const open=guided?(playSeen||!!p?.done):!!p?.done;
 if(!open){
  cancelBiddingScroll();
  // Conserver le contenu masqué pendant l'animation inverse : pas de saut brutal.
  area.dataset.openRequested='no';
  area.classList.remove('is-open');
  area.setAttribute('aria-hidden','true');
  area.inert=true;
  return true;
 }
 area.dataset.openRequested='yes';
 const answerContent=area.querySelector('.qpjb-answer-content');
 answerContent.innerHTML=guided?biddingSourceCorrection(x):correctDisplay(x);
 // Le corrigé est injecté après render() : coloriser aussi ce nouveau DOM.
 // Ne traiter que le fragment ajouté, sans reconstruire la page ni l'animation.
 colorAllSuits(answerContent);
 area.removeAttribute('aria-hidden');
 area.inert=false;
 if(!area.classList.contains('is-open')){
  // Vérifier l'état au prochain frame : un second clic rapide peut avoir décoché.
  requestAnimationFrame(()=>{
   if(area.isConnected&&area.dataset.openRequested==='yes')area.classList.add('is-open');
  });
 }
 scheduleBiddingScroll('answer',290);
 return true;
}
/* Recliquer sur le choix actif revient à l'écran vierge, sans recharger l'exercice. */
function uncheckBiddingAnswer(x,guided=false){
 // Décocher masque la réponse, sans créer une nouvelle visite ni un nouveau premier essai.
 redoAttempt=null;chosen=null;revealed=false;playSeen=false;
 if(!updateBiddingAnswer(x,guided))render();
 const status=document.getElementById('source-answer-status');
 if(status)status.textContent='';
 const live=document.getElementById('qpjb-answer-announcement');
 if(live)live.textContent='';
}
// BH-085 : évaluer la classification et la réponse sur le même exercice.
function chooseForcing(value){
 const x=current();if(!x?.forcingClassification||!['forcing','non_forcing'].includes(value))return;
 if(forcingChoice===value)return;
 if(visibleAnswer(id)?.done){redoAttempt=null;chosen=null;}
 forcingChoice=value;render();
 const button=document.querySelector('.forcing-option[data-forcing-value="'+value+'"]');
 if(button)button.focus({preventScroll:true});
}
function chooseDistribution(value){
 const x=current();
 if(!x?.distributionClassification||!['reguliere','unicolore','bicolore','tricolore'].includes(value))return;
 if(distributionChoice===value)return;
 if(visibleAnswer(id)?.done){redoAttempt=null;chosen=null;}
 distributionChoice=value;render();
 const button=document.querySelector('.distribution-option[data-distribution-value="'+value+'"]');
 if(button)button.focus({preventScroll:true});
}
function respond(b){
 const x=current();if(!x)return;const options=biddingChoices(x);if(!options.includes(b))return;
 if(x.forcingClassification&&!forcingChoice)return;
 if(x.distributionClassification&&!distributionChoice)return;
 if(visibleAnswer(id)?.done&&visibleAnswer(id).pick===b){uncheckBiddingAnswer(x);return}
 chosen=b;const idx=options.indexOf(b);
 const classificationCorrect=(!x.forcingClassification||forcingChoice===x.forcingClassification)&&
  (!x.distributionClassification||distributionChoice===x.distributionClassification);
 const ok=biddingBidCorrect(x,b)&&classificationCorrect;
 recordAnswer(id,b,ok,x.forcingClassification?{forcingPick:forcingChoice}:
   x.distributionClassification?{distributionPick:distributionChoice}:null);
 if(!updateBiddingAnswer(x))render();
 restoreChoiceFocus('bid',idx,ok);
}
const REVIEWED_PRETRY_DISTRACTORS={"EN-1m-005":{"2♠":"Vous n’avez que deux Piques : cette enchère ne décrit ni une couleur ni un soutien utile."},"EN-1m-014":{"3♠":"Vous n’avez que trois Piques : cette enchère ne décrit pas votre main."},"EN-1m-017":{"Passe":"Vous êtes trop fort pour passer après l’ouverture du partenaire."},"EN-1m-024":{"2♥":"Deux Cœurs ne permettent pas d’annoncer cette majeure."},"EN-1m-026":{"2♠":"Vous n’avez que trois Piques : cette enchère décrit une couleur absente."},"EN-1M-001":{"2♠":"Votre singleton Pique ne constitue pas un soutien de la majeure ouverte par le partenaire.","2SA":"Cette main faible n’a pas la force pour inviter à Sans-Atout."},"EN-1M-002":{"2SA":"La main est trop faible pour suggérer les Sans-Atout au palier de 2.","3♠":"Le saut à 3♠ serait excessif avec seulement deux cartes à Pique et une faible force."},"EN-1M-003":{"4♣":"Vous ne disposez pas d’une couleur à Trèfle justifiant cette enchère."},"EN-1M-004":{"3♥":"Vos deux Cœurs ne permettent pas de soutenir la deuxième couleur du partenaire."},"EN-1sa-006":{"7SA":"Vous n’avez pas de garantie suffisante pour imposer le grand chelem."},"EN-1sa-009":{"3SA":"Avec une invitation et seulement 8–9 HL, vous ne pouvez pas imposer la manche à Sans-Atout."},"EN-intervention-002":{"1SA":"Cette main de 8H n’a ni la force ni la distribution requises pour une intervention à 1SA.","2♠":"Un saut à 2♠ ne peut être envisagé avec une couleur aussi faible et seulement cinq cartes."},"EN-intervention-003":{"2♣":"Vous ne détenez que deux Trèfles : cette couleur n’est pas annonçable naturellement.","2SA":"Vous n’avez ni les valeurs ni la structure pour une intervention à Sans-Atout."},"EN-intervention-005":{"1SA":"Votre main est trop forte et trop irrégulière pour une intervention par 1SA."},"EN-intervention-008":{"2SA":"La main n’est pas régulière et ne possède pas la force nécessaire à une intervention par Sans-Atout."},"EN-intervention-014":{"1♠":"Une intervention naturelle à 1♠ n’est pas fondée sur seulement quatre Piques."},"EN-intervention-015":{"2♦":"En mineure au palier de 2, votre couleur cinquième n’a pas une qualité suffisante pour intervenir."},"EN-intervention-020":{"1♥":"La main ne comporte que trois Cœurs, insuffisants pour intervenir naturellement."},"EN-intervention-021":{"1♠":"Vous ne possédez que deux Piques : une intervention naturelle à 1♠ est exclue."},"EN-intervention-024":{"1♥":"Avec seulement trois Cœurs, vous ne pouvez pas intervenir naturellement à 1♥."},"EN-intervention-028":{"1SA":"La force et la distribution ne correspondent pas à une intervention à 1SA.","1♥":"La majeure Cœur n’est que quatrième, avec une force trop faible et une main trop régulière pour une intervention naturelle."},"EN-redemande-002":{"2♠":"Vous n’avez que deux Piques : ne soutenez pas la majeure du partenaire sans fit."},"EN-redemande-003":{"2SA":"La main est irrégulière et trop limitée pour une redemande quantitative à Sans-Atout."},"EN-redemande-004":{"3SA":"La main de l’ouvreur est minimale : le partenaire n’a proposé que la manche, il ne l’a pas imposée."},"EN-redemande-018":{"3SA":"Vous n’avez ni répartition régulière ni arrêts suffisants pour choisir 3SA à ce stade.","3♥":"La répétition des Cœurs avec seulement quatre cartes risquerait d’induire le partenaire en erreur."},"EN-redemande-023":{"2♠":"Vous n’avez qu’un Pique : il n’y a pas de fit à exprimer."},"EN-redemande-024":{"2♠":"Vous ne détenez que deux Piques : ce n’est pas un soutien de la majeure du répondant."},"EN-suite-repondant-002":{"4♠":"Vous n’avez ni fit déclaré à Pique ni assez de force pour imposer une autre manche majeure."},"EN-suite-repondant-006":{"3♥":"Avec cette main faible, monter au palier de 3 serait excessif."},"EN-barrage-001":{"3♥":"Le singleton Cœur n’est pas une couleur d’ouverture possible."},"EN-barrage-002":{"1♠":"Le doubleton Pique ne constitue pas une couleur d’ouverture."},"EN-barrage-004":{"3♣":"Avec cette force en honneurs, l’ouverture de barrage à 3♣ ne convient pas."},"EN-bicolore-004":{"3♦":"Avec seulement deux Carreaux, il serait faux d’annoncer cette couleur."},"EN-BH-100-01":{"3SA":"3SA impose une manche avec une force combinée trop faible."},"EN-BH-100-02":{"2♣":"Le Stayman n’est pas indiqué sans majeure quatrième."},"EN-BH-100-03":{"2SA":"2SA ne convient pas à une main aussi forte : c’est une simple invitation à la manche."},"EN-BH-120-01":{"3SA":"Sans arrêt fiable des couleurs adverses ni jeu régulier, 3SA n’est pas indiqué."},"EN-BH-013-03":{"4♠":"4♠ imposerait la manche avec seulement une force invitante."},"EN-BH-044-01":{"2SA":"2SA est une invitation trop optimiste avec cette main sans plus-value.","2♣":"Sans majeure quatrième, un Stayman à 2♣ n’a pas d’objectif."},"EN-BH-044-02":{"2♣":"Un Stayman n’est pas utile en l’absence de majeure quatrième."},"EN-BH-044-04":{"2SA":"2SA est une invitation à la manche trop faible."},"EN-BH-047-02":{"1SA":"1SA ne convient pas automatiquement à toute main régulière riche en points après intervention adverse."},"EN-BH-065-02":{"1SA":"1SA est trop faible pour une réponse d’environ 10 beaux ou 11 H.","2♠":"Avec seulement trois Piques, pas de fit majeur garanti."},"EN-BH-071-01":{"4♠":"4♠ impose une manche trop élevée pour la force réévaluée."},"EN-BH-050-04":{"2♠":"2♠ donnerait un soutien à la majeure que le répondant n’a pas annoncée."},"EN-BH-051-01":{"2♥":"2♥ serait un soutien avec seulement trois Cœurs."},"EN-BH-051-03":{"1SA":"1SA annoncerait seulement la première zone."},"EN-BH-053-01":{"3♦":"3♦ est un saut trop élevé pour la force de cette ouverture."},"EN-BH-075-02":{"Passe":"Passe n’est pas justifié dès lors que le répondant possède les valeurs pour agir."},"EN-BH-093-02":{"Passe":"Passe n’est pas indiqué avec ces valeurs permettant une réponse."},"EN-BH-093-05":{"1SA":"1SA exprime une zone trop faible."},"EN-BH-108-01":{"2SA":"2SA inviterait à la manche avec trop peu de points."},"EN-BH-108-02":{"2♠":"2♠ ne convient pas avec seulement quatre Piques."},"EN-BH-122-01":{"3SA":"3SA imposerait la manche avec trop peu de points."},"EN-BH-122-02":{"4SA":"4SA quantitatif inviterait au chelem avec un total trop faible."},"EN-BH-122-03":{"2♣":"2♣ n’est pas indiqué sans majeure quatrième à rechercher."},"EN-BH-122-06":{"5SA":"5SA n’est pas la conclusion naturelle du petit chelem accepté."},"EN-BH-049-02":{"3♠":"Avec seulement deux Piques, annoncer un barrage à 3♠ décrirait une longueur inexistante."},"EN-BH-055-02":{"2♥":"L’As de Cœur troisième ne constitue pas une véritable couleur d’intervention à 2♥."},"EN-BH-056-01":{"3♠":"Trois Piques seulement : le saut à 3♠ ne décrit ni la distribution régulière ni une couleur naturelle suffisamment longue."},"EN-BH-056-02":{"1♠":"Deux Piques seulement : vous ne pouvez pas répondre naturellement dans cette majeure."},"EN-BH-056-03":{"1♠":"Seulement trois Piques : n’inventez pas une majeure quatrième."},"EN-BH-057-05":{"3♠":"Vous n’avez que quatre Piques, donc les répéter ne décrit pas une longue couleur autonome."},"EN-BH-057-06":{"2SA":"La main est trop faible pour une proposition à Sans-Atout."},"EN-BH-058-05":{"1♥":"Deux Cœurs ne permettent pas de rechercher naturellement un fit à Cœur."},"EN-BH-058-06":{"3♠":"Vous n’avez que trois Piques, insuffisants pour les proposer comme couleur naturelle à ce palier."},"EN-BH-067-01":{"1♠":"Deux Piques seulement : cette ouverture ne décrit pas une couleur cinquième."},"EN-BH-067-02":{"1♠":"Seulement deux Piques : une ouverture naturelle à 1♠ ne convient pas."},"EN-BH-073-01":{"3SA":"Vous n’avez pas les valeurs permettant d’imposer la manche à Sans-Atout."},"EN-BH-073-02":{"2SA":"Vous n’avez pas la force invitante demandée pour une proposition de manche."},"EN-BH-073-03":{"2♠":"Vous n’avez que trois Piques : ne soutenez pas cette majeure comme si le fit était acquis."},"EN-BH-073-04":{"2♠":"Votre singleton Pique ne constitue pas un soutien à la deuxième couleur annoncée par l’ouvreur."},"EN-BH-073-06":{"2SA":"La main est trop faible pour faire une proposition de manche à 2SA dans cette séquence."},"EN-BH-074-03":{"3♠":"Votre main ne possède que deux Piques : l’annonce de 3♠ suggérerait une couleur ou un fit majeur que vous n’avez pas.","3♥":"Avec 6-4 à Cœur, vous n’avez pas de couleur majeure à proposer naturellement au palier de 3."},"EN-BH-077-03":{"3♥":"Avec seulement deux Cœurs à la Dame, cette enchère ne décrit ni une longue couleur ni un fit."},"EN-BH-078-01":{"3♦":"Trois Carreaux à la Dame ne permettent pas d’ouvrir d’un barrage dans cette couleur."},"EN-BH-081-02":{"2♣":"Un soutien libre à 2♣ avec seulement trois Trèfles et un jeu faible ne décrit pas un soutien suffisant à l'ouverture du partenaire.","2♦":"Vous n'avez que quatre Carreaux peu solides et trop peu de force pour changer de couleur librement au palier de 2."},"EN-BH-081-05":{"2♣":"La présence de cinq Trèfles ne suffit pas : un changement de couleur libre au palier de 2 demanderait davantage de force."},"EN-BH-086-01":{"2♠":"Deux Piques seulement : pas d’ouverture naturelle majeure au palier de 2."},"EN-BH-087-01":{"3♥":"Vous n'avez que deux petits Cœurs : annoncer cette majeure inventerait une nouvelle couleur."},"EN-BH-096-02":{"1♠":"Trois Piques seulement : pas d’ouverture majeure cinquième."},"EN-BH-096-04":{"1♥":"Quatre Cœurs seulement et une main trop faible pour ouvrir naturellement de 1♥."},"EN-BH-098-03":{"1♠":"Vous n’avez que trois Piques : pas de nouvelle majeure quatrième à montrer.","1♥":"Trois Cœurs seulement : pas de fit majeur à explorer par cette réponse."},"EN-BH-098-05":{"2♠":"Trois Piques seulement : ce palier ne constitue pas une réponse naturelle adaptée.","2♥":"Trois Cœurs seulement : vous n’avez pas la majeure annoncée."},"EN-BH-099-03":{"1♦":"Trois Carreaux A-D-2 ne permettent pas d’intervenir naturellement à 1♦ malgré les honneurs."},"EN-BH-101-02":{"2♦":"Le soutien de Carreau n’est que troisième (7-5-4) et votre main est trop faible pour cette action dans la séquence proposée."},"EN-BH-102-04":{"1SA":"Le bicolore 5–5 majeur n’est pas une main à masquer par une réponse à Sans-Atout."},"EN-BH-103-01":{"2♦":"Vous ne détenez que trois petits Carreaux et trop peu de force pour un changement de couleur."},"EN-BH-113-05":{"2♣":"Trois Trèfles ne suffisent pas pour une intervention naturelle à 2♣. Votre distribution ne convient pas davantage au contre d'appel."},"EN-BH-116-06":{"3♥":"Vous ne possédez que deux Cœurs et votre partenaire n'a pas montré de longueur Cœur."},"EN-BH-117-06":{"3♠":"Avec un singleton Pique, vous n’êtes pas fitté : le soutien à 3♠ serait inapproprié."},"EN-BH-118-01":{"2♦":"Vous n’avez que trois Carreaux : les annoncer comme une seconde couleur de l’ouvreur créerait une distribution fictive."},"EN-BH-119-04":{"2♥":"Vous n’avez que deux Cœurs et votre partenaire n’en a pas annoncé : ce n’est pas votre couleur naturelle."},"EN-BH-119-05":{"3♥":"Vos trois Cœurs ne permettent pas de proposer un nouveau contrat naturel à Cœur au palier de 3."},"EN-BH-119-06":{"4♠":"Vous détenez un singleton Pique : cette couleur ne constitue pas un contrat naturel possible."},"EN-BH-123-01":{"1♠":"Trois Piques seulement ne constituent pas une vraie couleur d'intervention naturelle."},"EN-BH-123-06":{"2♣":"Avec quatre Trèfles D-V-8-3 seulement, une intervention naturelle au palier de 2 ne décrit pas une vraie longue couleur."},"EN-BH-125-04":{"1♥":"Vos deux Cœurs ne permettent pas une intervention naturelle et empêchent aussi un contre d'appel classique."},"EN-BH-125-06":{"1SA":"Cette main régulière de force modeste n'a pas les 15–18 H normalement demandés pour une intervention directe à 1SA."},"EN-BH-061-02":{"1♦":"Vos trois Carreaux R-V-9 sont insuffisants pour une intervention naturelle : ce n'est pas votre couleur longue."},"EN-BH-064-02":{"1♥":"A-4 à Cœur représente seulement deux cartes, trop peu pour une intervention naturelle dans cette majeure."},"EN-BH-068-02":{"2♣":"Avec seulement trois Trèfles et une main trop faible, soutenir l'ouverture à ce niveau serait un engagement excessif."},"EN-BH-088-04":{"1♠":"Trois Piques seulement excluent une intervention naturelle à 1♠."},"EN-BH-088-05":{"1SA":"La main est bicolore 5–5, trop faible et très irrégulière pour une intervention à Sans-Atout."},"EN-BH-088-06":{"2♦":"R-D-9-7 à Carreau est également quatrième, et ne suffit pas à justifier une intervention naturelle au palier de 2 malgré votre force."}};

// V7.31 — Nettoyage éditorial de présentation, sans modification des PDF/source.
function pedagogicText(value,x){
  let t=String(value||'').trim();
  // Une référence à une ancienne numérotation n'a plus de sens après le reclassement.
  if(x?.id==='EN-BH-086-06' && /[Qq]uestion\s*N[°ºo.]?\s*5/.test(t)){
    return 'Un jeu tricolore comporte trois couleurs d’au moins quatre cartes (4441 ou 5440). Avec deux mineures quatrièmes et un singleton, on ouvre de la mineure la plus chère.';
  }
  // Réécriture ciblée des formulations encore visibles, sans altérer les données sources.
  const direct={"EN-BH-045-06":["le corrigé préconise de passer","il est préférable de passer"],"EN-BH-046-06":["Le corrigé recommande 2♣","Annoncez 2♣"],"EN-BH-047-02":["le corrigé recommande de passer","préférez passer"],"EN-BH-066-01":["le corrigé préconise le passe","préférez Passe"],"EN-BH-071-05":["Le corrigé recommande 4♠","Annoncez 4♠"],"EN-BH-099-05":["Le corrigé préconise Passe.","Passez."],"EN-BH-103-04":["Le corrigé retient 4♠","Choisissez 4♠"],"EN-BH-112-02":["Le corrigé recommande Passe.","Passez."],"EN-BH-112-06":["Le corrigé retient Passe malgré","Passez malgré"],"EN-BH-027-01":["Le corrigé retient un soutien simple","Choisissez un soutien simple"],"EN-BH-027-02":["Le corrigé propose la manche","Proposez la manche"],"JC-BH-044-01":["Le corrigé préconise de jouer","Jouez"],"JC-BH-009-Q01":["Le corrigé propose Roi","Jouez Roi"],"JC-BH-014-Q03":["Le corrigé préconise As","Jouez As"]}[x?.id];
  if(direct)t=t.replace(direct[0],direct[1]);
  // Les explications destinées aux élèves ne citent pas la provenance du corrigé.
  t=t.replace(/\bDans le système du corrigé,?\s*/gi,'');
  t=t.replace(/\bdans le système du corrigé/gi,'');
  t=t.replace(/,\s*selon le corrigé\s*,/gi,'');
  t=t.replace(/\bselon le (?:traitement pédagogique du |traitement du |cadre du )?corrigé/gi,'');
  t=t.replace(/\bdans le cadre du corrigé/gi,'');
  t=t.replace(/\bdans le système utilisé par le corrigé/gi,'dans cette séquence');
  t=t.replace(/\ble système du corrigé prévoit\b/gi,'les conventions utilisées prévoient');
  t=t.replace(/\bdans le système de ce corrigé/gi,'dans cette séquence');
  t=t.replace(/\b(?:retenue?s?|présentée?s?) dans le corrigé/gi,'');
  // Répare les séparations laissées par des incises éditoriales.
  t=t.replace(/\s+([,.!?])/g,'$1').replace(/,\s*;/g,';').replace(/\s{2,}/g,' ').trim();
  t=t.replace(/,\s*\./g,'.').replace(/\s+\)/g,')').replace(/,\s*\)/g,')').replace(/\(\s*\)/g,'');
  return t;
}
function displayConventionWarning(x){
  if(x?.id==='EN-BH-050-05')return 'Le sens de 3♥ après un soutien simple dépend des accords de la paire.';
  if(x?.id==='EN-BH-109-03')return 'Le sens de 3♠ après un soutien simple dépend des accords de la paire.';
  return pedagogicText(x?.conventionWarning||'',x);
}

function safeDistractorNote(x,choice){
  const audited=x.presentation?.distractorNotes?.[choice];
  const revised=!!(x.presentation?.analysis||x.presentation?.choices);
  if(revised)return typeof audited==='string'&&audited.trim()?pedagogicText(audited,x):'';
  const enriched=audited||x.pretryHints?.[choice];
  if(typeof enriched==='string' && enriched.trim())return pedagogicText(enriched,x);
  const note=x.distractorNotes&&x.distractorNotes[choice];
  const expected=REVIEWED_PRETRY_DISTRACTORS[x.id]?.[choice];
  // Fail closed: not displayed before success unless exactly present in our curated list.
  return typeof note==='string' && note===expected ? pedagogicText(note,x) : '';
}
function togglePostsolution(button){
 const block=button?.closest('.postsolution-notes');
 if(!block)return;
 const open=block.classList.toggle('is-open');
 button.setAttribute('aria-expanded',String(open));
 const body=block.querySelector('.postsolution-body');
 if(body){body.inert=!open;body.setAttribute('aria-hidden',String(!open))}
}
function postSolutionAlternatives(x){
  // Même commentaire court pendant l'essai et après la réussite ;
  // les anciennes notes restent intactes dans D et servent de repli
  // pour les rubriques qui n'ont pas encore été retravaillées.
  const entries=(cat==='play'?(x.choices||[]):biddingChoices(x)).filter(choice=>!(cat==='play'?choice===x.correct:biddingBidCorrect(x,choice))).map(choice=>{
    const audited=cat==='play'?null:x.presentation?.distractorNotes?.[choice];
    const revised=cat!=='play'&&(x.presentation?.analysis||x.presentation?.choices);
    const short=audited||(revised?null:x.pretryHints?.[choice]);
    const legacy=revised?null:x.distractorNotes?.[choice];
    const note=typeof short==='string'&&short.trim()?short:legacy;
    return [choice,pedagogicText(note,x)];
  }).filter(([choice,note])=>typeof note==='string'&&note.trim());
  if(!entries.length)return '';
  return `<div class="postsolution-notes"><button type="button" class="postsolution-trigger" aria-expanded="false" aria-controls="postsolution-${esc(x.id)}" onclick="togglePostsolution(this)">Pourquoi les autres propositions ne conviennent pas</button><div id="postsolution-${esc(x.id)}" class="postsolution-body" aria-hidden="true" inert><div class="postsolution-body-inner"><div class="postsolution-grid">${entries.map(([choice,note])=>`<div class="postsolution-item"><strong>Pourquoi pas ${esc(choice)} ?</strong><p>${esc(note)}</p></div>`).join('')}</div></div></div></div>`;
}
function forcingFeedback(x,p){
 const kind=x.forcingClassification==='forcing'?'forcing':'non forcing';
 const bidCorrect=biddingBidCorrect(x,p.pick);
 const reason=bidCorrect
  ?'Votre enchère est correcte, mais sa classification ne l’est pas.'
  :'La classification et l’enchère sont incorrectes. L’enchère attendue est '+x.correct+'.';
 return `<div class="feedback qcm-feedback" role="status" aria-live="polite"><h3 class="feedno">✕ Au moins une décision incorrecte.</h3><p>L’enchère du partenaire est <strong>${kind}</strong>. ${esc(reason)}</p><p>${esc(pedagogicText(x.presentation?.analysis||x.explanation||'',x))}</p></div>`;
}
function distributionFeedback(x,p){
 const types={reguliere:'régulière',unicolore:'unicolore',bicolore:'bicolore',tricolore:'tricolore'};
 const kind=types[x.distributionClassification]||x.distributionClassification;
 const bidCorrect=biddingBidCorrect(x,p.pick);
 const reason=bidCorrect?
  'Votre enchère est correcte, mais le type de distribution n’est pas le bon.' :
  'La classification et l’enchère sont incorrectes. L’ouverture attendue est '+x.correct+'.';
 return `<div class="feedback qcm-feedback" role="status" aria-live="polite"><h3 class="feedno">✕ Au moins une décision incorrecte.</h3><p>Cette main est de type <strong>${esc(kind)}</strong>. ${esc(reason)}</p><p>${esc(pedagogicText(x.presentation?.analysis||x.explanation||'',x))}</p></div>`;
}
function correctDisplay(x){const p=visibleAnswer(id);if(!p?.done)return '';if(x.forcingClassification&&p.forcingPick!==x.forcingClassification)return forcingFeedback(x,p);
  if(x.distributionClassification&&p.distributionPick!==x.distributionClassification)return distributionFeedback(x,p);
  if(!x.forcingClassification&&!x.distributionClassification&&x.presentation?.acceptedBids?.length&&p.ok!==biddingBidCorrect(x,p.pick)){
   const explanation=x.presentation?.analysis||x.explanation||'';
   return '<div class="feedback qcm-feedback" role="status" aria-live="polite"><h3 class="'+(p.ok?'feedok':'feedno')+'">'+(p.ok?'✓ Bonne réponse':'✕ Mauvaise réponse')+'</h3><p>Ce résultat a été enregistré avant la révision du corrigé et reste inchangé.</p><p><strong>Réponse attendue désormais :</strong> '+esc(x.presentation.acceptedBids.join(' / '))+'</p><div class="analysis-body">'+formatPlayAnalysis(pedagogicText(explanation,x))+'</div></div>';
  }
  if(!p.ok&&x.presentation?.acceptedBids?.length&&x.presentation?.analysis)return '<div class="feedback qcm-feedback" role="status" aria-live="polite"><h3 class="feedno">✕ Mauvaise réponse</h3><p><strong>Réponse attendue :</strong> '+esc((x.presentation.acceptedBids||[]).join(' / '))+'</p>'+formatPlayAnalysis(x.presentation.analysis)+'</div>';
  if(!p.ok){const note=safeDistractorNote(x,p.pick);return `<div class="feedback qcm-feedback" role="status" aria-live="polite"><h3 class="feedno">✕ Mauvaise réponse</h3><p>${note?esc(note):'Ce choix ne correspond pas au corrigé retenu. Essayez une autre proposition.'}</p></div>`}
  return `<div class="feedback qcm-feedback" role="status" aria-live="polite"><h3 class="feedok">✓ Bonne réponse</h3><div class="analysis-body">${formatPlayAnalysis(pedagogicText(x.presentation?.analysis||x.explanation||'Comparez votre raisonnement avec la réponse attendue.',x))}</div>${x.conventionWarning?`<p class="convention-note"><strong>Cadre conventionnel :</strong> ${esc(displayConventionWarning(x))}</p>`:''}${postSolutionAlternatives(x)}</div>`
}
function candidateHands(x){if(!x.handOptions)return '';return `<div class="compare-hands">${x.handOptions.map((h,i)=>`<div class="candidate-hand"><strong>Main ${i+1}</strong><div class="candidate-suits">${h.map((v,j)=>`<div><b class="${j===1||j===2?'red':'black'} ${j===2?'suit-diamond':j===3?'suit-club':''}">${'♠♥♦♣'[j]}</b> ${esc(displayHandRanks(v))}</div>`).join('')}</div></div>`).join('')}</div>`}

function sourceGuided(x){return x?.reviewStatus==='transcrit_source'}
function sourceExplanation(x){return pedagogicText(x.explanation||'',x)}
function chooseSource(i){
 const x=current(),a=cat==='play'?(Array.isArray(x?.choices)?x.choices:x?.options):biddingChoices(x);
 if(!(cat==='play'?sourceGuided(x):biddingSourceMode(x))||!a||!Number.isInteger(i)||i<0||i>=a.length)return;
 const pick=Array.isArray(x.choices)?a[i]:i;
 if(playSeen&&chosen===pick){if(cat==='play'&&x.exerciseFormat==='carte_qcm'){uncheckCardAnswer(x,true);return}if(cat!=='play'){uncheckBiddingAnswer(x,true);return}}
 chosen=pick;playSeen=true;
 if(cat==='play'){if(!updateCardAnswer(x,true))render();scheduleCardScroll();}
  else if(!updateBiddingAnswer(x,true))render();
 const elem=document.querySelector(`[data-answer-index="${i}"]`);
 if(elem)elem.focus({preventScroll:true});
 const msg=document.getElementById('source-answer-status');
 if(msg)msg.textContent=x.pedagogicalArbitration?'Explication pédagogique affichée ci-dessous.':'Explication affichée ci-dessous.';
}
function sourceCorrection(x){const p=visibleAnswer(id),revealed=playSeen||p?.done;if(!revealed)return '';const ans=Array.isArray(x.choices)?x.correct:x.options[x.answerIndex];const explanation=sourceExplanation(x);return `<section class="feedback source-correction"><h3>Réponse attendue</h3><p><strong>${esc(ans)}</strong></p>${explanation?`<div class="analysis-body">${formatPlayAnalysis(explanation)}</div>`:''}${x.exerciseFormat==='carte_qcm'?postPlayAlternatives(x):((x.pretryHints && Object.keys(x.pretryHints).length)?postSolutionAlternatives(x):'')}${p?.done?`<p class="completion-notice">${p.ok?'✓ Exercice terminé — conforme à mon raisonnement':'✓ Exercice terminé — à revoir'}</p>`:`<div class="gamecheck"><button class="btn" onclick="assess(true)">✓ Mon raisonnement correspond</button><button class="btn" onclick="assess(false)">↻ À revoir</button></div>`}</section>`}
// Vue uniquement : conserver l'ordre source et les indices originaux pour les corrigés.
function biddingChoiceEntries(choices){
 const entries=(choices||[]).map((value,index)=>({value,index}));
 const extra={PASSE:0,PASS:0,CONTRE:1,X:1,SURCONTRE:2,XX:2};
 const denom={ '♣':0,'T':0,'♦':1,'K':1,'♥':2,'C':2,'♠':3,'P':3,'SA':4,'NT':4 };
 const score=value=>{
  const text=String(value).trim().replace(/[\uFE0E\uFE0F\s]/g,'').toUpperCase();
  if(Object.prototype.hasOwnProperty.call(extra,text))return extra[text];
  const m=text.match(/^([1-7])(♣|♦|♥|♠|SA|NT|T|K|C|P)$/);
  return m?10+(Number(m[1])-1)*5+denom[m[2]]:null;
 };
 // Les questions « Oui/Non » et « Main 1…4 » ne sont pas des enchères.
 if(entries.some(entry=>score(entry.value)===null))return entries;
 return entries.sort((a,b)=>score(a.value)-score(b.value)||a.index-b.index);
}
// Le rendu initial et les clics partagent le même emplacement de corrigé.
function biddingAnswerArea(x,guided=false){
 const p=visibleAnswer(id),show=guided?(playSeen||!!p?.done):!!p?.done;
 return `<div class="qpjb-answer-area qpjb-bidding-answer-area${show?' is-open':''}"${show?'':' aria-hidden="true" inert'}><div class="qpjb-answer-content">${show?(guided?biddingSourceCorrection(x):correctDisplay(x)):''}</div></div>`;
}
function quizBSource(x){
 const sel=chosen;
 const choices=biddingChoiceEntries(biddingChoices(x)).map(({value:b,index:i})=>'<button data-answer-index="'+i+'" class="choice '+(sel===b?'selected '+(biddingBidCorrect(x,b)?'correct':'wrong'):'')+'" onclick="chooseSource('+i+')" aria-pressed="'+(sel===b)+'">'+esc(b)+'</button>').join('');
 return biddingLayout(x,'<div class="choices" role="group" aria-label="Propositions">'+choices+'</div><div id="source-answer-status" role="status" class="sr-only"></div>'+biddingAnswerArea(x,true));
}
function cardLeadContext(x){const value=String(x.lead||'').trim();return value&&value!=='À vous de choisir'&&value!=='—'&&!/^(?:[ARDV2-9]|10)\s*[♠♥♦♣]$|^[♠♥♦♣]\s*(?:[ARDV2-9]|10)$/i.test(value)?'<div class="cq-head"><span class="pill">Entame : '+esc(value)+'</span></div>':''}
function quizCardSource(x){const p=visibleAnswer(id),sel=p?.done&&p.pick!==undefined?p.pick:chosen;return `<div class="qpjb-quiz-nav"><button class="back" onclick="go('${playBackTarget()}')">← ${guidedCardReturn?'Parcours guidé':randomMode?'Thèmes de carte':'Jeu de la carte'}</button><span class="badge">Exercice ${seqNum(x)}</span></div><div class="panel cq-stage"><h2>${x.type==='defense'?'À vous de défendre':'À vous de jouer'}</h2>${cardLeadContext(x)}<p class="q">${esc(x.prompt)}</p><div class="card-task-columns">${renderCardDiagram(x,cardAuction(x))}<div class="card-task-options"><div class="cq-options">${x.options.map((o,i)=>`<button data-answer-index="${i}" class="cq-option ${sel===i?'selected':''}" onclick="chooseSource(${i})" aria-pressed="${sel===i}">${esc(o)}</button>`).join('')}</div></div></div><div id="source-answer-status" role="status" class="sr-only"></div>${cardAnswerArea(x,true)}</div>${nav()}`}

function biddingPlayerHeading(x){
 const seats=['Sud','Ouest','Nord','Est'];
 if(seats.includes(x.playerSeat))return 'Vous êtes en '+x.playerSeat;
 const questions=(x.auction||[]).flatMap(row=>Array.isArray(row)?row.map((v,i)=>v==='?'?seats[i]:null).filter(Boolean):[]);
 if(questions.length===1)return 'Vous êtes en '+questions[0];
 return questions.length?'Analyser la séquence':'Vous êtes en Sud';
}
function biddingAnswerPanel(x,p,selected){
 const dual=!!(x.forcingClassification||x.distributionClassification);
 const forcing=!!x.forcingClassification;
 const nature=forcing?`<h2>1. L’enchère de votre partenaire est-elle forcing ?</h2><p class="muted">Répondez à cette question avant de choisir votre enchère.</p><div class="forcing-options" role="group" aria-label="L’enchère du partenaire est-elle forcing ?">${[['forcing','Forcing'],['non_forcing','Non forcing']].map(([v,label])=>`<button type="button" class="choice forcing-option ${forcingChoice===v?'selected':''} ${p?.done&&forcingChoice===v?(v===x.forcingClassification?'correct':'wrong'):''}" data-forcing-value="${v}" aria-pressed="${forcingChoice===v}" onclick="chooseForcing('${v}')">${label}</button>`).join('')}</div>`:
 x.distributionClassification?`<h2>1. Quel est le type de cette main ?</h2><p class="muted">Classez la distribution avant de choisir l’ouverture.</p><div class="distribution-options" role="group" aria-label="Type de distribution">${[['reguliere','Régulière'],['unicolore','Unicolore'],['bicolore','Bicolore'],['tricolore','Tricolore']].map(([v,label])=>`<button type="button" class="choice distribution-option ${distributionChoice===v?'selected':''} ${p?.done&&distributionChoice===v?(v===x.distributionClassification?'correct':'wrong'):''}" data-distribution-value="${v}" aria-pressed="${distributionChoice===v}" onclick="chooseDistribution('${v}')">${label}</button>`).join('')}</div>`:'';
 const firstAnswered=!dual||(forcing?!!forcingChoice:!!distributionChoice);
 const bids=firstAnswered?`${dual?'<h2>2. Choisissez votre enchère.</h2>':''}<div class="choices">${biddingChoiceEntries(biddingChoices(x)).map(({value:b,index:ix})=>`<button data-answer-index="${ix}" class="choice ${selected===b?'selected':''} ${p?.done&&b===p.pick?((dual?biddingBidCorrect(x,b):!!p.ok)?'correct':'wrong'):''}" onclick="respond('${b}')" aria-pressed="${selected===b}">${esc(b)}</button>`).join('')}</div>`:
  '<p class="muted" role="status">Choisissez d’abord une classification pour afficher les enchères possibles.</p>';
 return nature+bids+biddingAnswerArea(x);
}
function quizB(x){
 if(x.exerciseFormat==='original_free')return quizBFree(x);
 if(biddingSourceMode(x))return quizBSource(x);
 const p=visibleAnswer(id),selected=p?.done?p.pick:chosen;
 return biddingLayout(x,biddingAnswerPanel(x,p,selected));
}
function revealPlay(){
 playSeen=true;render();
 // Le bouton disparaît après révélation : déplacer le focus vers l'analyse
 // nouvellement affichée, sans sauter la page ni imposer un arrêt Tab.
 const target=document.querySelector('button[onclick="revealPlay()"]')||document.querySelector('#original-analysis,.feedback');
 if(target){if(target.tagName!=='BUTTON')target.setAttribute('tabindex','-1');target.focus({preventScroll:true});}
 scheduleCardScroll();
}
function assess(ok){
 cancelCardScroll();
 if(!current()||redoAttempt?.done)return;
 redoAttempt={done:true,ok,pick:chosen};redoAnswered=true;
 persistResult(id,current().exerciseFormat==='original_free'?'auto-évaluation source':chosen,ok,true);
 if(current()?.exerciseFormat==='original_free'){render();return;}
 if(cat==='play'){if(current()?.exerciseFormat!=='carte_qcm'||!updateCardAnswer(current(),true))render();}
  else if(!updateBiddingAnswer(current(),true))render();
}
function originalStructuredHand(value){
 const raw=String(value||'');
 const rank='(?:10|[ARDV2-9])';
 const suitRanks='((?:'+rank+'\\s*)+|chicane|[-—])';
 const re=new RegExp('♠\\s*'+suitRanks+'\\s*\\|?\\s*♥\\s*'+suitRanks+'\\s*\\|?\\s*♦\\s*'+suitRanks+'\\s*\\|?\\s*♣\\s*'+suitRanks,'g');
 return renderOriginalHands(raw,re);
}
function renderOriginalHands(raw,re){
 let out='',last=0;
 for(const m of raw.matchAll(re)){
 const ranks=m.slice(1,5).map(s=>s.match(/10|[ARDV2-9]/g)||[]);
 if(ranks.flat().length!==13||ranks.some(s=>new Set(s).size!==s.length))continue;
 out+=esc(raw.slice(last,m.index))+'<div class="original-hand" style="display:grid;gap:4px;margin:12px 0;padding:12px;border:1px solid currentColor;border-radius:8px;white-space:normal">'+ranks.map((cards,j)=>'<div><span class="'+suitClass('♠♥♦♣'[j])+'" style="display:inline-block;width:1.6em;font-weight:700">'+'♠♥♦♣'[j]+'</span><strong>'+esc(cards.join(' ')||'—')+'</strong></div>').join('')+'</div>';
 last=m.index+m[0].length;
 }
 return out+esc(raw.slice(last));
}
function originalContext(value){
 const raw=String(value||'');
 const m=raw.match(/(?:Enchères|Séquence reconstituée(?: à partir du corrigé)?)\s*:\s*([^\n]+)$/i);
 if(!m)return originalStructuredHand(raw);
 const tokens=m[1].split(/\s*[|–]\s*/);
 const parsed=tokens.map(t=>t.trim().match(/^([SONE])\s+([1-7](?:SA|[♠♥♦♣])|passe|contre|surcontre|X|XX|\?|—)$/i));
 if(!parsed.length||parsed.some(t=>!t))return originalStructuredHand(raw);
 const seats='SONE',rows=[];let row=['','','',''],prev=-1;
 for(const t of parsed){const pos=seats.indexOf(t[1].toUpperCase());if(prev>=0&&pos!==(prev+1)%4)return originalStructuredHand(raw);if(pos<=prev){rows.push(row);row=['','','',''];}row[pos]=t[2];prev=pos;}
 rows.push(row);
 return originalStructuredHand(raw.slice(0,m.index))+ '<p class="muted">'+esc(m[0].slice(0,m[0].indexOf(':')))+ '</p>'+auction({auction:rows});
}
const ORIGINAL_REVIEWED_HANDS = {
  "SRC-BH-082-S01-01": "♠ R 8 2 | ♥ V 2 | ♦ A 6 3 2 | ♣ A R D V",
  "SRC-BH-082-S01-02": "♠ 6 3 2 | ♥ 7 5 | ♦ A D 4 | ♣ A D 10 9 3",
  "SRC-BH-082-S01-03": "♠ A R D 10 5 | ♥ 8 7 4 2 | ♦ A 2 | ♣ 7 5",
  "SRC-BH-089-S01-01": "♠ D 10 8 6 | ♥ 7 | ♦ A D 5 | ♣ A D 8 5 3",
  "SRC-BH-089-S01-05": "♠ R 5 | ♥ A 8 6 3 | ♦ V 8 6 4 | ♣ R 10 3",
  "SRC-BH-089-S01-06": "♠ 7 3 | ♥ A 5 4 | ♦ A V 6 2 | ♣ R D 8 6"
};
const ORIGINAL_ADDITIONAL_HANDS = {
  "SRC-BH-047-S01-01": "♠ D 8 4 2 | ♥ A D 6 3 | ♦ 5 | ♣ A 9 4 2",
  "SRC-BH-049-S01-01": "♠ 6 | ♥ R 5 | ♦ D 4 2 | ♣ D V 9 8 6 4 2",
  "SRC-BH-050-S01-03": "♠ 9 | ♥ A D 6 4 | ♦ A D V 10 8 | ♣ R D 5",
  "SRC-BH-052-S01-02": "♠ V 7 5 3 | ♥ R D 8 | ♦ D 7 5 | ♣ A 8 3",
  "SRC-BH-052-S01-03": "♠ 8 2 | ♥ R V 10 | ♦ R D 8 5 2 | ♣ D 6 3",
  "SRC-BH-053-S01-06": "♠ R V 10 4 | ♥ 9 3 | ♦ 8 7 2 | ♣ A D 5 2",
  "SRC-BH-107-S01-03": "♠ A V 8 2 | ♥ R V 5 | ♦ A 9 2 | ♣ A D 9",
  "SRC-BH-107-S01-06": "♠ 6 | ♥ R V 9 | ♦ D V 8 6 5 2 | ♣ D 9 2",
  "SRC-BH-111-S01-01": "♠ D 8 6 5 | ♥ 6 4 | ♦ D 8 3 2 | ♣ D 6 3",
  "SRC-BH-111-S01-06": "♠ D 8 3 | ♥ D 6 5 | ♦ A D V 9 8 2 | ♣ 6",
  "SRC-BH-016-S01-03": "♠ A 4 | ♥ V 10 9 8 7 2 | ♦ D 7 3 2 | ♣ 5",
  "SRC-BH-019-S01-02": "♠ D 10 9 6 5 | ♥ 8 6 4 | ♦ 9 7 5 3 | ♣ 2",
  "SRC-BH-025-S01-04": "♠ A 2 | ♥ R 8 6 | ♦ A V 10 7 5 | ♣ V 4 3",
  "SRC-BH-025-S01-06": "♠ D 7 5 | ♥ A D | ♦ R V 4 3 2 | ♣ R 10 9",
  "SRC-BH-029-S01-04": "♠ A 8 6 5 2 | ♥ V 9 8 6 4 | ♦ 7 | ♣ 4 3",
  "SRC-BH-029-S01-06": "♠ D 10 7 | ♥ A V 6 5 4 | ♦ R 10 2 | ♣ V 3",
  "SRC-BH-032-S02-03": "♠ 2 | ♥ A 6 3 | ♦ R D 9 7 3 | ♣ V 7 6 5",
  "SRC-BH-032-S02-04": "♠ A 8 6 5 | ♥ A 7 3 | ♦ A 7 2 | ♣ R 4 3",
  "SRC-BH-032-S02-05": "♠ R D V 2 | ♥ V 6 4 | ♦ R D V 5 | ♣ A R",
  "SRC-BH-033-S02-01": "♠ R 9 8 | ♥ D 10 5 | ♦ 7 2 | ♣ A D 9 6 4",
  "SRC-BH-033-S02-04": "♠ R 10 2 | ♥ A 10 8 5 | ♦ D 10 8 6 | ♣ A 9",
  "SRC-BH-035-S02-01": "♠ R 9 | ♥ R 10 5 4 2 | ♦ A D | ♣ A R V 6",
  "SRC-BH-035-S02-02": "♠ A R V 10 7 6 | ♥ A D 3 | ♦ 5 | ♣ R D 5",
  "SRC-BH-035-S02-03": "♠ D 4 | ♥ A D V 10 9 2 | ♦ A R V 10 6 | ♣ —",
  "SRC-BH-035-S02-05": "♠ 9 8 6 | ♥ 4 2 | ♦ A R 10 5 | ♣ R D 7 3",
  "SRC-BH-040-S02-06": "♠ A 7 3 2 | ♥ R D 10 4 | ♦ R 6 5 | ♣ D 3",
  "SRC-BH-042-S02-03": "♠ D 2 | ♥ A D 9 6 3 | ♦ V 7 3 | ♣ 7 6 5",
  "SRC-BH-042-S02-04": "♠ A V 9 8 6 5 | ♥ 7 3 | ♦ V 7 2 | ♣ R 3",
  "SRC-BH-059-S01-03": "♠ V 8 2 | ♥ D 6 | ♦ A D 10 5 | ♣ A D 9 7",
  "SRC-BH-059-S01-04": "♠ A D | ♥ R V 10 6 | ♦ A 9 7 | ♣ R 8 3 2",
  "SRC-BH-065-S01-05": "♠ R V 10 2 | ♥ A 10 9 3 | ♦ 7 4 | ♣ 6 5 2",
  "SRC-BH-070-S01-03": "♠ 8 3 | ♥ A D 5 | ♦ R D V 5 2 | ♣ V 8 6",
  "SRC-BH-071-S01-04": "♠ D 8 4 2 | ♥ R 6 5 3 | ♦ 3 | ♣ V 7 5 2",
  "SRC-BH-078-S01-04": "♠ V 10 8 7 5 4 2 | ♥ R 10 9 | ♦ A 7 | ♣ 3",
  "SRC-BH-082-S01-05": "♠ V 8 7 5 3 | ♥ 6 | ♦ 9 7 4 2 | ♣ 8 6 3",
  "SRC-BH-082-S01-06": "♠ D 2 | ♥ R D 5 | ♦ A D 6 4 | ♣ A 9 8 3",
  "SRC-BH-083-S01-05": "♠ R 8 | ♥ A D 6 | ♦ D V 6 5 | ♣ A 10 3 2",
  "SRC-BH-087-S01-03": "♠ 9 4 2 | ♥ D 7 2 | ♦ R 5 4 3 | ♣ V 9 4",
  "SRC-BH-089-S01-02": "♠ D V 2 | ♥ R 8 4 | ♦ A 8 | ♣ V 9 7 5 2",
  "SRC-BH-098-S01-04": "♠ 7 5 2 | ♥ 6 | ♦ D 8 6 2 | ♣ A D V 8 2",
  "SRC-BH-106-S01-04": "♠ A 8 5 | ♥ 6 | ♦ V 9 4 2 | ♣ V 9 6 4 2",
  "SRC-BH-122-S01-04": "♠ R D 4 | ♥ D 9 | ♦ A V 10 3 | ♣ R V 10 2",
  "SRC-BH-035-S02-04": "♠ R 10 9 2 | ♥ 10 8 5 | ♦ 9 8 6 4 | ♣ 7 5",
  "SRC-BH-043-S02-03": "♠ R V 10 8 2 | ♥ V 6 5 | ♦ 10 3 2 | ♣ A 7",
  "SRC-BH-043-S02-04": "♠ 10 7 3 2 | ♥ A D 6 4 | ♦ R 10 5 | ♣ 9 3"
};
const ORIGINAL_PLAY_DIAGRAMS = {
  "SRC-BH-048-S02-01": {
    "north": [
      "A R V 10 6",
      "7 5 2",
      "A V 2",
      "R 5"
    ],
    "south": [
      "D 5",
      "R D V",
      "D 6 4 3",
      "A D 10 2"
    ],
    "contract": "6 Sans-Atout",
    "lead": "10 de Cœur",
    "statement": "Est s’empare de l’entame avec son As de Cœur et rejoue la couleur. Comment jouez-vous pour vous donner les meilleures chances de réaliser les douze levées demandées ?"
  },
  "SRC-BH-049-S02-01": {
    "north": [
      "A 4 3",
      "9 8 4",
      "V 10 9 6 2",
      "A 8"
    ],
    "south": [
      "9 2",
      "A R D",
      "R D 8 5 3",
      "D 7 3"
    ],
    "contract": "3 Sans-Atout",
    "lead": "5 de Pique",
    "statement": "Quel est votre plan de jeu ? Laissez-vous passer l’entame ? Si oui, combien de fois ?"
  },
  "SRC-BH-050-S02-01": {
    "north": [
      "R D 10 3",
      "D V",
      "6 3",
      "A R D V 8"
    ],
    "south": [
      "A 6 4 2",
      "7 6",
      "A 8 4",
      "7 5 3 2"
    ],
    "contract": "4 Piques",
    "lead": "As de Coeur",
    "statement": "Les adversaires encaissent deux levées de Cœur et rejouent Carreau que vous prenez de l’As. Vous allez, bien entendu, faire tomber les atouts. Quelle carte jouez-vous à la quatrième levée ? a) un petit Pique b) l’As de Pique c) ça n’a aucune importance"
  },
  "SRC-BH-051-S02-01": {
    "north": [
      "R 4 2",
      "A D 5",
      "A 9 8 4",
      "9 5 3"
    ],
    "south": [
      "A D V 10 9 6",
      "8 4",
      "6",
      "A 7 4 2"
    ],
    "contract": "4 Piques",
    "lead": "3 de Cœur",
    "statement": "Comment envisagez-vous de réaliser dix levées sur l’entame du 3 de Cœur ?"
  },
  "SRC-BH-061-S02-01": {
    "north": [
      "D 10 7 2",
      "8 6",
      "D V 7 2",
      "D V 5"
    ],
    "south": [
      "A R V 6 3",
      "9 5",
      "A 4",
      "R 10 4 3"
    ],
    "contract": "4 Piques",
    "lead": "Dame de Cœur",
    "statement": "Comment envisagez-vous de réaliser dix levées sur l’entame de la Dame de Cœur ?"
  },
  "SRC-BH-064-S02-01": {
    "north": [
      "D 10 7 2",
      "8 6",
      "D V 7 2",
      "D V 5"
    ],
    "south": [
      "A R V 6 3",
      "9 5",
      "A 4",
      "R 10 4 3"
    ],
    "contract": "4 Piques",
    "lead": "Dame de Cœur",
    "statement": "Après deux tours de Cœur, Est, en main rejoue Pique. Envisagez-vous la suite de façon sereine après cette entame de la Dame de Cœur ?"
  },
  "SRC-BH-072-S02-01": {
    "north": [
      "A R D 9 8",
      "V 5",
      "A R D",
      "R D 3"
    ],
    "south": [
      "V 10 4 3",
      "9 6 3",
      "10 4 2",
      "8 7 2"
    ],
    "contract": "4 Piques",
    "lead": "As de Cœur",
    "statement": "Ouest joue As, Roi et Dame de Cœur. À vous de prendre les choses en main…"
  },
  "SRC-BH-083-S02-01": {
    "north": [
      "A D",
      "7 5 2",
      "R D V 8 2",
      "R V 10"
    ],
    "south": [
      "7 4",
      "A D 4",
      "A 10 6 3",
      "8 7 6 3"
    ],
    "contract": "3 Sans-Atout",
    "lead": "6 de Pique",
    "declarer": "north",
    "statement": "Vous prenez le Roi de Pique de l’As et constatez que trois différentes impasses se proposent vous pour établir la neuvième levée. Laquelle choisissez-vous ?"
  },
  "SRC-BH-085-S02-01": {
    "north": [
      "A R D",
      "7 5 4 3 2",
      "A R D",
      "A 4"
    ],
    "south": [
      "V 10 4",
      "8 6",
      "V 10 8 2",
      "R V 5 2"
    ],
    "contract": "3 Sans-Atout",
    "lead": "3 de Trèfle",
    "statement": "Il semble que vous ayez vos neuf levées. Y a-t-il un problème ?"
  },
  "SRC-BH-090-S02-01": {
    "north": [
      "A R 10 9",
      "A R 5",
      "A 7 5 3 2",
      "9"
    ],
    "south": [
      "D V 3 2",
      "8 7 2",
      "4",
      "R 7 6 4 2"
    ],
    "contract": "4 Piques",
    "lead": "Dame de Cœur",
    "statement": "Mission dix levées ! À vous."
  },
  "SRC-BH-098-S02-01": {
    "north": [
      "6 4 3",
      "A D 8",
      "A D 10 4",
      "8 7 3"
    ],
    "south": [
      "A R 2",
      "R V 4",
      "V 3 2",
      "V 6 5 2"
    ],
    "contract": "3 Sans-Atout",
    "lead": "Dame de Pique",
    "statement": "Vous devez réaliser quatre levées de Carreau pour gagner ce contrat. Que faut-il espérer et comment procéder ?"
  },
  "SRC-BH-101-S02-01": {
    "north": [
      "A 8 5",
      "A 8 5",
      "A 9 6 4 2",
      "10 2"
    ],
    "south": [
      "D V 2",
      "6 4 3",
      "8 5",
      "R D V 9 8"
    ],
    "contract": "1 Sans-Atout",
    "lead": "4 de Pique",
    "statement": "L’entame Pique semble favorable ; comment jouez-vous ?"
  },
  "SRC-BH-103-S02-01": {
    "north": [
      "6 4 3",
      "A 9 5 4",
      "10 8",
      "A 8 6 3"
    ],
    "south": [
      "A R 9 8 2",
      "R 3 2",
      "7 5 4",
      "5 2"
    ],
    "contract": "2 Piques",
    "lead": "Valet de Trèfle",
    "statement": "Vous prenez l’entame Trèfle de l’As. Quelle carte jouez-vous à la deuxième levée ?"
  },
  "SRC-BH-105-S02-01": {
    "north": [
      "A 7 5 2",
      "A V 10 9",
      "A D 6",
      "9 2"
    ],
    "south": [
      "R V 3",
      "R D 8 4 2",
      "7 5",
      "V 8 3"
    ],
    "contract": "4 Coeurs",
    "lead": "petit atout",
    "statement": "Vous êtes à la tête de huit levées et il sera toujours de possible de couper un Trèfle au mort pour la neuvième. La dixième levée peut provenir des impasses à la Dame de Pique ou au Roi de Carreau. Laquelle faut-il choisir ? Nous vous donnons quand même un indice : Ouest n’a pas entamé Trèfle."
  },
  "SRC-BH-112-S02-01": {
    "north": [
      "R D 9",
      "V 4",
      "D 8 7",
      "A 7 5 4 3"
    ],
    "south": [
      "A V 10 8 7 5 2",
      "A 3",
      "6 4 2",
      "D"
    ],
    "contract": "4 Piques",
    "lead": "10 de Carreau",
    "statement": "Les adversaires encaissent trois levées de Carreau et rejouent Cœur. Comment réaliser toutes les levées restantes ?"
  },
  "SRC-BH-095-S02-01": {
    "north": [
      "A 5 2",
      "9 8 4",
      "6 4 3",
      "D V 9 8"
    ],
    "south": [
      "R 6 3",
      "A 7 3 2",
      "A 9 5 2",
      "A 10"
    ],
    "contract": "1 Sans-Atout",
    "lead": "Dame de Pique",
    "statement": "Il vous manque deux levées, comment les trouver ?"
  },
  "SRC-BH-096-S02-01": {
    "north": [
      "A D 7",
      "8 6 3",
      "R 5 2",
      "8 6 5 4"
    ],
    "south": [
      "R 9 8 6 3",
      "A 5 2",
      "A 10",
      "R D 2"
    ],
    "contract": "4 Piques",
    "lead": "Dame de Cœur",
    "statement": "Neuf levées sont visibles, comment se procurer la dixième ?"
  },
  "SRC-BH-097-S02-01": {
    "north": [
      "R D 10 8",
      "R 10 4",
      "V 4",
      "9 7 5 2"
    ],
    "south": [
      "A V 7 5 3",
      "A V 6 2",
      "A D",
      "6 4"
    ],
    "contract": "4 Piques",
    "lead": "Roi de Trèfle",
    "statement": "Après avoir coupé le troisième tour de Trèfle, pouvez-vous assurer ce contrat ?"
  },
  "SRC-BH-133-S02-01":{"north":["7 5","A R 9","A","A 9 8 7 5 3 2"],"south":["A 4 3","V 10 2","R D V 10 9","V 10"],"contract":"3SA","lead":"Roi de Pique"},
  "SRC-BH-138-S02-01":{"north":["R 3","D 8 4","R D V 2","8 7 6 2"],"south":["A 6 4 2","R V 10","8 5 3","A R 4"],"contract":"3SA","lead":"7 de Cœur"},
  "SRC-BH-134-S02-01":{"north":["D V 9 3","A R","V 7 4 2","7 5 3"],"south":["10 2","6 5 2","A R D 5","A D 10 9"],"contract":"3SA","lead":"3 de Cœur"}
};
const ORIGINAL_PLAY_AUCTION_TEXT={"101":"Nord 1♦ – Sud 1SA","103":"Est 1♣ – Sud 1♠ – Nord 2♠","105":"Ouest 1♣ – Nord contre – Sud 3♥ – Nord 4♥","112":"Sud 1♠ – Nord 2♣ – Sud 2♠ – Nord 4♠","113":"Sud 1SA – Nord 3SA","121":"Sud 1♥ – Nord 2♣ – Sud 2♥ – Nord 4♥","133":"Nord 1♣ – Sud 1♦ – Ouest 1♠ – Nord 3♣ – Sud 3SA","134":"Sud 1SA – Nord 2♣ – Sud 2♦ – Nord 3SA","048":"Sud 1SA – Nord 2♥ – Sud 2♠ – Nord 4SA – Sud 6SA","049":"Sud 1SA – Nord 3SA","050":"Nord 1♣ – Sud 1♠ – Nord 4♠","051":"Nord 1♦ – Sud 1♠ – Nord 1SA – Sud 4♠","061":"Est 1♦ – Sud 1♠ – Nord 2♠ – Sud 4♠","064":"Est 1♦ – Sud 1♠ – Nord 2♠ – Sud 4♠","072":"Ouest 1♥ – Nord contre – Sud 1♠ – Nord 4♠","083":"Ouest 1♠ – Nord 1SA – Sud 3SA","085":"Nord 1♥ – Sud 1SA – Nord 3SA","090":"Nord 1♦ – Sud 1♠ – Nord 4♠","098":"Nord 1♦ – Sud 3SA","095":"Sud 1SA","096":"Sud 1♠ – Nord 2♠ – Sud 3♠ – Nord 4♠","097":"Sud 1♠ – Nord 3♠ – Sud 4♠"};
const ORIGINAL_PLAY_CONTEXT={"103":"Vous prenez l’entame de l’As de Trèfle.","112":"Les adversaires encaissent trois Carreaux et rejouent Cœur.","133":"Ouest entame du Roi dans sa couleur cinquième.","138":"Est prend l’entame Cœur de l’As puis rejoue Cœur. Vous prenez en Sud et jouez un petit Carreau vers le Roi du mort, qui remporte la levée.","048":"Est prend l’entame de l’As de Cœur et rejoue Cœur.","050":"Les adversaires encaissent deux Cœurs puis rejouent Carreau, pris de votre As.","064":"Après deux tours de Cœur, Est rejoue Pique.","072":"Ouest joue As, Roi et Dame de Cœur.","083":"Vous prenez le Roi de Pique de l’As.","097":"Vous coupez le troisième tour de Trèfle."};
function originalCardAuction(x){const text=ORIGINAL_PLAY_AUCTION_TEXT[x.id.split("-")[2]];return text?"<section class=\"auction-box\" aria-label=\"Séquence d’enchères\"><div class=\"auction-title\">Séquence d’enchères</div><div class=\"auction-flow\">"+esc(text)+"</div></section>":"";}
function originalPlayDiagram(x){const d=ORIGINAL_PLAY_DIAGRAMS[x.id];if(!d)return "";const northDecl=d.declarer==="north";return dealViewer(buildCardSeats({north:d.north,south:d.south,northLabel:northDecl?"Vous · Nord":"Mort · Nord",southLabel:northDecl?"Mort · Sud":"Sud"}),{perspective:northDecl?"north":"south",title:"Plan de jeu",contract:d.contract,lead:d.lead,auction:originalCardAuction(x),...(northDecl?{leadSeat:"east"}:{})});}
const ORIGINAL_LEAD_HANDS = {
  "SRC-BH-079-S01-04": [
    "D 10 2",
    "A 9 4",
    "8 7 5 4 2",
    "R 6"
  ],
  "SRC-BH-079-S01-06": [
    "10 9 7 5",
    "6 4 2",
    "9",
    "A R 7 5 2"
  ],
  "SRC-BH-080-S01-04": [
    "A V 8 3",
    "9 7 5 2",
    "R 9 7 2",
    "6"
  ],
  "SRC-BH-080-S01-06": [
    "A D 8 7 5",
    "6",
    "9 7 4 2",
    "V 9 7"
  ],
  "SRC-BH-091-S01-06": [
    "A V 10 3",
    "A 6 2",
    "9 4",
    "R D 9 3"
  ],
  "SRC-BH-132-S01-02": [
    "V 6",
    "R D V 3",
    "D V 10 9 2",
    "10 5"
  ],
  "SRC-BH-132-S01-03": [
    "R 2",
    "7 5 3",
    "A 8 4 2",
    "A 9 5 2"
  ],
  "SRC-BH-132-S01-04": [
    "D V 10 3",
    "10 9 4",
    "D V 9 4 2",
    "4"
  ],
  "SRC-BH-079-S01-05": [
    "V 9 7 6",
    "8 7 2",
    "4",
    "D V 10 6 2"
  ],
  "SRC-BH-080-S01-03": [
    "A V 10 9 2",
    "R 4 3",
    "6 2",
    "7 5 4"
  ],
  "SRC-BH-080-S01-05": [
    "A V 9 2",
    "9 5 4",
    "R 8 6 5",
    "A 4"
  ],
  "SRC-BH-104-S01-01": [
    "D 9 5 3 2",
    "A 6 2",
    "V 10 3 2",
    "8"
  ],
  "SRC-BH-104-S01-02": [
    "A 9 5 2",
    "D 10 8 4",
    "V 8 2",
    "6 4"
  ],
  "SRC-BH-104-S01-03": [
    "V 9 8 2",
    "A R 3",
    "7 5",
    "D 9 6 3"
  ],
  "SRC-BH-104-S01-04": [
    "D 8 2",
    "9 6 5",
    "A 6 5 2",
    "D 9 3"
  ],
  "SRC-BH-104-S01-06": [
    "A D 10 8 3",
    "V 5",
    "10 9 8 2",
    "9 3"
  ],
  "SRC-BH-079-S01-01": [
    "R D V 8",
    "7 5 2",
    "R 6 4 2",
    "D 7"
  ],
  "SRC-BH-080-S01-01": [
    "R V 6 2",
    "7",
    "D V 8 4 3",
    "9 7 5"
  ],
  "SRC-BH-080-S01-02": [
    "A 8 4 2",
    "D 10 8 2",
    "7 5",
    "V 9 6"
  ],
  "SRC-BH-091-S01-01": [
    "8 5 3",
    "R V 5 2",
    "D 9 5",
    "A 6 4"
  ],
  "SRC-BH-091-S01-02": [
    "9 6 2",
    "R V 10 7 2",
    "7",
    "D V 9 4"
  ],
  "SRC-BH-091-S01-05": [
    "7 3",
    "R V 5 2",
    "D 6 5 4 2",
    "R 7"
  ]
};
const ORIGINAL_LEAD_AUCTIONS = {"SRC-BH-091-S01-01":[["1♠","passe","2♠","fin"]],"SRC-BH-091-S01-02":[["1♠","passe","4♠","fin"]],"SRC-BH-091-S01-05":[["1♠","passe","2♣","passe"],["2♠","passe","4♠","fin"]],"SRC-BH-091-S01-06":[["1♠","passe","1SA","passe"],["2♥","passe","3♥","passe"],["4♥","fin","",""]],"SRC-BH-132-S01-02":[["","","","1♠"],["passe","2♠","fin",""]],"SRC-BH-132-S01-03":[["","","","1♥"],["passe","4♥","fin",""]],"SRC-BH-132-S01-04":[["","","","1♠"],["passe","2♠","passe","4♠"],["fin","","",""]]};
const ORIGINAL_LEAD_SEQUENCES = {
  'SRC-BH-104-S01-01':'Est 1SA – Ouest 3SA',
  'SRC-BH-104-S01-02':'Est 1SA – Ouest 3SA',
  'SRC-BH-104-S01-03':'Est 1SA – Ouest 3SA',
  'SRC-BH-104-S01-04':'Est 1SA',
  'SRC-BH-104-S01-06':'Est 1SA – Ouest 6SA',"SRC-BH-079-S01-01":"1♥ – passe – 4♥ – fin","SRC-BH-079-S01-04":"1♠ – passe – 4♠ – fin","SRC-BH-079-S01-05":"1♥ – passe – 2♥ – passe – 4♥ – fin","SRC-BH-079-S01-06":"1♥ – passe – 2♥ – passe – 4♥ – fin","SRC-BH-080-S01-01":"1SA – passe – 3SA – fin","SRC-BH-080-S01-02":"1SA – passe – 3SA – fin","SRC-BH-080-S01-03":"1SA – passe – 3SA – fin","SRC-BH-080-S01-04":"1SA – fin","SRC-BH-080-S01-05":"1SA – fin","SRC-BH-080-S01-06":"1SA – passe – 6SA – fin","SRC-BH-091-S01-01":"1♠ – passe – 2♠ – fin","SRC-BH-091-S01-02":"1♠ – passe – 4♠ – fin","SRC-BH-091-S01-05":"1♠ – passe – 2♣ – passe – 2♠ – passe – 4♠ – fin","SRC-BH-091-S01-06":"1♠ – passe – 1SA – passe – 2♥ – passe – 3♥ – passe – 4♥ – fin"};
const ORIGINAL_LEAD_WEST = new Set(['SRC-BH-091-S01-01','SRC-BH-091-S01-02','SRC-BH-091-S01-05','SRC-BH-091-S01-06']);
function originalLeadDiagram(x){const h=ORIGINAL_LEAD_HANDS[x.id];if(!h)return '';const perspective=ORIGINAL_LEAD_WEST.has(x.id)?'west':'south';const sequence=ORIGINAL_LEAD_AUCTIONS[x.id]?auction({auction:ORIGINAL_LEAD_AUCTIONS[x.id]}):ORIGINAL_LEAD_SEQUENCES[x.id]?'<div class="auction-flow">'+esc(ORIGINAL_LEAD_SEQUENCES[x.id])+'</div>':'';return dealViewer(buildCardSeats({[perspective]:h,[perspective+'Label']:prettySeat(perspective)}),{perspective,title:'Choisissez votre entame',auction:sequence?'<section class="auction-box" aria-label="Séquence d’enchères"><div class="auction-title">Séquence d’enchères</div>'+sequence+'</section>':''});}
const ORIGINAL_STRUCTURED_BIDDING = {"SRC-BH-126-S01-02":{"hand":["D 9 2","8 4 3 2","7 5","A 9 4 3"],"auction":[["","","1♠","passe"],["?","","",""]],"seat":"S"},"SRC-BH-126-S01-03":{"hand":["4","D 9 7 3","D 10 9 5 2","R 8 5"],"auction":[["","","1♥","passe"],["?","","",""]],"seat":"S"},"SRC-BH-126-S01-04":{"hand":["D V 8 6 2","7","R D 8 2","6 5 2"],"auction":[["","","1♠","passe"],["?","","",""]],"seat":"S"},"SRC-BH-126-S01-05":{"hand":["D V","R 8 5 4 2","R V 2","D 9 4"],"auction":[["1♥","passe","3♥","passe"],["?","","",""]],"seat":"S"},"SRC-BH-127-S01-01":{"hand":["9 4","V 8 5","R D V 9 2","R D 3"],"auction":[["1♦","passe","1♥","passe"],["?","","",""]],"seat":"S"},"SRC-BH-127-S01-02":{"hand":["7","R D 6 4 3","A V 6","A D V 4"],"auction":[["1♥","passe","1♠","passe"],["?","","",""]],"seat":"S"},"SRC-BH-127-S01-03":{"hand":["D 8 6 2","8","A R 5","R D 10 3 2"],"auction":[["1♣","passe","1♠","passe"],["?","","",""]],"seat":"S"},"SRC-BH-127-S01-06":{"hand":["7","A R D V 4","R 8 2","R D V 4"],"auction":[["1♥","passe","1♠","passe"],["?","","",""]],"seat":"S"},"SRC-BH-128-S01-01":{"hand":["D 8 7 2","A 8 5","D 6 5 2","9 8"],"auction":[["","","1♥","passe"],["?","","",""]],"seat":"S"},"SRC-BH-128-S01-03":{"hand":["D 9 4 2","D 7 4","R 4 3","D 8 7"],"auction":[["","","1♠","passe"],["?","","",""]],"seat":"S"},"SRC-BH-128-S01-04":{"hand":["5","R V 9 8 6","D 10 5 3 2","V 2"],"auction":[["","","1♠","passe"],["?","","",""]],"seat":"S"},"SRC-BH-128-S01-05":{"hand":["D 9 7 5 2","A D V 10 6","4","V 3"],"auction":[["","","1♦","passe"],["?","","",""]],"seat":"S"},"SRC-BH-129-S01-01":{"hand":["8","D 4 3","D V 7 5 4","D 7 5 2"],"auction":[["","1♣","1♠","passe"],["?","","",""]],"seat":"S"},"SRC-BH-129-S01-04":{"hand":["9 8","A 4 2","R V 4 3","A 8 7 5"],"auction":[["","1♣","1♥","passe"],["?","","",""]],"seat":"S"},"SRC-BH-130-S01-01":{"hand":["9 8 7 2","R 9 6 5","V 2","A 8 3"],"auction":[["1♦","passe","1♥","passe"],["1♠","passe","?",""]],"seat":"N"},"SRC-BH-130-S01-02":{"hand":["D 9 2","A V 7 5","9 3 2","D 10 8"],"auction":[["1♣","passe","1♥","passe"],["1♠","passe","?",""]],"seat":"N"},"SRC-BH-130-S01-03":{"hand":["9 8 7","R 9 6 5","R V 2","A 8 3"],"auction":[["1♣","passe","1♥","passe"],["1♠","passe","?",""]],"seat":"N"},"SRC-BH-130-S01-04":{"hand":["A 8 4 2","R 6 5 3","D 9 8 3","2"],"auction":[["1♦","passe","1♥","passe"],["1♠","passe","?",""]],"seat":"N"},"SRC-BH-130-S01-05":{"hand":["9 6 3","A R 10 8 7 2","6","D 8 5"],"auction":[["1♣","passe","1♥","—"],["1♠","passe","?",""]],"seat":"N"},"SRC-BH-131-S01-01":{"hand":["R 9 5","D 8 3","V 6 2","V 9 4 3"],"auction":[["","","1♦","1♠"],["?","","",""]],"seat":"S"},"SRC-BH-131-S01-02":{"hand":["9 2","D 4 2","9 8 6 3","A 8 4 3"],"auction":[["","","1♥","1♠"],["?","","",""]],"seat":"S"},"SRC-BH-131-S01-03":{"hand":["8 5","R 9 7 2","A 9 6 2","D 8 3"],"auction":[["","","1♦","1♠"],["?","","",""]],"seat":"S"},"SRC-BH-131-S01-04":{"hand":["V 9 6 2","R D 3","9 3","D V 6 3"],"auction":[["","","1♦","1♥"],["?","","",""]],"seat":"S"},"SRC-BH-131-S01-05":{"hand":["D 6 3","R V 5","D 10 2","R 10 5 4"],"auction":[["","","1♣","1♥"],["?","","",""]],"seat":"S"},"SRC-BH-131-S01-06":{"hand":["R D 10 8 2","4","A 8 6 2","D 7 5"],"auction":[["","","1♥","1♠"],["?","","",""]],"seat":"S"},"SRC-BH-133-S01-05":{"hand":["V 8 7 5 3","6","9 7 4 2","8 6 3"],"auction":[["","","1SA","passe"],["?","","",""]],"seat":"S"},"SRC-BH-135-S01-05":{"hand":["R 6","A V 9","R 9 8 5 3","7 5 2"],"auction":[["","","1♣","passe"],["?","","",""]],"seat":"S"},"SRC-BH-136-S01-01":{"hand":["V 8 5 2","D 8 3","9 4","R 7 4 3"],"auction":[["","","1♦","1♥"],["?","","",""]],"seat":"S"},"SRC-BH-136-S01-02":{"hand":["R 10 7 5","A 3","9 8 2","D 9 8 3"],"auction":[["","","1♦","1♠"],["?","","",""]],"seat":"S"},"SRC-BH-136-S01-04":{"hand":["5 4","R D 10 9 3","R 6 4","8 6 4"],"auction":[["","","1♣","1♠"],["?","","",""]],"seat":"S"},"SRC-BH-139-S01-01":{"hand":["7","R V 8 6 2","D 9 6","10 6 4 2"],"auction":[["","","1♦","passe"],["1♥","passe","1SA","passe"],["?","","",""]],"seat":"S"},"SRC-BH-139-S01-02":{"hand":["R D V 3","V 9 8 6","V 4 3","R 3"],"auction":[["","","1♣","passe"],["1♥","passe","1SA","passe"],["?","","",""]],"seat":"S"},"SRC-BH-139-S01-03":{"hand":["R 7 6 5 2","R V 9 8","8 3 2","10"],"auction":[["","","1♣","passe"],["1♠","passe","1SA","passe"],["?","","",""]],"seat":"S"},"SRC-BH-139-S01-04":{"hand":["8","R D V 9 7 4","A 7 2","V 6 3"],"auction":[["","","1♣","passe"],["1♥","passe","1SA","passe"],["?","","",""]],"seat":"S"},"SRC-BH-140-S01-03":{"hand":["4","8 2","A D 10 6 4 3 2","V 9 6"],"auction":[["","","","1♥"],["?","","",""]],"seat":"S"},"SRC-BH-140-S01-04":{"hand":["R D 10 9 8 6 3 2","—","D 6","7 5 2"],"auction":[["","","","1♣"],["?","","",""]],"seat":"S"}};
function originalBiddingDiagram(x){const d=ORIGINAL_STRUCTURED_BIDDING[x.id];if(!d)return '';return '<p><strong>Votre main · '+({S:'Sud',N:'Nord',O:'Ouest',E:'Est'}[d.seat])+'</strong></p>'+originalStructuredHand(d.hand.map((h,i)=>'♠♥♦♣'[i]+' '+h).join(' | '))+auction(d);}
const ORIGINAL_PAIR_HANDS = {"SRC-BH-001-S01-01":[["8 5 3","A 8 6","A 6 5 3","V 4 2"],["A 9 2","R V 7","R D 8 4","A 6 5"]],"SRC-BH-004-1-S01-01":[["A 9 4 2","A 7 2","V","A 8 7 6 3"],["D V 10 8 5 3","D 5","10 9 4","V 5"]],"SRC-BH-004-1-S01-02":[["A 9 4 2","A 7 2","V","A 8 7 6 3"],["D V 10 8 5 3","D 5","10 9 4","V 5"]],"SRC-BH-004-2-S01-01":[["A 9 2","R 9 6 5","7 5","R 9 3 2"],["R D 4 3","A 7","A 9 6","D V 10 8"]],"SRC-BH-005-S01-01":[["A 7 5 4 2","R 10","9 7 3","R 8 6"],["3","A D V 9 8 2","V 10 5","A 7 4"]],"SRC-BH-133-S02-01":[["7 5","A R 9","A","A 9 8 7 5 3 2"],["A 4 3","V 10 2","R D V 10 9","V 10"]],"SRC-BH-134-S02-01":[["D V 9 3","A R","V 7 4 2","7 5 3"],["10 2","6 5 2","A R D 5","A D 10 9"]],"SRC-BH-138-S02-01":[["R 3","D 8 4","R D V 2","8 7 6 2"],["A 6 4 2","R V 10","8 5 3","A R 4"]]};
const ORIGINAL_SOURCE_WARNINGS = [];
const ORIGINAL_PAIR_CONTEXT = {"SRC-BH-001-S01-01":"Donneur : Sud.","SRC-BH-004-1-S01-01":"Donneur : Est. Vulnérabilité : personne. Séquence : 1♥ – ? – passe – ? – passe. Trouvez la première enchère manquante.","SRC-BH-004-1-S01-02":"Donneur : Est. Vulnérabilité : personne. Séquence : 1♥ – ? – passe – ? – passe. Trouvez la seconde enchère manquante.","SRC-BH-004-2-S01-01":"Donneur : Sud.","SRC-BH-005-S01-01":"Donneur : Sud. Les adversaires passent à chaque tour.","SRC-BH-133-S02-01":"Contrat : 3SA. Ouest entame du Roi de Pique dans sa couleur cinquième. Séquence : 1♣ – passe – 1♦ – 1♠ – 3♣ – passe – 3SA – fin.","SRC-BH-134-S02-01":"Contrat : 3SA. Entame : 3 de Cœur. Séquence : 1SA – passe – 2♣ – passe – 2♦ – passe – 3SA – fin.","SRC-BH-138-S02-01":"Contrat : 3SA. Entame : 7 de Cœur. Est prend de l’As et rejoue Cœur. Vous prenez en Sud et jouez Carreau vers le mort ; le Roi réalise la levée."};
function originalPairDiagram(x){const h=ORIGINAL_PAIR_HANDS[x.id];if(!h)return '';return h.map((cards,i)=>'<p><strong>'+ (i?'Sud':'Nord')+'</strong></p>'+originalStructuredHand(cards.map((s,j)=>'♠♥♦♣'[j]+' '+s).join(' | '))).join('');}
const ORIGINAL_DEFENSE_DIAGRAMS = {"SRC-BH-113-S02-01":{"north":["9 7 4","D 9","R D V 7 4","D V 3"],"east":["V 10 3","V 10 5 2","A","10 9 6 4 2"],"contract":"3SA","lead":"As de Trèfle"},"SRC-BH-121-S02-01":{"north":["R 8 7","A D 10","10 8 3","R D 4 2"],"east":["6 4 3 2","R V 2","9 4 2","V 9 5"],"contract":"4♥","lead":"As de Carreau"},"SRC-BH-001-C02-01":{"partial":"♠ D 10","contract":"3SA par Sud","lead":"♠6 d’Ouest"},"SRC-BH-004-2-C02-01":{"partial":"♦ R V 3","contract":"3SA par Sud","lead":"♦4 d’Ouest"}};
function originalDefenseDiagram(x){const d=ORIGINAL_DEFENSE_DIAGRAMS[x.id];if(!d)return '';if(d.partial)return '<p><strong>Contrat :</strong> '+esc(d.contract)+' · <strong>Entame :</strong> '+esc(d.lead)+'</p><p><strong>Est · cartes connues</strong> : '+esc(d.partial)+'</p>';return dealViewer(buildCardSeats({north:d.north,east:d.east,northLabel:'Mort · Nord',eastLabel:'Est'}),{perspective:'east',title:'Jeu en défense',contract:d.contract,lead:d.lead,leadSeat:'west',auction:originalCardAuction(x)});}
const ORIGINAL_CLARIFIED_PROMPTS={
"SRC-BH-049-S02-01":"Quel est votre plan de jeu ? Laissez-vous passer l’entame ? Si oui, combien de fois ?",
"SRC-BH-051-S02-01":"Comment envisagez-vous de réaliser dix levées sur l’entame du 3 de Cœur ?",
"SRC-BH-061-S02-01":"Comment envisagez-vous de réaliser dix levées sur l’entame de la Dame de Cœur ?",
"SRC-BH-072-S02-01":"Ouest joue As, Roi et Dame de Cœur. À vous de prendre les choses en main…",
"SRC-BH-090-S02-01":"Mission dix levées ! À vous.",
"SRC-BH-122-S01-04":"Quelle est votre enchère ?",
"SRC-BH-095-S02-01":"Il vous manque deux levées, comment les trouver ?",
"SRC-BH-096-S02-01":"Neuf levées sont visibles, comment se procurer la dixième ?",
"SRC-BH-097-S02-01":"Après avoir coupé le troisième tour de Trèfle, pouvez-vous assurer ce contrat ?",
 "SRC-BH-121-S02-01":"Votre partenaire entame de l’As de Carreau. Quelle carte fournissez-vous ?",
 "SRC-BH-134-S02-01":"Vous possédez sept levées immédiates. Où trouver les deux qui vous manquent ? Y a-t-il un danger qui vous guette ?"
};
function originalVisibleContext(x){
 if(x.id==='SRC-BH-121-S02-01')return '<p>Choix : 2♦ ou 9♦. Justifiez votre réponse.</p>';
 return '';
}
const ORIGINAL_CLARIFIED_SOLUTIONS={
  "SRC-BH-040-S02-06": "4SA Blackwood. Le soutien à 4♥ montre ici 18–21 HLD. Avec vos 15 HLD, la recherche de chelem est justifiée ; interrogez le partenaire sur ses As selon le système convenu.",
  "SRC-BH-070-S01-03": "2♣. Vos deux petits Piques rendent le saut à 3SA inadapté. Le soutien direct à 3♦ serait non forcing et limité à 11–12 HLD. Le changement de couleur à 2♣ permet de montrer ensuite votre soutien fort à Carreau, sans annoncer une majeure que vous ne possédez pas.",
  "SRC-BH-135-S01-05": "2SA, montrant ici 11–12 HL. La réponse de 1♦ est également acceptable, mais 2SA décrit mieux la main et permet de recevoir l’entame en protégeant le Roi de Pique.",
  "SRC-BH-090-S02-01": "Vous disposez de sept levées immédiates : quatre Piques, deux Cœurs et l’As de Carreau. Pour atteindre dix levées, cherchez trois coupes de Carreau en Sud. Ne retirez pas prématurément les atouts adverses : vous avez besoin de vos atouts en Sud pour réaliser ces coupes.",
  "SRC-BH-001-S01-01": "Sud : 1SA (17 H réguliers) ; Nord : 2SA (9 H, invitation) ; Sud : 3SA.",
  "SRC-BH-001-C02-01": "Est joue la Dame de Pique en troisième position sur l'entame du 6 de Pique d'Ouest, après une petite carte du mort.",
  "SRC-BH-004-1-S01-01": "2♠ : intervention de Sud sur l’ouverture adverse de 1♥.",
  "SRC-BH-004-1-S01-02": "4♠ : soutien de Nord après l’intervention à 2♠ de Sud.",
  "SRC-BH-025-S01-04": "Votre partenaire montre 20–21 H avec 2SA. Vos 14 HL portent le total à 34–35 HL. Demandez 6SA.",
  "SRC-BH-033-S02-01": "Vos 11 H + 1 L, sans majeure quatrième, justifient une proposition de manche à 2SA sur 1♦ selon l’accord utilisé ici. L’ouvreur acceptera avec une main non minimale.",
  "SRC-BH-035-S02-04": "Après 2♣–2♦–2♥, vos trois Cœurs et le Roi de Pique constituent un fit utile en face de la main forte. Concluez à 4♥ plutôt que de vous arrêter à 2♥.",
  "SRC-BH-050-S01-03": "Sur l’ouverture de 1♦, le fit à Cœur est établi : concluez à 4♥.",
  "SRC-BH-053-S01-06": "Après 1♥–1♠–2♣, dites 3♣ : c’est un soutien différé à Trèfle.",
  "SRC-BH-071-S01-04": "Après 1♦–1♥–1♠, passez : vos 6 H et la force limitée de l’ouvreur rendent la manche peu probable. Vous avez déjà trouvé un fit Pique et pouvez jouer au palier de un.",
  "SRC-BH-072-S02-01": "Préservez les deux rentrées au 10 et au Valet de Pique en coupant haut le troisième Cœur. Vous pourrez alors jouer deux fois Trèfle vers les honneurs du mort. Ouest a ouvert.",
  "SRC-BH-078-S01-04": "Malgré sept Piques, V1087542 est une couleur trop médiocre pour un barrage constructif, et vos honneurs extérieurs apportent du potentiel défensif. Passez selon ce critère ; la décision de barrage dépend aussi de la position et de la vulnérabilité.",
  "SRC-BH-087-S01-03": "Malgré votre fit Trèfle, la main est plate et peu puissante. Ne faites pas 3♣, qui serait un soutien encourageant dans cette situation compétitive ; passez.",
  "SRC-BH-091-S01-01": "Vos couleurs latérales comportent des honneurs qu’il est risqué d’attaquer. Contre 2♠, choisissez l’entame neutre à l’atout dans 853. Le 3 est un petit atout possible.",
  "SRC-BH-091-S01-06": "L’ouvreur a cinq Piques et joue finalement à Cœur. Vous détenez AV103 à Pique : limitez les coupes adverses en entamant d’un petit atout. À la première reprise à Pique, jouez As de Cœur puis Cœur si la situation le permet.",
  "SRC-BH-098-S01-04": "Avec cinq Trèfles, 9 H et un singleton Cœur, le soutien à saut à 3♣ est ici constructif (9–11 H). La distribution est adaptée au contrat à l’atout.",
  "SRC-BH-111-S01-01": "Après la redemande à saut à 2SA (18–19 H), vos 6 H très plats offrent peu de communications vers la main faible. Le total est au mieux de 25 H : arrêtez-vous à 2SA.",
  "SRC-BH-126-S01-03": "Avec quatre Cœurs et 7 H, le Carreau cinquième, le singleton Pique et le neuvième atout valorisent la main : environ 12 HLD. Soutenez à 3♥, proposition non forcing selon l’accord utilisé ici.",
  "SRC-BH-126-S01-05": "Après 1♥–3♥, le soutien à saut est propositionnel dans cet accord (11–12 HLD). Votre ouverture est minimale, avec peu de potentiel supplémentaire : déclinez la proposition.",
  "SRC-BH-132-S01-03": "Contre 4♥, évitez d’entamer un As isolé à Carreau ou à Trèfle et sous le Roi de Pique. Choisissez l’entame neutre à l’atout du 7 de Cœur dans 753.",
  "SRC-BH-136-S01-01": "Avec 6 H et quatre Piques après 1♦–(1♥), passez si une enchère libre à 1♠ exige 7–8 H. Le partenaire pourra reparler. Avec un seuil de 6 H, 1♠ est également possible.",
  "SRC-BH-004-2-C02-01": "Est fournit le Roi de Carreau en troisième position après l'entame du 4 de Carreau d'Ouest, avec ♦RV3 en Est."
};
const ORIGINAL_PEDAGOGICAL_NOTES = {
  "SRC-BH-016-S01-03": "Un Texas Cœur suivi de 4♥ est également recevable selon les accords.",
  "SRC-BH-071-S01-04": "Le soutien à 2♠ peut se discuter avec le singleton du sujet, selon les accords de soutien faible.",
  "SRC-BH-098-S01-04": "Le soutien à saut est constructif dans cet accord ; il peut être barrage dans un autre système.",
  "SRC-BH-126-S01-05": "Le soutien à 3♥ est propositionnel dans cet accord, et non barrage.",
  "SRC-BH-136-S01-01": "Si les enchères libres sont autorisées dès 6 H, 1♠ est également défendable.",
  "SRC-BH-049-S01-01": "Les critères de barrage varient selon la position et la vulnérabilité.",
  "SRC-BH-078-S01-04": "Les critères de barrage varient selon la position et la vulnérabilité.",
  "SRC-BH-091-S01-01": "Une petite carte à Pique convient ; le rang exact n’est pas imposé.",
  "SRC-BH-091-S01-06": "Une petite carte à Cœur convient ; le rang exact n’est pas imposé.",
  "SRC-BH-032-S02-05": "Vous avez trois atouts.",
  "SRC-BH-082-S01-05": "On suppose que Nord ouvre de 1SA.",
  "SRC-BH-082-S01-06": "On suppose que Nord ouvre de 1SA.",
  "SRC-BH-087-S01-03": "La séquence et les rangs de certaines cartes ne sont pas établis avec certitude.",
  "SRC-BH-111-S01-06": "Le singleton Trèfle de Sud est supposé.",
  "SRC-BH-097-S02-01": "Si Est couvre le 10 de Cœur de la Dame, adaptez le maniement vers l’As et le Valet."
};

// Shared bidding presentation. The separately audited presentation projection
// does not modify exercise IDs, historical answers or the source catalogue.
function bidSeatName(value){
 const v=String(value||'').trim().toLowerCase();
 return {s:'Sud',sud:'Sud',o:'Ouest',w:'Ouest',ouest:'Ouest',west:'Ouest',n:'Nord',nord:'Nord',e:'Est',est:'Est',east:'Est'}[v]||'';
}
function normalizeTrainingBid(value){
 const v=String(value||'').normalize('NFD').replace(/[\u0300-\u036f\uFE0E\uFE0F]/g,'').replace(/œ/gi,'oe').toUpperCase().replace(/[\s.'’_\-]/g,'');
 if(['P','PAS','PASSE'].includes(v))return 'Passe';
 if(['X','CONTRE','CTRE'].includes(v))return 'Contre';
 if(['XX','SURCONTRE'].includes(v))return 'Surcontre';
 const m=v.match(/^([1-7])(.+)$/);if(!m)return null;
 const suit={'♣':'♣',T:'♣',TREFLE:'♣',TREFLES:'♣','♦':'♦',K:'♦',CARREAU:'♦',CARREAUX:'♦','♥':'♥',C:'♥',COEUR:'♥',COEURS:'♥','♠':'♠',P:'♠',PIQUE:'♠',PIQUES:'♠',SA:'SA',SANSATOUT:'SA',SANSATOUTS:'SA'}[m[2]];
 return suit?m[1]+suit:null;
}
function biddingMeta(x){
 const p=x.presentation||{},legacy=ORIGINAL_STRUCTURED_BIDDING[x.id]||{};
 const rows=Array.isArray(p.auction)?p.auction:Array.isArray(x.auction)?x.auction:legacy.auction||[];
 const seats=['Sud','Ouest','Nord','Est'];
 const questions=rows.flatMap(row=>Array.isArray(row)?row.map((v,i)=>String(v||'').trim()==='?'?seats[i]:null).filter(Boolean):[]);
 let cards=p.hand||x.hand||legacy.hand;
 if(!cards?.length){
  const reviewed=ORIGINAL_REVIEWED_HANDS[x.id]||ORIGINAL_ADDITIONAL_HANDS[x.id];
  if(reviewed){const parts=reviewed.split('|');if(parts.length===4)cards=parts.map(part=>part.trim().replace(/^[♠♥♦♣]\s*/,''));}
 }
 const pair=Array.isArray(p.hands)?p.hands:ORIGINAL_PAIR_HANDS[x.id]?.map((hand,i)=>({seat:i?'Sud':'Nord',hand}));
 const seat=bidSeatName(p.seat||x.playerSeat||legacy.seat)||(questions.length===1?questions[0]:'');
 return {p,rows,cards,seat,pair};
}
function biddingQuestion(x){
 const p=x.presentation||{};
 if(p.prompt)return String(p.prompt);
 if(x.exerciseFormat==='qcm_main'||x.exerciseFormat==='qcm_fit')return x.question||'Analysez la séquence.';
 if(x.exerciseFormat==='original_free'&&/quelle est votre séquence d.enchère/i.test(x.prompt||''))return 'Quelle séquence d’enchères proposez-vous ?';
 return 'Quelle est votre enchère ?';
}
function biddingContext(x,p){
 // The per-exercise source audit is authoritative, including intentionally
 // empty context. Without it retain only clear vulnerability conditions.
 if(Object.hasOwn(p,'context'))return String(p.context||'').trim();
 const text=(x.question||'')+' '+(x.contextSupplement||'');
 const candidates=[...text.matchAll(/(?:Personne n['’]est vulnérable|Tous vulnérables|Nord[– -]Sud vulnérables(?:\s*[,;]\s*Est[– -]Ouest non(?: vulnérables)?)?|Est[– -]Ouest vulnérables(?:\s*[,;]\s*Nord[– -]Sud non(?: vulnérables)?)?|Vulnérabilité\s*:\s*(?:personne|tous vulnérables|Nord[– -]Sud vulnérables|Est[– -]Ouest vulnérables)|vulnérabilité favorable)/gi)].map(m=>m[0]);
 return [...new Set(candidates)].join(' · ');
}
function biddingHandCards(cards,label){
 if(!Array.isArray(cards)||cards.length!==4)return '';
 return (label?'<p class="bidding-hand-label">'+esc(label)+'</p>':'')+hand({hand:cards.map(s=>String(s??'').trim().replace(/^(?:chicane|[-—])$/i,''))});
}
function biddingAuction(rows){
 if(!Array.isArray(rows)||!rows.length)return '';
 // Keep physical S/W/N/E columns; do not invent calls or a '?' for
 // exercises genuinely asking to interpret a completed auction.
 return '<table class="auc bidding-auction" aria-label="Séquence d’enchères"><thead><tr>'+['Sud','Ouest','Nord','Est'].map(seat=>'<th scope="col">'+seat+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+[0,1,2,3].map(i=>{const v=String(row?.[i]??'').trim();return '<td class="'+(v==='?'?'ask':'')+'">'+esc(v||'—')+'</td>'}).join('')+'</tr>').join('')+'</tbody></table>';
}
function biddingLayout(x,answer){
 const m=biddingMeta(x),context=biddingContext(x,m.p);
 let hands=x.exerciseFormat==='qcm_main'?candidateHands(x):Array.isArray(m.pair)&&m.pair.length?m.pair.map(h=>biddingHandCards(h.hand,bidSeatName(h.seat)||'Main connue')).join(''):biddingHandCards(m.cards,m.seat?'Votre main · '+m.seat:'Votre main');
 // Source transcription not yet structured: preserve the necessary statement
 // openly rather than fabricate a hand or sequence. Final release requires mapping.
 const incomplete=(!hands&&x.exerciseFormat!=='qcm_fit')||!m.rows.length;
 let missing='';
 if(incomplete&&x.exerciseFormat==='original_free'&&!Object.hasOwn(m.p,'context')){
  missing='<p class="bidding-context">'+esc(x.situation||x.prompt||'')+'</p>';
 }
 return '<div class="qpjb-quiz-nav"><button class="back" onclick="go(\''+biddingBackTarget()+'\')">← '+esc(title())+'</button><span class="badge">Exercice '+seqNum(x)+'</span></div><div class="quizgrid qpjb-bid-quiz bidding-unified"><section class="panel bidding-panel"><h2 class="bidding-prompt">'+esc(biddingQuestion(x))+'</h2>'+hands+biddingAuction(m.rows)+(context?'<p class="bidding-context source-context">'+esc(context)+'</p>':'')+missing+'<div class="bidding-response">'+answer+'</div></section></div>'+nav();
}
function biddingChoices(x){
 const original=x?.choices||[],projected=x?.presentation?.choices;
 return Array.isArray(projected)&&projected.length===original.length&&new Set(projected).size===projected.length?projected:original;
}
function biddingBidCorrect(x,choice){
 const accepted=x.presentation?.acceptedBids,normalized=normalizeTrainingBid(choice);
 if(normalized&&Array.isArray(accepted)&&accepted.length)return accepted.map(normalizeTrainingBid).includes(normalized);
 return choice===x.correct;
}
function biddingSourceMode(x){
 return sourceGuided(x)||(!x.forcingClassification&&!x.distributionClassification&&x.presentation?.ambiguous===true);
}
function biddingSourceCorrection(x){
 const p=visibleAnswer(id);if(!(playSeen||p?.done))return '';
 const alternatives=x.presentation?.acceptedBids;
 const ans=Array.isArray(alternatives)&&alternatives.length?alternatives.join(' / '):x.correct,explanation=x.presentation?.analysis||sourceExplanation(x);
 return '<section class="feedback source-correction"><h3>'+(Array.isArray(alternatives)&&alternatives.length>1?'Réponses possibles':'Réponse attendue')+'</h3><p><strong>'+esc(ans)+'</strong></p>'+(explanation?'<div class="analysis-body">'+formatPlayAnalysis(explanation)+'</div>':'')+'<p class="muted">'+(x.presentation?.ambiguous?'Plusieurs décisions peuvent se défendre selon les accords. Comparez avec votre raisonnement.':'Comparez avec votre raisonnement.')+'</p>'+(x.pretryHints&&Object.keys(x.pretryHints).length?postSolutionAlternatives(x):'')+(p?.done?'<p class="completion-notice">'+(p.ok?'✓ Exercice terminé — conforme à mon raisonnement':'✓ Exercice terminé — à revoir')+'</p>':'<div class="gamecheck"><button class="btn" onclick="assess(true)">✓ Mon raisonnement correspond</button><button class="btn" onclick="assess(false)">↻ À revoir</button></div>')+'</section>';
}
function biddingIsSequence(x){
 return !!x.presentation?.acceptedSequences?.length||x.presentation?.sequence===true||/quelle est votre séquence d.enchère/i.test(x.prompt||'');
}
function biddingAccepted(x){
 const p=x.presentation||{};
 const bids=Array.isArray(p.acceptedBids)?p.acceptedBids.map(normalizeTrainingBid).filter(Boolean):[];
 const sequences=Array.isArray(p.acceptedSequences)?p.acceptedSequences.map(seq=>Array.isArray(seq)?seq.map(normalizeTrainingBid):String(seq).split(/\s*[–—;|,]\s*/).map(normalizeTrainingBid)).filter(seq=>seq.length&&seq.every(Boolean)):[];
 return {bids:[...new Set(bids)],sequences,ambiguous:p.ambiguous===true||(biddingIsSequence(x)?!sequences.length:!bids.length)};
}
function biddingFreeVerdict(accepted,sequence,bid,parts){
 const ok=sequence?accepted.sequences.some(expected=>expected.length===parts.length&&expected.every((v,i)=>v===parts[i])):accepted.bids.includes(bid);
 return ok?true:accepted.ambiguous?null:false;
}
function biddingSetDraft(value){
 biddingDraft=String(value||'');
 const field=document.getElementById('bidding-free-input');if(field&&field.value!==biddingDraft)field.value=biddingDraft;
 const status=document.getElementById('bidding-free-error');if(status)status.textContent='';
}
function biddingKey(v){
 if(biddingSubmitted||visibleAnswer(id)?.done)return;
 const normalized=normalizeTrainingBid(biddingDraft);
 if(v==='⌫'){if(!biddingDraft&&biddingSequenceDraft.length){biddingSetDraft(biddingSequenceDraft.pop());biddingSequenceChips();return}biddingSetDraft(biddingDraft.replace(/(?:SA|.)$/u,''));return}
 if(/^[1-7]$/.test(v)){
  if(biddingIsSequence(current())&&normalized)biddingSequenceDraft.push(normalized);
  biddingSetDraft(v);biddingSequenceChips();return;
 }
 if(['♣','♦','♥','♠','SA'].includes(v)){const m=biddingDraft.match(/^[1-7]/);if(m)biddingSetDraft(m[0]+v);else{const error=document.getElementById('bidding-free-error');if(error)error.textContent='Choisissez d’abord un palier.'}return}
 if(biddingIsSequence(current())&&normalized)biddingSequenceDraft.push(normalized);
 biddingSetDraft(v);biddingSequenceChips();
}
function biddingSequenceChips(){
 const line=document.getElementById('bidding-sequence-chips');
 if(line){line.textContent=biddingSequenceDraft.join(' – ');colorAllSuits(line)}
}
function biddingAddSequence(){
 const bid=normalizeTrainingBid(biddingDraft);if(!bid)return;
 biddingSequenceDraft.push(bid);biddingSetDraft('');biddingSequenceChips();
 document.getElementById('bidding-free-input')?.focus({preventScroll:true});
}
function biddingSubmitFree(event){
 event?.preventDefault();
 const x=current();if(!x||x.exerciseFormat!=='original_free'||biddingSubmitted||visibleAnswer(id)?.done||!trainingProgressWriteAllowed())return;
 const accepted=biddingAccepted(x),sequence=biddingIsSequence(x),bid=normalizeTrainingBid(biddingDraft);
 const parts=sequence?[...biddingSequenceDraft,...(bid?[bid]:[])]:[];
 if((sequence&&(!parts.length||(biddingDraft.trim()&&!bid)))||(!sequence&&!bid)){const error=document.getElementById('bidding-free-error');if(error)error.textContent='Saisissez une enchère valide (par exemple 2SA, Passe ou Contre).';return}
 const pick=sequence?parts.join(' – '):bid;
 const verdict=biddingFreeVerdict(accepted,sequence,bid,parts);
 biddingSubmitted={pick,ambiguity:verdict===null};chosen=pick;
 if(verdict!==null)recordAnswer(id,pick,verdict,{answerMode:'free_bid'});
 render();document.getElementById('bidding-free-analysis')?.focus({preventScroll:true});
 scheduleBiddingScroll('answer',80);
}
function biddingAssessFree(ok){
 const x=current();if(!x||!biddingSubmitted?.ambiguity||visibleAnswer(id)?.done||!trainingProgressWriteAllowed())return;
 recordAnswer(id,biddingSubmitted.pick,!!ok,{answerMode:'free_bid_self'});
 render();document.getElementById('bidding-free-analysis')?.focus({preventScroll:true});
}
function biddingFreeAnalysis(x){
 if(!biddingSubmitted)return '';
 const accepted=biddingAccepted(x),p=visibleAnswer(id),answers=biddingIsSequence(x)?accepted.sequences.map(seq=>seq.join(' – ')):accepted.bids;
 const explanation=pedagogicText(x.presentation?.analysis||ORIGINAL_CLARIFIED_SOLUTIONS[x.id]||x.solution||'',x).replace(/\bSéquence imprimée dans le corrigé BH-[^.]+\.?/gi,'').trim();
 const explainChoice=!p?.done||!p.ok||biddingSubmitted.ambiguity;
 return '<section class="feedback" id="bidding-free-analysis" tabindex="-1" aria-live="polite"><h3 class="'+(p?.done?(p.ok?'feedok':'feedno'):'')+'">'+(p?.done?(p.ok?'✓ Bonne réponse':'✕ Mauvaise réponse'):'Réponse à comparer')+'</h3>'+(explainChoice?'<p><strong>Votre réponse :</strong> '+esc(biddingSubmitted.pick)+'</p>'+(answers.length?'<p><strong>'+(answers.length>1?'Réponses possibles':'Réponse attendue')+' :</strong> '+esc(answers.join(' / '))+'</p>':''):'')+'<div class="game-solution analysis-body">'+formatPlayAnalysis(explanation)+'</div>'+(ORIGINAL_PEDAGOGICAL_NOTES[x.id]?'<p>'+esc(ORIGINAL_PEDAGOGICAL_NOTES[x.id])+'</p>':'')+(biddingSubmitted.ambiguity&&!p?.done?'<div class="gamecheck"><button class="btn" onclick="biddingAssessFree(true)">✓ J’avais trouvé</button><button class="btn" onclick="biddingAssessFree(false)">↻ À retravailler</button></div>':'')+'</section>';
}
function biddingKeyboard(x){
 const sequence=biddingIsSequence(x);
 const row=(keys,kind)=>'<div class="bidding-key-row bidding-key-'+kind+'">'+keys.map(key=>'<button type="button" class="btn bidding-key" data-bid-key="'+esc(key)+'" aria-label="'+(key==='⌫'?'Effacer':esc(key))+'" onclick="biddingKey(\''+key+'\')">'+esc(key)+'</button>').join('')+'</div>';
 return '<form class="bidding-free-form" onsubmit="biddingSubmitFree(event)"><label for="bidding-free-input"><strong>'+(sequence?'Composez la séquence':'Votre enchère')+'</strong></label>'+(sequence?'<p id="bidding-sequence-chips" class="bidding-sequence-chips">'+esc(biddingSequenceDraft.join(' – '))+'</p>':'')+'<input class="field bidding-free-input" id="bidding-free-input" autocomplete="off" spellcheck="false" inputmode="none" value="'+esc(biddingDraft)+'" oninput="biddingSetDraft(this.value)" aria-describedby="bidding-free-error"><div class="bidding-keyboard" role="group" aria-label="Clavier de bridge">'+row(['1','2','3','4','5','6','7','⌫'],'levels')+row(['♣','♦','♥','♠','SA'],'suits')+row(['Passe','Contre','Surcontre'],'calls')+'</div>'+(sequence?'<button type="button" class="btn" onclick="biddingAddSequence()">Ajouter l’enchère</button>':'')+'<p id="bidding-free-error" role="status" class="feedno"></p><button type="submit" class="btn primary bidding-validate">Valider ma réponse</button></form>';
}
function quizBFree(x){return biddingLayout(x,biddingSubmitted?biddingFreeAnalysis(x):biddingKeyboard(x))}

function quizOriginal(x){
 const reviewedHand=ORIGINAL_REVIEWED_HANDS[x.id]||ORIGINAL_ADDITIONAL_HANDS[x.id];
 const p=visibleAnswer(id),back=cat==='play'?playBackTarget():biddingBackTarget();
 const block=(value)=>value?`<div class="game-solution" style="white-space:pre-wrap;overflow-wrap:anywhere">${esc(value)}</div>`:'';
 return `<div class="qpjb-quiz-nav"><button class="back" onclick="go('${back}')">← ${esc(title())}</button><span class="badge">Exercice ${seqNum(x)}</span></div>
 <section class="panel play-free-panel"><span class="muted">Réponse libre · Niveau ${esc(x.level)}</span><h2>À vous de jouer</h2><p class="q">${esc(ORIGINAL_LEAD_HANDS[x.id]?'Quelle est votre entame ?':x.prompt)}</p>
 ${originalDefenseDiagram(x)}${originalPlayDiagram(x)}${originalLeadDiagram(x)}${originalVisibleContext(x)}${ORIGINAL_PLAY_CONTEXT[x.id.split("-")[2]]&&ORIGINAL_PLAY_DIAGRAMS[x.id]?`<p class="game-solution">${esc(ORIGINAL_PLAY_CONTEXT[x.id.split("-")[2]])}</p>`:""}
 ${playSeen||p?.done?'':`<button class="btn primary" onclick="revealPlay()">Découvrir le corrigé →</button>`}
 ${playSeen||p?.done?`<div class="feedback" id="original-analysis"><h3>Réponse et analyse</h3><div class="game-solution analysis-body">${formatPlayAnalysis(pedagogicText(x.solution,x))}</div>${p?.done?`<p class="completion-notice" role="status">${p.ok?'✓ Exercice terminé — réussi':'✓ Exercice terminé — à revoir'}</p>`:`<p>Votre raisonnement correspondait-il à la réponse ?</p><div class="gamecheck"><button class="btn" onclick="assess(true)">✓ J’avais trouvé</button><button class="btn" onclick="assess(false)">↻ À retravailler</button></div>`}</div>`:''}

 </section>${nav()}`;
}
function quizAtelier(x){const p=visibleAnswer(id);return `<button class="back" onclick="go('list')">← Ateliers d’enchères</button><div class="quizhead"><span class="badge">Enchères · Atelier ${seqNum(x)}</span></div><section class="panel" style="margin-top:14px"><h2>${esc(x.lessonTitle)}</h2><p>Réfléchissez aux questions. Ce format est en auto-évaluation, et non en QCM.</p><div class="game-img-wrap"><img class="game-img" src="${x.image}" alt="Exercice d’enchères : ${esc(x.lessonTitle)}" /></div>${x.importMethod==='facsimile_exercice_anonyme'?`<button type="button" class="btn document-zoom-button" onclick="toggleDocumentZoom(this)">Agrandir l’énoncé</button>`:''}${playSeen||p?.done?'':`<div style="margin-top:14px"><button class="btn primary" onclick="revealPlay()">Découvrir le corrigé →</button></div>`}${playSeen||p?.done?`<div class="feedback"><h3>Explications</h3><div class="game-solution analysis-body">${formatPlayAnalysis(pedagogicText(x.answerText,x))}</div>${p?.done?`<p class="completion-notice">${p.ok?'✓ Atelier terminé — réussi':'✓ Atelier terminé — à revoir'}</p>`:`<p class="muted">Votre raisonnement allait-il dans le bon sens ?</p><div class="gamecheck"><button class="btn" onclick="assess(true)">✓ J’avais bon</button><button class="btn" onclick="assess(false)">↻ À revoir</button></div>`}</div>`:''}</section>${nav()}`}
function seatFromLabel(label,fallback='south'){const v=(label||'').toLowerCase();if(v.includes('nord'))return 'north';if(v.includes('sud'))return 'south';if(v.includes('ouest'))return 'west';if(v.includes('est'))return 'east';if(v.includes('mort'))return 'north';if(v.includes('déclarant'))return fallback;if(v.includes('votre main'))return fallback;return fallback}
function suitClass(s){return s==='♦'?'red suit-diamond':s==='♣'?'black suit-club':s==='♥'?'red':'black'}
function prettySeat(pos){return {north:'Nord',south:'Sud',east:'Est',west:'Ouest'}[pos]||''}
function cleanRanks(t){return (t||'').replace(/\s+/g,' ').trim()}
function normRows(arr){return '♠♥♦♣'.split('').map((s,i)=>({suit:s,ranks:cleanRanks((arr||[])[i]||'')})).filter(r=>r.ranks)}

function seatLabel(pos){return {north:'N',south:'S',east:'E',west:'O'}[pos]||''}
// pos = emplacement à l'écran ; physical = vraie place à la table.
function displayHandRanks(value){const s=String(value||'').trim();if(!s)return '—';if(/^(?:10|[ARDV2-9]|\s)+$/.test(s))return (s.match(/10|[ARDV2-9]/g)||[]).join(' ');return s;}
function seatBox(pos,data,physical=pos){if(!data||!data.rows||!data.rows.length)return '';return `<section class="deal-seat ${pos}" data-seat="${physical}"><div class="deal-seat-head"><span class="deal-seat-name">${esc(data.title||prettySeat(physical))}</span><span class="deal-seat-pos">${seatLabel(physical)}</span></div><ul class="deal-cards">${data.rows.map(r=>`<li><span class="deal-suit ${suitClass(r.suit)}">${esc(r.suit)}</span><span class="deal-ranks">${esc(displayHandRanks(cleanRanks(r.ranks)))}</span></li>`).join('')}</ul></section>`}
function parsePlayedCard(value){const raw=cleanRanks(value);if(!raw||raw==='—'||/à vous de choisir/i.test(raw)||/(?:,|;|\bpuis\b)/i.test(raw))return null;const suitmap={pique:'♠',piques:'♠',coeur:'♥',coeurs:'♥',cœur:'♥',cœurs:'♥',carreau:'♦',carreaux:'♦',trèfle:'♣',trèfles:'♣'};let m=raw.match(/(10|[ARDV23456789])\s*([♠♥♦♣])/i);if(m)return {rank:m[1].toUpperCase(),suit:m[2]};m=raw.match(/([♠♥♦♣])\s*(10|[ARDV23456789])/i);if(m)return {rank:m[2].toUpperCase(),suit:m[1]};m=raw.toLowerCase().match(/\b(as|roi|dame|valet|dix|10|[23456789])\s+(?:de\s+|d[’']\s*)?(pique?s?|c[œo]urs?|carreaux?|tr[eè]fles?)\b/i);if(!m)return null;const ranks={as:'A',roi:'R',dame:'D',valet:'V',dix:'10'},rank=ranks[m[1]]||m[1];let suit=(m[2].toLowerCase().replace(/œ/g,'oe').replace(/è/g,'e'));suit=suit.startsWith('piqu')?'♠':suit.startsWith('coeur')?'♥':suit.startsWith('carreau')?'♦':suit.startsWith('trefle')?'♣':null;return suit?{rank,suit}:null}
function resolveLeadSeat(x,context=''){const t=((x?.prompt||'')+' '+(x?.questionText||'')).toLowerCase();if(/\best\s+entame\b|\bentame\s+d[’']?est\b/.test(t))return 'east';if(/\bouest\s+entame\b|\bentame\s+d[’']?ouest\b/.test(t))return 'west';// In these lessons the declarer is South, so the opening leader is West.
if(x?.type==='declarant')return 'west';// The defender in East sees partner's opening lead from West.
if(/vous\s*[·-]\s*est/i.test(x?.southLabel||'')||/\bvous êtes en est\b/i.test(t))return 'west';if(/vous\s*[·-]\s*ouest/i.test(x?.southLabel||''))return 'west';return 'west'}
function playedCard(card,position,caption='Entame',physical=position){const name=prettySeat(physical);return `<div class="deal-played ${position}" data-seat="${physical}" role="img" aria-label="Entame jouée par ${name} : ${esc(card.rank)} de ${esc({'♠':'Pique','♥':'Cœur','♦':'Carreau','♣':'Trèfle'}[card.suit])}"><div class="deal-played-label">${esc(caption)} · ${name}</div><div class="deal-playing-card ${suitClass(card.suit)}"><span class="deal-card-corner">${esc(card.rank)}<small>${esc(card.suit)}</small></span><span class="deal-card-big">${esc(card.suit)}</span><span class="deal-card-corner bottom">${esc(card.rank)}<small>${esc(card.suit)}</small></span></div></div>`}
// Orientation de la table depuis la place du joueur : la main du joueur est
// toujours en bas, ses adversaires et partenaire tournent dans le même repère.
// Sur l'écran : haut, droite, bas, gauche = ordre horaire.
const TABLE_ORDER=['north','east','south','west'];
function screenSeat(physical,perspective='south'){
 const from=TABLE_ORDER.indexOf(physical),at=TABLE_ORDER.indexOf(perspective);
 if(from<0||at<0)return physical;
 return TABLE_ORDER[(from-at+2+4)%4];
}
function playerSeatFromExercise(x,seats={}){
 // Ne déduire le joueur que d'une indication explicite ou d'une main nommée.
 for(const [pos,hand] of Object.entries(seats)){
   if(/^\s*(?:vous|votre main)\s*[·–—-]\s*(?:nord|sud|est|ouest)\b/i.test(hand?.title||''))return pos;
 }
 const label=String(x?.southLabel||'');
 if(/^\s*(?:vous|votre main)\s*[·–—-]\s*(?:nord|sud|est|ouest)\b/i.test(label))
   return seatFromLabel(label,'south');
 const words=String(x?.prompt||'');
 const explicit=words.match(/\bvous\s+[êe]tes\s+en\s+(nord|sud|est|ouest)\b/i)
   ||(x?.type==='defense'?words.match(/^\s*(nord|sud|est|ouest)\s*[:,]/i):null);
 if(explicit)return {nord:'north',sud:'south',est:'east',ouest:'west'}[explicit[1].toLowerCase()];
 return 'south';
}
function seatMarker(pos,physical,data){
 if(data?.rows?.length)return seatBox(pos,data,physical);
 return `<div class="deal-marker ${pos}" data-seat="${physical}" aria-label="${prettySeat(physical)}"><span>${seatLabel(physical)}</span></div>`;
}
function dealHeading(meta){return meta.contract?`<div class="deal-heading"><span class="deal-contract">Contrat : ${esc(meta.contract)}</span></div>`:""}
function dealCenter(content=""){return `<div class="deal-center${content?" has-auction":""}"${content?"":' aria-hidden="true"'}>${content}</div>`}
function dealViewer(seats,meta={}){
 const perspective=TABLE_ORDER.includes(meta.perspective)?meta.perspective:'south';
 const rotated=perspective!=='south';
 const projected={};
 for(const physical of TABLE_ORDER)projected[screenSeat(physical,perspective)]={physical,data:seats[physical]};
 const visible=TABLE_ORDER.filter(pos=>projected[pos]?.data?.rows?.length);
 const onlyNS=visible.length>0&&visible.every(pos=>pos==='north'||pos==='south');
 // L'ancienne disposition « défense adjacente » est conservée pour les
 // tables sans rotation. Une table orientée doit avoir le joueur en bas.
 const defenseSide=!rotated&&meta.defense===true&&visible.length===2&&visible.includes('north')
   ?(['west','east'].find(pos=>visible.includes(pos))||null):null;
 const longSide=rotated||defenseSide?null:['west','east'].find(pos=>projected[pos]?.data?.rows?.reduce(
   (n,row)=>n+cleanRanks(row.ranks).replace(/10/g,'T').replace(/[^ARDVT98765432]/gi,'').length,0)>=10);
 const orientedSide=rotated&&visible.includes('south')&&visible.length===2
   ?(['west','east'].find(pos=>visible.includes(pos))||null):null;
 const leadCard=meta.lead?parsePlayedCard(meta.lead):null;
 const partial=visible.length>0&&visible.every(pos=>projected[pos].data.rows.length<4);
 const sideHands=visible.includes('west')||visible.includes('east');
 const centerAuction=sideHands?'':meta.auction||'';
 const outsideAuction=sideHands?meta.auction||'':'';
 const cls=['deal-viewer',visible.length<=1?'single':'',onlyNS?'compact':'',
   partial?'partial-deal':'',centerAuction?'deal-center-auction':'',sideHands?'deal-side-hands':'',
   defenseSide?'defense-adjacent defense-'+defenseSide:'',
   rotated?'player-oriented':'',
   orientedSide?'player-side-'+orientedSide:'',
   leadCard?'has-lead':'',
   longSide?'has-lateral-hand':''].filter(Boolean).join(' ');
 const actualLead=TABLE_ORDER.includes(meta.leadSeat)?meta.leadSeat:'west';
 const leadPosition=screenSeat(actualLead,perspective);
 const shown=leadCard?playedCard(leadCard,leadPosition,meta.cardCaption||'Entame',actualLead):'';
 // Une carte jouée depuis la position haute reste sous la pastille du joueur qui entame.
 const leadAtTop=!!shown&&rotated&&leadPosition==='north'&&!projected.north.data?.rows?.length;
 const slot=pos=>seatMarker(pos,projected[pos].physical,
   longSide===pos?null:projected[pos].data);
 const top=leadAtTop?`<div class="deal-leader-group">${slot('north')}${shown}</div>`:slot('north');
 // Keep the actual leader with its seat when that hand is not displayed.
 const sideLead=!!shown&&['west','east'].includes(leadPosition)&&!projected[leadPosition].data?.rows?.length;
 const side=pos=>sideLead&&leadPosition===pos?`<div class="deal-side-leader ${pos}">${slot(pos)}${shown}</div>`:slot(pos);
 return `<div class="deal-viewer-wrap"><div class="deal-viewer-shell">${dealHeading(meta)}${outsideAuction?`<div class="deal-side-context">${outsideAuction}</div>`:''}<div class="${cls}${leadAtTop?' lead-at-top':''}${sideLead?' lead-at-side':''}" data-perspective="${perspective}">${top}${side('west')}${dealCenter(centerAuction)}${side('east')}${rotated&&projected.south.data?.rows?.length?`<div class="deal-player-group">${seatMarker('south',projected.south.physical,null)}${slot('south')}</div>`:slot('south')}${leadAtTop||sideLead?'':shown}${longSide?`<div class="deal-lateral-hand">${seatBox(longSide,projected[longSide].data,projected[longSide].physical)}</div>`:''}</div></div></div>`;
}
function buildCardSeats(x){const seats={};if(x.holdings){x.holdings.forEach((h,i)=>{const pos=seatFromLabel(h.label,i===0?'north':'south');seats[pos]={title:h.label,rows:(h.rows||[]).map(r=>({suit:r.suit,ranks:cleanRanks(r.ranks||'')})).filter(r=>r.ranks)}})}else{if(x.north)seats.north={title:x.northLabel||'Mort · Nord',rows:normRows(x.north)};if(x.east)seats.east={title:x.eastLabel||'Est',rows:normRows(x.east)};if(x.west)seats.west={title:x.westLabel||'Ouest',rows:normRows(x.west)};if(x.south){const prompt=(x.prompt||'').toLowerCase();const playerPos=/vous êtes en est/.test(prompt)?'east':/vous êtes en ouest/.test(prompt)?'west':/vous êtes en nord/.test(prompt)?'north':'south';const pos=seatFromLabel(x.southLabel,playerPos);seats[pos]={title:x.southLabel==='Votre main'?`Votre main · ${prettySeat(pos)}`:(x.southLabel||'Votre main'),rows:normRows(x.south)}}}return seats}
// Synchroniser seulement la carte jouée, sans réinitialiser le tableau ni le défilement.
function syncCardLead(x){
 if(x?.topic!=='Entame')return;
 const viewer=document.querySelector('.cq-stage .deal-viewer');
 if(!viewer)return;
 const old=viewer.querySelector('.deal-played');
 const answer=visibleAnswer(x.id);
 const card=answer?.done&&answer.ok?parsePlayedCard(x.options?.[x.answerIndex]):null;
 if(!card){old?.remove();viewer.classList.remove('has-lead');return;}
 const physical=playerSeatFromExercise(x,buildCardSeats(x));
 const perspective=viewer.dataset.perspective||'south';
 const holder=document.createElement('template');
 holder.innerHTML=playedCard(card,screenSeat(physical,perspective),'Entame attendue',physical);
 const fresh=holder.content.firstElementChild;
 if(old)old.replaceWith(fresh);else viewer.appendChild(fresh);
 viewer.classList.add('has-lead');
}
function renderCardDiagram(x,auctionMarkup=''){const choisir=x.topic==='Entame';const after=choisir&&visibleAnswer(x.id)?.done&&visibleAnswer(x.id)?.ok;const wanted=after?x.options[x.answerIndex]:(x.lead&&x.lead!=='À vous de choisir'&&x.lead!=='—'?x.lead:'');const seats=buildCardSeats(x);const seat=after?playerSeatFromExercise(x,seats):resolveLeadSeat(x);return dealViewer(seats,{perspective:playerSeatFromExercise(x,seats),defense:x.type==='defense',title:x.type==='defense'?'Situation de défense':'Situation de jeu',contract:x.contract||'',auction:auctionMarkup,lead:wanted,leadSeat:seat,cardCaption:after?'Entame attendue':'Entame'})}
function stripMeta(line,key){return (line||'').replace(new RegExp('\\s+'+key+'\\s*:\\s*.*$','i'),'').trim()}
function looksLikeHolding(txt){const t=cleanRanks(txt);if(!t)return false;if(/[♠♥♦♣]/.test(t))return false;if(/\b[NOES]\b/.test(t))return false;return /[ARDVX1098765432]/i.test(t)}
function parseLegacyDeal(x){const raw=(x.questionText||'').replace(/\r/g,'');const contract=((raw.match(/Contrat\s*:\s*([^\n]+)/i)||[])[1]||'').trim();const lead=((raw.match(/Entame\s*:\s*([^\n]+)/i)||[])[1]||'').trim();const lines=raw.split('\n');const blocks=[];for(let i=0;i<=lines.length-4;i++){const a=lines[i].match(/^\s*♠\s*(.*)$/),b=lines[i+1].match(/^\s*♥\s*(.*)$/),c=lines[i+2].match(/^\s*♦\s*(.*)$/),d=lines[i+3].match(/^\s*♣\s*(.*)$/);if(!(a&&b&&c&&d))continue;const rows=[a[1].trim(),stripMeta(b[1],'Contrat'),stripMeta(c[1],'Entame'),d[1].trim()];const score=rows.filter(looksLikeHolding).length;if(score>=2){blocks.push(rows.map((r,idx)=>({suit:'♠♥♦♣'[idx],ranks:cleanRanks(r)})))}}const unique=[];for(const rows of blocks){const sig=rows.map(r=>r.ranks).join('|');if(!unique.some(u=>u.sig===sig))unique.push({sig,rows})}const seats={};if(unique[0])seats.north={title:'Mort · Nord',rows:unique[0].rows.filter(r=>r.ranks)};if(unique.length>1)seats.south={title:'Vous · Sud',rows:unique[unique.length-1].rows.filter(r=>r.ranks)};return {seats,contract,lead}}
function decodeInlineSvg(uri){if(!/^data:image\/svg\+xml;base64,/i.test(uri||''))return'';try{const raw=atob(String(uri).split(',')[1]);const bytes=Uint8Array.from(raw,c=>c.charCodeAt(0));return new TextDecoder('utf-8').decode(bytes)}catch(e){return''}}
function parseSvgDeal(x){const svg=decodeInlineSvg(x&&x.image);if(!svg)return {seats:{},contract:'',lead:''};const texts=[];for(const m of svg.matchAll(/<text\b([^>]*)>([\s\S]*?)<\/text>/g)){const attrs=m[1]||'';const body=(m[2]||'').replace(/<[^>]+>/g,' ').replace(/&nbsp;/g,' ').replace(/&amp;/g,'&').trim();const xm=(attrs.match(/\bx="([^"]+)"/)||[])[1]||'';const ym=(attrs.match(/\by="([^"]+)"/)||[])[1]||'';texts.push({x:parseFloat(xm)||0,y:parseFloat(ym)||0,text:body})}if(!texts.length)return {seats:{},contract:'',lead:''};const header=(texts.find(t=>/entame\s*:/i.test(t.text))||{}).text||'';const hm=header.match(/^(.+?)\s*[—-]\s*Entame\s*:\s*(.+)$/i);const contract=cleanRanks(hm?hm[1]:header.split(/\s*[—-]\s*/)[0]||'');const lead=cleanRanks(hm?hm[2]:'');const seats={};for(const [label,pos,title] of [['N','north','Mort · Nord'],['S','south','Vous · Sud'],['E','east','Vous · Est'],['O','west','Vous · Ouest']]){const anchor=texts.find(t=>t.text===label);if(!anchor)continue;const after=texts.filter(t=>t.y>anchor.y+8&&t.y<anchor.y+120).sort((a,b)=>a.y-b.y||a.x-b.x);const rows=[];for(let i=0;i<after.length-1;i++){if('♠♥♦♣'.includes(after[i].text)){rows.push({suit:after[i].text,ranks:cleanRanks(after[i+1].text)})}}if(rows.length)seats[pos]={title,rows}}return {seats,contract,lead}}
function renderLegacyDiagram(x){
 // Les plans libres importés du lot 02 et du lot 03 portent deux mains
 // connues, indépendamment de la convention de nommage sourceFormat.
 // Afficher seulement les mains effectivement fournies, sans déduire Ouest/Est.
 if(Array.isArray(x?.holdings)&&x.holdings.length>=1&&x.holdings.length<=2&&
    (x.holdings.length===2||x.playEditorialStatus==='lot05_editorial_final_20261107'||
     x.sourceFormat==='une_main_connue_lot06_20261107'||
     x.sourceFormat==='entame_une_main_connue_lot07_20261107')&&
    x.holdings.every(h=>Array.isArray(h?.rows)&&h.rows.length>0)){
  const seats=buildCardSeats(x);
  // Le champ lead peut aussi raconter la suite du premier pli ; seule
  // l'entame elle-même doit être matérialisée sur le diagramme.
  const firstLead=String(x.lead||'').split(/[,;]|\bpuis\b/i)[0].trim();
  return dealViewer(seats,{perspective:playerSeatFromExercise(x,seats),
   defense:x.type==='defense',title:x.type==='defense'?'Situation de défense':'Plan de jeu',
   contract:x.contract||'',auction:cardAuction(x),lead:firstLead,leadSeat:resolveLeadSeat(x)});
 }
 let d=parseLegacyDeal(x);
 let ok=['north','south','east','west'].some(p=>d.seats[p]?.rows?.length);
 if(!ok){
   const svg=parseSvgDeal(x);
   const svgOk=['north','south','east','west'].some(p=>svg.seats[p]?.rows?.length);
   if(svgOk){d=svg;ok=true}
 }
 // Dans les anciennes captures, le texte récupère parfois le mort mais perd
 // la position d'Est/Ouest. Ne jamais présenter ces mains comme Nord/Sud :
 // conserver le dessin source fidèle plutôt que supposer une orientation.
 if(x.type==='defense'&&!['west','east'].some(p=>d.seats[p]?.rows?.length)&&x.image){
   return cardAuction(x)+`<figure class="game-img-wrap legacy-defense-source"><img class="game-img" src="${x.image}" alt="Diagramme original de défense : ${esc(x.prompt)}"></figure>`;
 }
 if(!ok)return cardAuction(x)+`<div class="game-img-wrap"><img class="game-img" src="${x.image}" alt="Diagramme de cartes : ${esc(x.prompt)}"></div>`;
 return `${dealViewer(d.seats,{perspective:playerSeatFromExercise(x,d.seats),defense:x.type==='defense',title:x.type==='defense'?'Situation de défense':'Plan de jeu',contract:d.contract||'',auction:cardAuction(x),lead:d.lead||'',leadSeat:resolveLeadSeat(x)})}`;
}
// Present the unmodified source wording in readable paragraphs.
// Only whitespace between sentences is normalized; no sentence is rephrased.
function formatPlayAnalysis(source){
  const raw=String(source||'').replace(/\s+/g,' ').trim();
  if(!raw)return '';
  // A dash or 'o' after a sentence end introduces a source sub-step.
  const blocks=raw.split(/(?<=[.!?])\s+(?=(?:-|o)\s+[A-ZÀÂÄÇÉÈÊËÎÏÔÖÙÛÜŸ«])/u);
  let pieces=[];
  for(const block of blocks){
    const ss=(typeof Intl!=='undefined'&&Intl.Segmenter)
      ?Array.from(new Intl.Segmenter('fr',{granularity:'sentence'}).segment(block),o=>o.segment.trim())
      :block.split(/(?<=[.!?])\s+(?=[A-ZÀÂÄÇÉÈÊËÎÏÔÖÙÛÜŸ«])/u);
    pieces.push(...ss.filter(Boolean));
  }
  const groups=[];let group=[],length=0;
  function flush(){if(group.length){groups.push(group.join(' '));group=[];length=0}}
  for(const piece of pieces){
    const newSubpoint=/^(?:-\s|o\s)/.test(piece);
    if(group.length && (newSubpoint || group.length>=3 || length+piece.length>320))flush();
    group.push(piece); length+=piece.length+1;
  }
  flush();
  return groups.map(t=>`<p${/^(?:-\s|o\s)/.test(t)?' class="analysis-subpoint"':''}>${esc(t)}</p>`).join(' ');
}
const DEAL_AUCTIONS={"JC-001":{"kind":"seats","rows":[["1SA","Passe","6SA","Fin"]],"note":""},"JC-002":{"kind":"seats","rows":[["1SA","Passe","3SA","Fin"]],"note":""},"JC-003":{"kind":"seats","rows":[["","","1♦","Passe"],["1♥","Passe","2♥","Passe"],["4♥","Fin","",""]],"note":""},"JC-004":{"kind":"seats","rows":[["","","1♣","Passe"],["1♠","Passe","2♠","Passe"],["4♠","Fin","",""]],"note":""},"JC-005":{"kind":"seats","rows":[["","Passe","Passe","Passe"],["4♥","Fin","",""]],"note":""},"JC-006":{"kind":"seats","rows":[["2SA","Passe","3♥","Passe"],["3♠","Passe","3SA","Fin"]],"note":""},"JC-007":{"kind":"seats","rows":[["","","1♣","Passe"],["1♥","Passe","2SA","Passe"],["6♥","Fin","",""]],"note":""},"JC-008":{"kind":"seats","rows":[["1♣","Passe","1♦","Passe"],["2SA","Passe","3SA","Fin"]],"note":""},"JC-009":{"kind":"seats","rows":[["","","","1♥"],["1SA","Passe","3SA","Fin"]],"note":""},"JC-010":{"kind":"seats","rows":[["1SA","Passe","3SA","Fin"]],"note":""},"JC-011":{"kind":"seats","rows":[["1♠","Passe","3♠","Passe"],["4SA","Passe","5♥*","Passe"],["6♠","Fin","",""]],"note":"* 2 As"},"JC-012":{"kind":"seats","rows":[["","","","1♠"],["3♦","Fin","",""]],"note":""},"JC-013":{"kind":"seats","rows":[["","","1♠","Passe"],["2♥","Passe","3♣","Passe"],["4♣","Passe","5♣","Fin"]],"note":""},"JC-014":{"kind":"seats","rows":[["1SA","Passe","3SA","Fin"]],"note":""},"JC-015":{"kind":"seats","rows":[["1♥","Passe","2♥","Passe"],["4♥","Fin","",""]],"note":""},"JC-016":{"kind":"seats","rows":[["","","1♣","Passe"],["1♥","Passe","2♥","Passe"],["4♥","Fin","",""]],"note":""},"JC-017":{"kind":"seats","rows":[["Passe","Passe","1♦","Passe"],["2♣","Passe","2♥","Passe"],["2SA","Passe","3SA","Fin"]],"note":""},"JC-019":{"kind":"seats","rows":[["1SA","Passe","Passe","Passe"]],"note":""},"JC-020":{"kind":"seats","rows":[["","","1♣","Passe"],["1♥","Passe","1SA","Passe"],["4♥","Fin","",""]],"note":""},"JC-021":{"kind":"seats","rows":[["1SA","Passe","3SA","Fin"]],"note":""},"JC-022":{"kind":"seats","rows":[["1♠","Passe","2♠","Passe"],["4♠","Fin","",""]],"note":""},"JC-023":{"kind":"seats","rows":[["1♣","Passe","1♦","Passe"],["2SA","Passe","3SA","Fin"]],"note":""},"JC-BH-020-Q01":{"kind":"inline","text":"Nord : 1SA → Sud : 3SA","context":"Sans intervention adverse"},"JC-BH-020-Q02":{"kind":"inline","text":"Nord : 1SA → Sud : 3SA","context":"Sans intervention adverse"},"JC-BH-020-Q03":{"kind":"inline","text":"Nord : 1SA → Sud : 3SA","context":"Sans intervention adverse"},"JC-BH-020-Q04":{"kind":"inline","text":"Nord : 1SA → Sud : 3SA","context":"Sans intervention adverse"},"JC-BH-020-Q05":{"kind":"inline","text":"Nord : 1SA → Sud : 3SA","context":"Sans intervention adverse"},"JC-BH-020-Q06":{"kind":"inline","text":"Nord : 1SA → Sud : 3SA","context":"Sans intervention adverse"},"JC-BH-021-Q01":{"kind":"inline","text":"1♣ – 1♥ – 2♥ – 4♥","context":"Positions non précisées dans le QCM"},"JC-BH-021-Q02":{"kind":"inline","text":"1♠ – 3♠ – 4♠","context":"Positions non précisées dans le QCM"},"JC-BH-021-Q03":{"kind":"inline","text":"1♠ – 2♠ – 4♠","context":"Positions non précisées dans le QCM"},"JC-BH-021-Q04":{"kind":"inline","text":"1♥ – 2♣ – 2♥ – 4♥","context":"Positions non précisées dans le QCM"},"JC-BH-021-Q05":{"kind":"inline","text":"1♣ – 1♦ – 1♥ – 1♠ – 2♠ – 4♠","context":"Positions non précisées dans le QCM"},"JC-BH-021-Q06":{"kind":"inline","text":"1♥ – 2♣ – 2♥ – 4♣ – 4♥ – 5♣","context":"Positions non précisées dans le QCM"},"JC-BH-023-Q01":{"kind":"inline","text":"1♣ – 1♥ – 2♥ – 4♥","context":"Positions non précisées dans le QCM"},"JC-BH-023-Q02":{"kind":"inline","text":"1♠ – 3♠ – 4♠","context":"Positions non précisées dans le QCM"},"JC-BH-023-Q03":{"kind":"inline","text":"1♠ – 2♠","context":"Positions non précisées dans le QCM"},"JC-BH-023-Q04":{"kind":"inline","text":"1♠ – 2♠ – 4♠","context":"Positions non précisées dans le QCM"},"JC-BH-023-Q05":{"kind":"inline","text":"1♥ – 2♥ – 4♥","context":"Positions non précisées dans le QCM"},"JC-BH-023-Q06":{"kind":"inline","text":"1♣ – 1♥ – 3♥ – 6♥","context":"Positions non précisées dans le QCM"},"JC-BH-034-Q01":{"kind":"inline","text":"1SA – 3SA, sans intervention adverse","context":"Sud–Nord"},"JC-BH-034-Q02":{"kind":"inline","text":"1SA – 3SA, sans intervention adverse","context":"Sud–Nord"},"JC-BH-034-Q03":{"kind":"inline","text":"1SA – 3SA, sans intervention adverse","context":"Sud–Nord"},"JC-BH-034-Q04":{"kind":"inline","text":"1SA – 3SA, sans intervention adverse","context":"Sud–Nord"},"JC-BH-034-Q05":{"kind":"inline","text":"1SA – 2♣ – 2♥ – 3SA, sans intervention adverse","context":"Sud–Nord"},"JC-BH-034-Q06":{"kind":"inline","text":"1SA – 2♥ – 2♠ – 3SA, sans intervention adverse","context":"Sud–Nord"},"JC-BH-107-P2":{"kind":"inline","text":"Sud 1SA – Nord 6SA.","context":""},"JC-BH-108-P2":{"kind":"inline","text":"Sud 1♠ – Nord 2♠ – Sud 4♠.","context":""},"JC-BH-109-P2":{"kind":"inline","text":"Sud 1SA – Nord 3SA.","context":""},"JC-BH-110-P2":{"kind":"inline","text":"Sud 1♣ – Nord 1♠ – Sud 1SA – Nord 3SA.","context":""},"JC-BH-115-P2":{"kind":"inline","text":"Sud 1SA – Nord 3SA.","context":""},"JC-BH-116-P2":{"kind":"inline","text":"Sud 1SA – Nord 2♣ – Sud 2♠ – Nord 4♠.","context":""},"JC-BH-119-P2":{"kind":"inline","text":"Sud 1♠ – Nord 2♠ – Sud 4♠.","context":""},"JC-BH-122-P2":{"kind":"inline","text":"Sud 1SA – Nord 3SA.","context":""},"JC-BH-123-P2":{"kind":"inline","text":"Sud 2♣ – Nord 2♦ – Sud 2♥ – Nord 4♥.","context":""},"JC-BH-125-P2":{"kind":"inline","text":"Ouest 1♦ – Nord contre – Est passe – Sud 4♠.","context":""},"JC-BH-135-J01":{"kind":"inline","text":"Sud 1SA — Ouest passe — Nord 3SA — fin.","context":""},"JC-BH-129-01":{"kind":"inline","text":"Ouest 1♠ — Nord passe — Est 2♠ — Sud 4♥ — fin.","context":""},"JC-BH-131-01":{"kind":"inline","text":"Nord 1♦ — Est 1♠ — Sud 1SA — Ouest passe — Nord 3SA — fin.","context":""},"JC-BH-082-P2":{"kind":"inline","text":"Sud 1SA — Ouest passe — Nord 3SA — fin.","context":""},"JC-BH-084-P2":{"kind":"inline","text":"Sud 1♠ — Ouest passe — Nord 2♠ — Est passe — Sud 4♠ — fin.","context":""},"JC-BH-089-P2-1":{"kind":"inline","text":"Sud 1♠ — Ouest passe — Nord 2♠ — Est passe — Sud 4♠ — fin.","context":""},"JC-BH-104-P2-1":{"kind":"inline","text":"Sud 2SA – Nord 6SA.","context":""}};

function cardAuction(x){
 const a=DEAL_AUCTIONS[x.id];if(!a){const raw=typeof x.auction==='string'?x.auction.trim():'';if(!raw||/^Sud joue /i.test(raw))return '';const value=raw.replace(/\s*\(séquence visible condensée\)/i,'').replace(/, autres passes non détaillées/i,'').replace(/\s*; contrat final[\s\S]*$/i,'');return '<section class="auction-box" aria-label="Séquence d’enchères"><div class="auction-title">Séquence d’enchères</div><div class="auction-flow">'+esc(value)+'</div></section>';}
 if(a.kind==='inline'){
   const parts=a.text.split(/\s*→\s*/).map(v=>v.match(/^(Nord|Sud|Est|Ouest)\s*:\s*(.+)$/));
   const flow=parts.length>1&&parts.every(Boolean)?'<div class="auction-named-calls">'+parts.map((p,i)=>(i?'<span class="auction-arrow" aria-hidden="true">→</span>':'')+'<span class="auction-named-call"><span>'+esc(p[1])+'</span><strong>'+esc(p[2])+'</strong></span>').join('')+'</div>':'<div class="auction-flow">'+esc(a.text)+'</div>';
   return `<section class="auction-box" aria-label="Séquence d’enchères"><div class="auction-title">Séquence d’enchères</div>${flow}${a.context?`<div class="auction-context">${esc(a.context)}</div>`:''}</section>`;
 }
 const heads=['Sud','Ouest','Nord','Est'];
 const table=`<table class="auction-table"><thead><tr>${heads.map((h,i)=>`<th scope="col" class="${i===0||i===2?'auction-ns':'auction-ew'}">${h}</th>`).join('')}</tr></thead><tbody>${a.rows.map(row=>`<tr>${row.map(v=>`<td class="${v==='Fin'?'auction-end':v===''?'auction-empty':''}">${v?esc(v):'·'}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
 return `<section class="auction-box" aria-label="Séquence d’enchères"><div class="auction-title">Séquence d’enchères</div>${table}${a.note?`<div class="auction-context">${esc(a.note)}</div>`:''}</section>`
}
const SOURCE_PLAY_ORIGINAL={"JC-001":{"post":["Bien que le contrat de 6 Carreaux eût été sur table en coupant un Cœur en Sud, vos chances de gagner le petit chelem à Sans-Atout sont bien réelles. Comment devez-vous manœuvrer pour vous donner les meilleures chances ?"]},"JC-002":{"post":["Il vous manque une levée, quelle couleur attaquez-vous ?"]},"JC-003":{"post":["Après avoir réalisé la première levée de l’As de Pique, comment poursuivez-vous ?"]},"JC-004":{"post":["Les adversaires encaissent trois levées de Cœur puis rejouent Trèfle.","Quelle hypothèse devez-vous formuler pour espérer gagner ce contrat ?"]},"JC-005":{"post":["Vous coupez le deuxième tour de Pique et jouez l’As de Cœur, Ouest fournissant le 10 et Est le 5. Comment essayez-vous de gagner ?"]},"JC-006":{"pre":["Vous êtes assis en Sud, en tant que déclarant. Sur l’entame du Roi de Cœur, quel est votre plan de jeu pour réaliser votre contrat ?"]},"JC-007":{"pre":["Comment envisagez-vous de gagner votre contrat ?"]},"JC-008":{"post":["Vous avez huit levées de tête et miserez probablement sur les Carreaux pour la neuvième. Demandez-vous quand même quel est le partage le plus probable du résidu de cette couleur. Ça pourrait vous aider."]},"JC-009":{"post":["Les adversaires vous laissent réaliser la première levée du Roi de Cœur. Comment envisagez-vous la suite ?"]},"JC-010":{"post":["Ouest entame de l’As de Trèfle. Quelle carte fournissez-vous et pourquoi ?","Rappel : sur l’entame de l’As, à Sans-Atout, le partenaire réagit en fonction de son intérêt pour la continuation de la couleur, une grosse carte (inutile) est donc un appel."]},"JC-011":{"post":["Est s’empare de l’entame avec son As de Carreau et rejoue Trèfle, que vous prenez. Quelle carte jouez-vous à la troisième levée ?"]},"JC-012":{"post":["Rappel : Le barrage de Sud montre sept beaux Carreaux dans une main inférieure à 10H, les limites pouvant descendre très bas non vulnérable contre vulnérable.","Vous prenez le Valet du mort de la Dame, Sud fournissant le 6. Quelle carte rejouez-vous ?"]},"JC-013":{"post":["À la suite d’une séquence d’enchères peu orthodoxe, vous avez quand même atteint le bon contrat de 5 Trèfles. Quelle carte du mort jouez-vous à la première levée ?","Indice : comptez vos levées puis essayez de dédoubler vos atouts…"]},"JC-014":{"post":["Vous jouez le contrat de 3 Sans-Atout en Sud sur l’entame de la Dame de Cœur. Quelle couleur jouez-vous à la 2e levée ?"]},"JC-015":{"post":["Vous prenez l’entame de l’As et devez maintenant tenter une impasse. Laquelle choisissez-vous ?"]},"JC-016":{"post":["Vous jouez le contrat de 4 Cœurs en Sud sur l’entame du Roi de Carreau. Quelle carte le déclarant doit-il jouer après l’As de Carreau ?"]},"JC-017":{"post":["Après une séquence d’enchères pour érudits, vous atteignez le contrat de 3 Sans-Atout. Quel est votre plan de jeu sur l’entame de la quatrième meilleure d’Ouest à Pique ?"]},"JC-018":{"post":["Ouest entame du 4 de Trèfle contre votre manche à Sans-Atout. Essayez de mettre le plus de chances de votre côté pour tenter de gagner ce contrat. Une remarque quand même : vous ne pourrez pas rendre deux fois la main à la défense sous peine de concéder au moins trois levées de Trèfle dans la foulée…"]},"JC-019":{"post":["Ouest entame de la Dame de Cœur pour le 10 d’Est et votre Roi. Quelle couleur offre les meilleures chances de procurer le pli manquant ?"]},"JC-020":{"post":["L’entame Carreau vous permet de prendre la main. Mais dès que vous la rendrez, vous serez sous la menace de concéder trois Trèfles. Alors que faire ?"]},"JC-021":{"pre":["Vous êtes assis en Sud, en tant que déclarant. Sur l’entame de la Dame de Pique, quel est votre plan de jeu pour maximiser vos chances de réussir votre contrat ?"]},"JC-022":{"post":["Quel est votre plan de jeu ?"]},"JC-023":{"post":["Quel est votre plan de jeu pour réaliser neuf levées ?"]}};
function sourcePlayParagraphs(x,pos){const p=SOURCE_PLAY_ORIGINAL[x.id];if(!p||!p[pos])return '';return `<div class="play-original-statement">${p[pos].map(t=>`<p>${esc(t)}</p>`).join('')}</div>`}
function quizP(x){const p=visibleAnswer(id);return `<div class="qpjb-quiz-nav"><button class="back" onclick="go('${playBackTarget()}')">← ${guidedCardReturn?'Parcours guidé':randomMode?'Thèmes de carte':'Jeu de la carte'}</button><span class="badge">Exercice ${seqNum(x)}</span></div><div class="panel play-free-panel"><h2>${x.type==='defense'?'À vous de défendre':'À vous de jouer'}</h2>${renderLegacyDiagram(x)}<p class="q">${esc(x.prompt)}</p>${playSeen||p?.done?'':`<div style="margin-top:14px"><button class="btn primary" onclick="revealPlay()">Découvrir l’analyse →</button></div>`}${playSeen||p?.done?`<div class="feedback"><h3>${x.type==='defense'?'Analyse de la défense':'Analyse du plan de jeu'}</h3><div class="game-solution analysis-body">${formatPlayAnalysis(pedagogicText(x.answerText,x))}</div>${x.keyPoint?`<div class="learning-point"><strong>À retenir</strong><p>${esc(x.keyPoint)}</p></div>`:``}${p?.done?`<p class="completion-notice" role="status">${p.ok?"✓ Exercice terminé — réussi":"✓ Exercice terminé — à revoir"}</p>`:`<p>Votre raisonnement allait-il dans le bon sens ?</p><div class="gamecheck"><button class="btn" onclick="assess(true)">✓ J’avais bon</button><button class="btn" onclick="assess(false)">↻ À revoir</button></div>`}</div>`:''}</div>${nav()}`}
function cardAnswerMarkup(x,guided=false){
 if(guided)return sourceCorrection(x);
 const p=visibleAnswer(id);
 if(!p?.done)return '';
 return `<div class="feedback qcm-feedback" id="feedback" role="status" aria-live="polite"><h3 class="${p.ok?'feedok':'feedno'}">${p.ok?'✓ Bonne réponse':'✕ Mauvaise réponse'}</h3>${p.ok?`<div class="analysis-body">${formatPlayAnalysis(pedagogicText(x.explanation,x))}</div>`:`<p>${playHint(x,p.pick)?esc(playHint(x,p.pick)):'Réessayez une autre proposition.'}</p>`}${p.ok?postPlayAlternatives(x):''}</div>`;
}
function cardAnswerArea(x,guided=false){
 const p=visibleAnswer(id),show=guided?(playSeen||!!p?.done):!!p?.done;
 return `<div class="qpjb-answer-area qpjb-card-answer-area${show?' is-open':''}"${show?'':' aria-hidden="true" inert'}><div class="qpjb-answer-content">${show?cardAnswerMarkup(x,guided):''}</div></div>`;
}
function updateCardAnswer(x,guided=false){
 const quiz=document.querySelector('.cq-stage');
 const group=quiz?.querySelector('.cq-options');
 const area=quiz?.querySelector('.qpjb-card-answer-area');
 if(!group||!area||!Array.isArray(x?.options))return false;
 if(!guided)syncCardLead(x);
 const p=visibleAnswer(id),selected=guided?chosen:(p?.done?p.pick:chosen);
 for(const button of group.querySelectorAll('.cq-option[data-answer-index]')){
  const active=Number(button.dataset.answerIndex)===selected;
  button.classList.toggle('selected',active);
  button.classList.toggle('correct',!guided&&!!p?.done&&active&&!!p.ok);
  button.classList.toggle('wrong',!guided&&!!p?.done&&active&&!p.ok);
  button.setAttribute('aria-pressed',String(active));
 }
 const open=guided?(playSeen||!!p?.done):!!p?.done;
 if(!open){
  area.dataset.openRequested='no';
  area.classList.remove('is-open');
  area.setAttribute('aria-hidden','true');
  area.inert=true;
  return true;
 }
 area.dataset.openRequested='yes';
 const content=area.querySelector('.qpjb-answer-content');
 content.innerHTML=cardAnswerMarkup(x,guided);
 colorAllSuits(content);
 area.removeAttribute('aria-hidden');
 area.inert=false;
 if(!area.classList.contains('is-open')){
  requestAnimationFrame(()=>{
   if(area.isConnected&&area.dataset.openRequested==='yes')area.classList.add('is-open');
  });
 }
 return true;
}
function uncheckCardAnswer(x,guided=false){
 cancelCardScroll();
 // Le premier choix de la visite reste enregistré après désélection.
 redoAttempt=null;chosen=null;revealed=false;playSeen=false;
 if(!updateCardAnswer(x,guided))render();
 const status=document.getElementById('source-answer-status');
 if(status)status.textContent='';
 const live=document.getElementById('qpjb-answer-announcement');
 if(live)live.textContent='';
}
function pickCard(index){
 const x=current();if(!x||!Number.isInteger(index)||index<0||index>=x.options.length)return;
 if(visibleAnswer(id)?.done&&visibleAnswer(id).pick===index){uncheckCardAnswer(x);return}
 chosen=index;const ok=index===x.answerIndex;
 recordAnswer(id,index,ok);
 if(!updateCardAnswer(x))render();
 restoreChoiceFocus('play',index,ok);
 scheduleCardScroll();
}
function playHint(x,index){
 const m=x?.playPretryHints||{};
 const note=m[String(index)];
 return (typeof note==='string'&&note.trim())?note:'';
}
function postPlayAlternatives(x){
 if(!x?.options||!x.playPretryHints)return '';
 const entries=x.options.map((opt,i)=>({opt,i,note:playHint(x,i)})).filter(e=>e.i!==x.answerIndex&&e.note);
 if(!entries.length)return '';
 return `<div class="postsolution-notes"><button type="button" class="postsolution-trigger" aria-expanded="false" aria-controls="postsolution-${esc(x.id)}" onclick="togglePostsolution(this)">Pourquoi les autres propositions ne conviennent pas</button><div id="postsolution-${esc(x.id)}" class="postsolution-body" aria-hidden="true" inert><div class="postsolution-body-inner"><div class="postsolution-grid">${entries.map(e=>`<div class="postsolution-item"><strong>${esc(e.opt)}</strong><p>${esc(e.note)}</p></div>`).join('')}</div></div></div></div>`;
}
function cardChoicesCompact(x){return x?.options?.length===4&&x.options.every(o=>String(o).length<=50)}
function cardTokenChoices(x){return x?.options?.length>0&&x.options.every(o=>/^(?:[♠♥♦♣]\s*(?:10|[ARDV2-9])|(?:10|[ARDV2-9])\s*[♠♥♦♣]|Nord|Sud|Est|Ouest)$/i.test(String(o).trim()))}
function quizCard(x){if(sourceGuided(x))return quizCardSource(x);const p=visibleAnswer(id),picked=p?.done?p.pick:chosen;return `<div class="qpjb-quiz-nav"><button class="back" onclick="go('${playBackTarget()}')">← ${guidedCardReturn?'Parcours guidé':randomMode?'Thèmes de carte':'Jeu de la carte'}</button><span class="badge">Exercice ${seqNum(x)}</span></div><div class="panel cq-stage${cardChoicesCompact(x)?' cq-compact':''}${cardTokenChoices(x)?' cq-token-options':''}"><h2>${x.type==='defense'?'À vous de défendre':'À vous de jouer'}</h2>${cardLeadContext(x)}<p class="q">${esc(x.prompt)}</p><div class="card-task-columns">${renderCardDiagram(x,cardAuction(x))}<div class="card-task-options"><div class="cq-options">${x.options.map((o,i)=>`<button data-answer-index="${i}" class="cq-option ${picked===i?'selected':''} ${p?.done&&i===p.pick?(p.ok?'correct':'wrong'):''}" onclick="pickCard(${i})" aria-pressed="${picked===i}">${esc(o)}</button>`).join('')}</div></div></div>${cardAnswerArea(x)}</div>${nav()}`}
function nav(){
 const scope=rel(),deck=sessionIds.length?sessionIds.map(k=>scope.find(x=>x.id===k)).filter(Boolean):scope,pos=deck.findIndex(x=>x.id===id);
 return `<div class="footnav"><button class="btn" onclick="${pos>0?`item('${deck[pos-1].id}')`:`go('${randomMode?(cat==='play'?'playtopics':'topics'):'list'}')`}">← ${pos>0?'Précédent':guidedCardReturn?'Parcours guidé':randomMode?'Thématiques':'Liste'}</button><button class="btn primary" onclick="${pos+1<deck.length?`item('${deck[pos+1].id}')`:`go('${randomMode?(cat==='play'?'playtopics':'topics'):'list'}')`}">${pos+1<deck.length?'Suivant →':guidedCardReturn?'Retour au parcours':randomMode?'Thématiques':'Retour à la liste'}</button></div>`;
}
function colorAllSuits(root){if(!root)return;const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);const list=[];let node;while((node=walker.nextNode())){if(!/[♠♥♦♣]/.test(node.nodeValue||''))continue;const el=node.parentElement;if(!el||el.closest('script,style,select,option,textarea,.sym,.symbol-suit,.deal-suit,.deal-playing-card'))continue;list.push(node)}for(const n of list){const frag=document.createDocumentFragment();// Inclure FE0F/FE0E : Safari peut autrement afficher un glyphe emoji monochrome/blanc.
const parts=n.nodeValue.split(/([♠♥♦♣])[\uFE0E\uFE0F]?/g);for(const piece of parts){if(/^[♠♥♦♣]$/.test(piece)){const span=document.createElement('span');span.className='symbol-suit '+(piece==='♣'?'suit-black suit-club':piece==='♦'?'suit-red suit-diamond':piece==='♥'?'suit-red':'suit-black');span.textContent=piece+'\uFE0E';frag.appendChild(span)}else if(piece){frag.appendChild(document.createTextNode(piece))}}n.parentNode.replaceChild(frag,n)}}
function render(){document.documentElement.classList.toggle('qpjb-quiz-active',view==='quiz');document.documentElement.classList.toggle('qpjb-card-play-active',view==='quiz'&&cat==='play');const root=document.getElementById('root');root.innerHTML=view==='home'?pageHome():view==='topics'?pageTopics():view==='playtopics'?pagePlayTopics():view==='list'||view==='plays'?pageList():view==='quiz'?(cat==='play'?(current().exerciseFormat==='original_free'?quizOriginal(current()):current().exerciseFormat==='carte_qcm'?quizCard(current()):quizP(current())):quizB(current())):pageHome();if(QPJB2Test.active&&view==='quiz'&&cat==='play'){const x=current();if(x&&!visibleAnswer(id)?.ok&&!playSeen){const host=document.createElement('div');root.querySelector('.footnav')?.before(host);QPJB2Test.button(host,()=>{if(current()?.id!==x.id)return;if(x.exerciseFormat==='carte_qcm'&&Number.isInteger(x.answerIndex)){if(sourceGuided(x))chooseSource(x.answerIndex);else pickCard(x.answerIndex);host.remove()}else if(x.exerciseFormat!=='carte_qcm'){revealPlay()}else{host.remove()}})}}if(storageWarning)root.insertAdjacentHTML('afterbegin',storageNotice());colorAllSuits(root);if(embeddedMode)window.parent.postMessage({type:'qpjb-training-view',quiz:view==='quiz',mode:cat==='play'?'play':'bidding'},location.origin);trainingReportHeight()}
// Un autre onglet du même navigateur vient de sauver des réponses.
// L'événement contient aussi les changements perdus lors d'une écriture
// concurrente : les fusionner et réécrire uniquement si nécessaire.
function refreshSharedProgress(){
 if(view==='list'||view==='plays'){
   redrawList();
   const progressLabel=document.querySelector('.list-progress');
   if(progressLabel){const all=rel();progressLabel.textContent=validatedCount(all)+'/'+all.length+' validés'}
 }else if(view==='topics'||view==='playtopics'||view==='home'){
   const activeTiles=[...document.querySelectorAll('.topic-group .tile,.home-tile')];
   const focusIndex=activeTiles.indexOf(document.activeElement),scroll=trainingScrollY();
   render();
   if(focusIndex>=0)document.querySelectorAll('.topic-group .tile,.home-tile')[focusIndex]?.focus({preventScroll:true});
   trainingScrollTo(scroll);
 }
 // Ne pas détruire un QCM pendant la réponse : la progression est déjà à jour.
}
window.addEventListener('storage',event=>{
 if(!trainingOpened)return;
 if(event.key===TRAINING_RESTORE_EPOCH||event.key===TRAINING_RESTORE_BUSY){trainingProgressWriteAllowed();return;}
 if(event.key!==KEY||event.newValue===null||!trainingProgressWriteAllowed())return;
 try{
   const remote=cleanProgress(JSON.parse(event.newValue));
   const merged=mergeProgress(saved,remote);
   const changed=JSON.stringify(merged)!==JSON.stringify(saved);
   saved=merged;
   if(JSON.stringify(merged)!==JSON.stringify(remote))update();
   if(changed)refreshSharedProgress();
 }catch(e){/* Conserver la copie en mémoire si un autre onglet écrit un JSON invalide. */}
});
window.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&view==='quiz')go('list');
 else if(e.key==='Escape'&&integratedMode&&(view==='topics'||view==='playtopics'))quitTraining();
});
if(embeddedMode){
 window.addEventListener('message',event=>{
  if(event.origin!==location.origin||event.source!==window.parent)return;
  if(event.data?.type==='qpjb-training-scroll-mode'){
   trainingOuterScroll=!!event.data.outer;
   document.documentElement.classList.toggle('qpjb-parent-scroll',trainingOuterScroll);
   if(trainingOuterScroll){
     const h=Number(event.data.viewportHeight);
     document.documentElement.style.setProperty('--qpjb-training-viewport-height',
       (Number.isFinite(h)&&h>0?h:window.parent.innerHeight)+'px');
   }
   trainingReportHeight();return;
  }
  if(event.data?.type==='qpjb-training-nav-apply'){
   const pending=trainingPendingNav;
   if(!pending||pending.seq!==event.data.seq)return;
   trainingPendingNav=null;
   try{pending.action()}
   finally{window.parent.postMessage({type:'qpjb-training-nav-done',seq:event.data.seq},location.origin)}
   // Conserver le dernier clic exprimé pendant la transition.
   const queued=trainingQueuedNav;trainingQueuedNav=null;
   if(queued)trainingNavigate(queued);
   return;
  }
  if(event.data?.type==='qpjb-training-route-restore'){
   const r=event.data.route;
   const valid=['topics','playtopics','list','plays','quiz','home'];
   if(!r||!valid.includes(r.view))return;
   activateTraining();
   ++trainingSelectSeq;
   const required=r.cat==='play'||r.view==='playtopics'?'play':'bidding';
   if(!trainingDataReady(required)){
    ensureTrainingData(required).then(()=>window.dispatchEvent(
     new MessageEvent('message',{data:event.data,origin:event.origin,source:event.source})
    )).catch(trainingDataFailure);
    return;
   }
   try{
     trainingPendingNav=null;trainingQueuedNav=null;
     cat=String(r.cat||'');id=String(r.id||'');
     status=String(r.status||'all');ptopic=String(r.ptopic||'all');
     sessionIds=Array.isArray(r.sessionIds)?r.sessionIds.filter(v=>typeof v==='string'):[];
     randomMode=!!r.randomMode;
     trainingApplyPage(r.view,r.view==='list'||r.view==='plays',false);
   }finally{
     window.parent.postMessage({type:'qpjb-training-nav-done',seq:event.data.seq},location.origin);
   }
   return;
  }
  if(event.data?.type==='qpjb-training-preload'){
   const mode=event.data.mode;
   if(mode==='bidding'||mode==='play')ensureTrainingData(mode).catch(()=>{});
   return;
  }
  if(event.data?.type!=='qpjb-training-select')return;
  const mode=event.data.mode;
  if(mode==='bidding'||mode==='play'){
   activateTraining();
   const seq=++trainingSelectSeq,target=mode==='bidding'?'topics':'playtopics';
   const apply=()=>{
    if(seq!==trainingSelectSeq)return;
    if(view===target&&(mode==='play'?cat==='play':cat!=='play')){
     trainingReportHeight();
     window.parent.postMessage({type:'qpjb-training-view',quiz:false,mode},location.origin);
    }else typ(mode,true);
   };
   if(trainingDataReady(mode))apply();
   else ensureTrainingData(mode).then(apply).catch(error=>{if(seq===trainingSelectSeq)trainingDataFailure(error)});
  }
 });
}
// Charger seulement les données utiles à l'espace ouvert. Les autres
// données sont récupérées au premier changement de mode, depuis le cache
// hors ligne lorsque le réseau est absent.

function startLocalCardCurriculum(){
 const args=new URLSearchParams(location.search),chapter=args.get('chapter'),single=args.get('exercise'),objective=args.get('objective');
 const mixed=args.get('revision')==='mixte',mini=args.get('mini');
 const requested=mixed||mini!==null||chapter!==null||single!==null||objective!==null;
 if(!requested)return false;
 let deck=[];
 if(Number(chapter)>0&&String(Number(chapter))!==chapter||chapter!==null&&!Object.hasOwn(V19_GROUPS,chapter)){document.getElementById('root').innerHTML='<p>Atelier inconnu. <a href="../card-curriculum.html">Retour aux ateliers</a></p>';return true}
 if(mini!==null&&!mixed&&chapter===null&&single===null&&objective===null)deck=QPJB2EarlyCard.resolve(mini)?.ids.slice()||[];
 else if(mini===null&&mixed&&chapter===null&&single===null&&objective===null)deck=QPJB2MixedCheckpoints.resolve(args.get('jalon'))?.cards.slice()||[];
 else if(mini===null&&chapter!==null){const g=V19_GROUPS[chapter];deck=objective?g.workshops.find(w=>w.id===objective)?.items||[]:g.items.slice()}
 else if(mini===null&&single!==null)deck=[single];
 if(single!==null&&chapter!==null)deck=deck.includes(single)?[single]:[];
 if(!deck.length||deck.some(k=>!D.play.some(q=>q.id===k&&q.reviewStatus!=='a_verifier'))){document.getElementById('root').innerHTML='<p>Exercice non disponible. <a href="../card-curriculum.html">Retour aux ateliers</a></p>';return true}
 curriculumActive=true;mixedCardRevision=mixed&&chapter===null&&single===null&&objective===null;guidedCardReturn=mixedCardRevision||mini!==null&&args.get('parcours')==='1'||args.get('parcours')==='1'&&/^(?:[1-9]|1[0-9]|20)$/.test(chapter||'')&&!single&&!objective;cat='play';ptopic='all';status='all';randomMode=false;sessionIds=deck;
 id=args.get('resume')==='1'?deck.find(k=>!saved[k]?.done)||deck[0]:deck[0];sessionQuizStates.clear();trainingApplyPage('quiz',false,false);
 return true;
}
window.QPJBCardPilot={state:()=>JSON.parse(JSON.stringify({id,view,sessionIds,progress:saved,curriculumActive})),ids:()=>D.play.map(q=>q.id),plan:()=>JSON.parse(JSON.stringify(V19_GROUPS))};
ensureTrainingData(initialMode==='play'?'play':'bidding').then(()=>{
 if(!startLocalCardCurriculum())render();
 if(embeddedMode&&typeof ResizeObserver!=='undefined'){
  const resizeObserver=new ResizeObserver(trainingReportHeight);
  resizeObserver.observe(document.getElementById('root'));
 }
 if(embeddedMode)window.addEventListener('resize',trainingReportHeight);
 if(typeof performance!=='undefined')performance.mark('qpjb-training-first-render');
 // Ne rendre l'iframe visible qu'une fois les données et polices prêtes.
 if(embeddedMode)document.fonts.ready.then(()=>{
  performance.mark('qpjb-training-fonts-ready');
  trainingReportHeight();
  window.parent.postMessage({type:'qpjb-training-ready',mode:initialMode==='play'?'play':'bidding'},location.origin);
 });
}).catch(trainingDataFailure);