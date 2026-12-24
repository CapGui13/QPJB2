function createFixedEngine(program, cards) {
  'use strict';
  const schema='QPJB_FIXE_INTERFACE_1', planId=program.id, blocks=program.blocks, threshold=5, maxLot=10;
  const clone=x=>JSON.parse(JSON.stringify(x));
  const empty=()=>({schema,planId,history:[],active:null});
  function bid(v){return typeof v==='string'&&/^(?:[1-7](?:♣|♦|♥|♠|SA)|Passe|Contre|Surcontre)$/.test(v)}
  // Keys of archived attempts must never be recalculated from today's corrigé.
  const keyRevisions=Object.freeze({'QPJB-V40-S27Q7':['3♣','2SA'],'SEF-L19-005':['4♣','2♠']});
  const isTarget=id=>Object.hasOwn(keyRevisions,id)&&Object.hasOwn(cards,id);
  const currentRevision=id=>isTarget(id)&&cards[id].answer===keyRevisions[id][1]?1:undefined;
  const answerFor=(id,revision)=>isTarget(id)?keyRevisions[id][revision===1?1:0]:cards[id]?.answer;
  function answerValid(a,id){const key=answerFor(id,a?.gradingRevision);return a&&a.id===id&&(!Object.hasOwn(a,'gradingRevision')||(isTarget(id)&&a.gradingRevision===1))&&(!Object.hasOwn(a,'historicalError')||(a.historicalError===true&&a.firstGuess===null&&a.mode!=='free'))&&['free','qcm','skip'].includes(a.mode)&&(a.firstGuess===null||(bid(a.firstGuess)&&a.firstGuess!==key&&a.mode!=='free'))&&(a.mode==='free'?a.choice===key:a.mode==='qcm'?cards[id].choices.includes(a.choice):a.choice===null);}
  function outcome(a){return (a.firstGuess||a.historicalError)?'wrong':a.mode==='skip'?'skip':a.choice!==answerFor(a.id,a.gradingRevision)?'wrong':a.mode==='qcm'?'help':'correct';}
  function facts(s){
    const pending=new Map();let cursor=s.migrationStart??0,remedies=0,serial=0;
    for(const id of s.migrationPending||[])pending.set(id,{id,first:++serial});
    for(const lot of s.history){
      if(lot.kind==='main')cursor++;else remedies++;
      for(const a of lot.answers){serial++; const r=outcome(a);if(r==='correct')pending.delete(a.id);else if(r==='wrong'&&!pending.has(a.id))pending.set(a.id,{id:a.id,first:serial});}
    }
    const ids=[...pending.values()].sort((a,b)=>a.first-b.first).map(x=>x.id);
    const remaining=blocks.length-cursor;
    const allowed=cursor>0&&ids.length>0&&(ids.length>=threshold||remaining===0);
    return {cursor,fixedCompleted:cursor-(s.migrationStart??0),historicalPosition:s.migrationStart??0,remedies,pending:ids,remaining,allowed,next:blocks[cursor]||null};
  }
  function expected(s,kind){const f=facts(s);if(kind==='main')return f.next?f.next.ids.slice():[];if(kind==='remedy')return f.allowed?f.pending.slice(0,maxLot):[];return [];}
  function start(s,kind){if(s.active)return false;const ids=expected(s,kind);if(!ids.length)return false;s.active={kind,ids,answers:[],draft:null};return true;}
  function setDraft(s,choice){const a=s.active;if(!a||a.answers.length>=a.ids.length||a.draft!==null)return false;const id=a.ids[a.answers.length];if(!bid(choice)||choice===answerFor(id,currentRevision(id)))return false;a.draft=choice;if(currentRevision(id)===1)a.draftRevision=1;return true;}
  function answer(s,mode,choice,firstGuess=null){const a=s.active;if(!a||a.answers.length>=a.ids.length)return false;const id=a.ids[a.answers.length],v={id,mode,choice,firstGuess};if(isTarget(id)&&(a.draftRevision===1||a.draft===null&&currentRevision(id)===1))v.gradingRevision=1;if(a.draft!==null&&a.draft!==firstGuess||!answerValid(v,v.id))return false;a.answers.push(v);a.draft=null;delete a.draftRevision;return true;}
  function finish(s){if(!s.active||s.active.answers.length!==s.active.ids.length)return false;s.history.push(clone(s.active));s.active=null;return true;}
  function validateLot(s,lot,complete,expectedIds){if(!lot||!Array.isArray(lot.ids)||!Array.isArray(lot.answers))throw Error('Séance illisible');const ids=expectedIds===undefined?expected(s,lot.kind):expectedIds;if(!ids.length||JSON.stringify(lot.ids)!==JSON.stringify(ids))throw Error('Tirage incompatible');if(Object.hasOwn(lot,'draftRevision')&&(lot.draftRevision!==1||lot.draft===null||!isTarget(ids[lot.answers.length])))throw Error('Révision de brouillon incohérente');if(lot.draft!==null&&(!bid(lot.draft)||complete||lot.answers.length>=ids.length||lot.draft===answerFor(ids[lot.answers.length],lot.draftRevision)))throw Error('Brouillon incohérent');if(lot.answers.length>ids.length||(complete&&lot.answers.length!==ids.length)||!lot.answers.every((a,i)=>answerValid(a,ids[i])))throw Error('Réponses incohérentes');}
  function load(raw){const p=typeof raw==='string'?JSON.parse(raw):clone(raw);if(!p||p.schema!==schema||p.planId!==planId||!Array.isArray(p.history)||!Object.hasOwn(p,'active'))throw Error('Progression incompatible avec ce prototype');const s=empty();if(Object.hasOwn(p,'migrationStart')||Object.hasOwn(p,'migrationPending')){if(!Number.isInteger(p.migrationStart)||p.migrationStart<0||p.migrationStart>blocks.length||!Array.isArray(p.migrationPending)||new Set(p.migrationPending).size!==p.migrationPending.length||p.migrationPending.some(id=>!Object.hasOwn(cards,id)))throw Error('Position historique invalide');s.migrationStart=p.migrationStart;s.migrationPending=clone(p.migrationPending);}const pending=new Set(s.migrationPending||[]);let cursor=s.migrationStart??0;const nextIds=kind=>kind==='main'?(blocks[cursor]?.ids.slice()||[]):kind==='remedy'&&cursor>0&&pending.size>0&&(pending.size>=threshold||blocks.length-cursor===0)?[...pending].slice(0,maxLot):[];for(const lot of p.history){validateLot(s,lot,true,nextIds(lot?.kind));s.history.push(clone(lot));if(lot.kind==='main')cursor++;for(const a of lot.answers){const r=outcome(a);if(r==='correct')pending.delete(a.id);else if(r==='wrong')pending.add(a.id);}}if(p.active!==null){validateLot(s,p.active,false,nextIds(p.active?.kind));s.active=clone(p.active);}return s;}
  return {empty,facts,expected,start,answer,finish,load,outcome,answerFor,currentRevision,setDraft,threshold,maxLot,blocks,cards};
}
if(typeof module!=='undefined'&&module.exports)module.exports=createFixedEngine;

/* Parcours fixe V6, interface native. Journal isolé du quiz libre. */
/* Parcours fixe : le journal est la seule source de vérité. Aucun calcul de maîtrise ni sélection adaptative. */
function createPrototypeEngine(program, cards) {
  'use strict';
  const schema='QPJB_FIXE_PROTO_1', planId=program.id, blocks=program.blocks, threshold=5, maxLot=10;
  const clone=x=>JSON.parse(JSON.stringify(x));
  const empty=()=>({schema,planId,history:[],active:null});
  function answerValid(a,id){return a&&a.id===id&&['choice','help'].includes(a.mode)&&((a.mode==='choice'&&cards[id].choices.includes(a.choice))||(a.mode==='help'&&a.choice===null));}
  function outcome(a){return a.mode==='help'?'help':a.choice===(a.id==='QPJB-V40-S27Q7'?'3♣':a.id==='SEF-L19-005'?'4♣':cards[a.id].answer)?'correct':'wrong';}
  function facts(s){
    const pending=new Map();let cursor=0,remedies=0,serial=0;
    for(const lot of s.history){
      if(lot.kind==='main')cursor++;else remedies++;
      for(const a of lot.answers){serial++; const r=outcome(a);if(r==='correct')pending.delete(a.id);else if(r==='wrong'&&!pending.has(a.id))pending.set(a.id,{id:a.id,first:serial});}
    }
    const ids=[...pending.values()].sort((a,b)=>a.first-b.first).map(x=>x.id);
    const remaining=blocks.length-cursor;
    const allowed=cursor>0&&ids.length>0&&(ids.length>=threshold||remaining===0);
    return {cursor,remedies,pending:ids,remaining,allowed,next:blocks[cursor]||null};
  }
  function expected(s,kind){const f=facts(s);if(kind==='main')return f.next?f.next.ids.slice():[];if(kind==='remedy')return f.allowed?f.pending.slice(0,maxLot):[];return [];}
  function start(s,kind){if(s.active)return false;const ids=expected(s,kind);if(!ids.length)return false;s.active={kind,ids,answers:[]};return true;}
  function answer(s,mode,choice){const a=s.active;if(!a||a.answers.length>=a.ids.length)return false;const v={id:a.ids[a.answers.length],mode,choice};if(!answerValid(v,v.id))return false;a.answers.push(v);return true;}
  function finish(s){if(!s.active||s.active.answers.length!==s.active.ids.length)return false;s.history.push(clone(s.active));s.active=null;return true;}
  function validateLot(s,lot,complete){if(!lot||!Array.isArray(lot.ids)||!Array.isArray(lot.answers))throw Error('Séance illisible');const ids=expected(s,lot.kind);if(!ids.length||JSON.stringify(lot.ids)!==JSON.stringify(ids))throw Error('Tirage incompatible');if(lot.answers.length>ids.length||(complete&&lot.answers.length!==ids.length)||!lot.answers.every((a,i)=>answerValid(a,ids[i])))throw Error('Réponses incohérentes');}
  function load(raw){const p=typeof raw==='string'?JSON.parse(raw):clone(raw);if(!p||p.schema!==schema||p.planId!==planId||!Array.isArray(p.history)||!Object.hasOwn(p,'active'))throw Error('Progression incompatible avec ce prototype');const s=empty();for(const lot of p.history){validateLot(s,lot,true);s.history.push(clone(lot));}if(p.active!==null){validateLot(s,p.active,false);s.active=clone(p.active);}return s;}
  return {empty,facts,expected,start,answer,finish,load,outcome,threshold,maxLot,blocks,cards};
}
if(typeof module!=='undefined'&&module.exports)module.exports=createPrototypeEngine;

/* Explicit migration: no inferred answers, no inferred course completion. */
function createFixedMigration(E, prototypeEngine, compatibleIds) {
 'use strict';
 const clone=x=>JSON.parse(JSON.stringify(x)), compat=new Set(compatibleIds), cards=E.cards, blocks=E.blocks;
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b), object=x=>x!==null&&typeof x==='object'&&!Array.isArray(x);
 const integer=(n,min,max)=>Number.isInteger(n)&&n>=min&&n<=max;
 const bid=x=>typeof x==='string'&&/^(?:[1-7](?:♣|♦|♥|♠|SA)|Passe|Contre|Surcontre)$/.test(x);
 const fail=x=>{throw Error(x)};
 function getLegacy(p){
  if(p.schema==='QPJB_V15_LOCAL')return p;
  if(p.schema==='QPJB_V51_TEST_BACKUP_V1'&&object(p.guidedState))return p.guidedState;
  if(p.format==='QPJB_PROGRESS_EXPORT_1'&&object(p.guidedV17)&&eq(p.guidedV17.course,p.algorithmState))return p.guidedV17;
  fail('Format historique non reconnu ou export incohérent.');
 }
 function legacyAnswer(a,id){
  if(!compat.has(id)||!object(a)||a.id!==id||typeof a.assisted!=='boolean'||(a.hadFreeError!==undefined&&typeof a.hadFreeError!=='boolean'))return null;
  const q=cards[id], key=E.answerFor(id), guess=a.firstGuess??null, had=a.hadFreeError===true||guess!==null;
  if(guess!==null&&(!bid(guess)||guess===key))return null;
  if(a.result==='skipped'&&a.choice==null)return {id,mode:'skip',choice:null,firstGuess:guess,...(had&&guess===null?{historicalError:true}:{})};
  if(!['correct','wrong'].includes(a.result)||!q.choices.includes(a.choice)||(a.choice===key)!==(a.result==='correct'))return null;
  return {id,mode:a.result==='correct'&&!a.assisted&&!had?'free':'qcm',choice:a.choice,firstGuess:guess,...(had&&guess===null?{historicalError:true}:{})};
 }
 function protoAnswer(a){return {id:a.id,mode:a.mode==='help'?'skip':'qcm',choice:a.choice,firstGuess:null};}
 function validateEvent(e,number){return object(e)&&e.session===number&&Array.isArray(e.answers)&&e.answers.length===10;}
 function append(s,b,answers){
  if(!E.start(s,'main'))fail('Bloc de migration inaccessible.');
  s.active.answers=clone(answers); // load checks each response and tirage
  if(!E.finish(s))fail('Bloc historique incomplet.');
  E.load(s);
 }
 function convert(source,policy='strict'){
  if(!['strict','position'].includes(policy))fail('Mode de migration inconnu.');
  if(!object(source))fail('Sauvegarde JSON invalide.');
  const s=E.empty();let kind,oldCourses=0,oldReviews=0,oldRemedies=0,oldActive=false,stop=null,transferredActive=0,oldAnswered=0,oldErrorCards=0,oldUnmappedErrors=0,historicalPosition=0;
  if(source.schema==='QPJB_FIXE_PROTO_1'){
   if(policy!=='strict')fail('Le prototype V6 reprend son programme exact.');kind='Prototype V6';const p=prototypeEngine.load(source); // exact plan and full original validation
   const main=p.history.filter(l=>l.kind==='main');oldCourses=main.filter((l,i)=>blocks[i].kind==='course').length;oldReviews=main.length-oldCourses;oldRemedies=p.history.length-main.length;oldActive=!!p.active;oldAnswered=p.history.reduce((n,l)=>n+l.answers.length,0)+(p.active?.answers.length||0);
   for(let i=0;i<main.length;i++)append(s,blocks[i],main[i].answers.map(protoAnswer));
   if(p.active?.kind==='main'){
    E.start(s,'main');s.active.answers=p.active.answers.map(protoAnswer);transferredActive=s.active.answers.length;
   }
   if(p.active?.kind==='remedy')stop='Révision personnalisée entamée archivée, non reprise automatiquement.';
  }else{
   kind='Ancien parcours adaptatif';const p=getLegacy(source),c=p.course;
   if(p.schema!=='QPJB_V15_LOCAL'||!object(c)||c.version!==1||!integer(c.completed,0,65)||!Array.isArray(c.journal)||!Array.isArray(p.reviews)||!object(c.entries))fail('Journal adaptatif illisible.');
   oldCourses=c.completed;oldReviews=p.reviews.length;oldRemedies=Array.isArray(p.catchupHistory)?p.catchupHistory.length:0;oldActive=!!(c.active||p.reviewActive||p.catchupActive);
   const courses=new Map(),reviews=new Map();
   for(const e of c.journal){if(e?.mode!=='parcours')continue;if(!integer(e.session,1,c.completed)||!validateEvent(e,e.session)||courses.has(e.session))fail('Journal de cours incomplet ou dupliqué.');courses.set(e.session,e.answers);}
   for(const e of p.reviews){if(!object(e)||!integer(e.after,5,65)||e.after%5||e.after>c.completed||!Array.isArray(e.answers)||e.answers.length!==10||reviews.has(e.after/5))fail('Journal de révisions incohérent.');reviews.set(e.after/5,e.answers);}
   oldAnswered=[...courses.values(),...reviews.values()].reduce((n,a)=>n+a.length,0);
   if(policy==='position'){
    // Do not call older blocks completed in the fixed programme. Anchor on the old course number.
    historicalPosition=blocks.findIndex(b=>b.kind==='course'?b.number>c.completed:b.number*5>=c.completed&&!reviews.has(b.number));
    if(historicalPosition<0)historicalPosition=blocks.length;
    // A previous missing general review must not be retroactively claimed as a fixed review.
    const pending=new Map(),unmapped=new Set();
    const observe=a=>{if(!object(a)||typeof a.id!=='string')return;const x=legacyAnswer(a,a.id);if(!x){if(a.result==='wrong'||a.hadFreeError===true)unmapped.add(a.id);return;}const o=E.outcome(x);if(o==='wrong'){if(!pending.has(x.id))pending.set(x.id,true);}else if(o==='correct')pending.delete(x.id);};
    const catchups=Array.isArray(p.catchupHistory)?p.catchupHistory:[];
    // Legacy catchups without an after marker cannot be ordered reliably; only archival in that case.
    for(let n=1;n<=c.completed;n++){for(const a of courses.get(n)||[])observe(a);if(n%5===0)for(const a of reviews.get(n/5)||[])observe(a);for(const l of catchups)if(l?.after===n&&Array.isArray(l.answers))for(const a of l.answers)observe(a);}
    for(const l of catchups)if(!integer(l?.after,1,c.completed)&&Array.isArray(l?.answers))for(const a of l.answers)if(typeof a?.id==='string'){pending.delete(a.id);unmapped.add(a.id);}
    // Active answers are archival, since their block must be restarted on the new programme.
    s.migrationStart=historicalPosition;s.migrationPending=[...pending.keys()];oldErrorCards=pending.size;oldUnmappedErrors=unmapped.size;
    stop='Reprise au niveau atteint : '+historicalPosition+' positions antérieures non validées dans le parcours fixe. Les séances anciennes et les éventuelles réponses en cours restent archivées.';
   }else for(const b of blocks){
    const old=(b.kind==='course'?courses:reviews).get(b.number);
    if(!old){stop='Bloc '+(b.kind==='course'?'S':'R')+b.number+' sans journal détaillé complet.';break;}
    // Complete blocks can have different ordering; identical ID multiset and all recorded answers required.
    const byId=new Map(old.map(a=>[a?.id,a]));if(byId.size!==10||!b.ids.every(id=>byId.has(id))){stop='Bloc '+(b.kind==='course'?'S':'R')+b.number+' différent du programme fixe.';break;}
    const answers=b.ids.map(id=>legacyAnswer(byId.get(id),id));if(answers.some(a=>!a)){stop='Bloc '+(b.kind==='course'?'S':'R')+b.number+' : réponse ou carte non transférable.';break;}
    append(s,b,answers);
   }
   // An active adaptive block is never silently recreated: the source is preserved as archive.
  }
  const cursor=E.facts(s).cursor,summary={kind,policy,oldCourses,oldReviews,oldRemedies,oldActive,oldAnswered,transferredBlocks:cursor-historicalPosition,transferredActive,historicalPosition,oldErrorCards,oldUnmappedErrors,stop};
  const restored=E.load(s);return {state:restored,summary};
 }
 function migrate(source,policy='strict'){const {state,summary}=convert(source,policy);state.migration={source:clone(source),summary};return state;}
 function load(raw){const p=typeof raw==='string'?JSON.parse(raw):clone(raw);const state=E.load(p);if(!Object.hasOwn(p,'migration')){
   if(Object.hasOwn(state,'migrationStart')||Object.hasOwn(state,'migrationPending'))fail('Position historique sans source.');
   if([...state.history,...(state.active?[state.active]:[])].some(l=>l.answers.some(a=>a.historicalError)))fail('Erreur historique sans source.');return state;
  }
  if(!object(p.migration)||!object(p.migration.source))fail('Archive historique illisible.');
  const {state:original,summary}=convert(p.migration.source,p.migration.summary?.policy);
  if(!eq(state.migrationStart,original.migrationStart)||!eq(state.migrationPending,original.migrationPending))fail('Position ou erreurs historiques modifiées.');
  if(!eq(p.migration.summary,summary)||!eq(state.history.slice(0,original.history.length),original.history))fail('Historique migré modifié.');
  let firstNew=original.history.length;
  if(original.active){const l=state.history[firstNew]||state.active;if(!l||l.kind!==original.active.kind||!eq(l.ids,original.active.ids)||!eq(l.answers.slice(0,original.active.answers.length),original.active.answers))fail('Séance migrée modifiée.');}
  for(const l of [...state.history.slice(firstNew),...(state.active?[state.active]:[])])if(l.answers.some(a=>a.historicalError))fail('Erreur historique sans source de migration.');
  state.migration=clone(p.migration);return state;
 }
 return {convert,migrate,load};
}
if(typeof module!=='undefined'&&module.exports)module.exports=createFixedMigration;

