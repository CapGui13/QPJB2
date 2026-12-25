/* QPJB2: schema validation and lossless merge for Fondamentaux.
   Pure functions: no local/session storage, DOM, or side effects. */
(function(root){
'use strict';
const EVENT='qpjb2-fundamental-event-v67:';
const VIEW='qpjb2-fundamental-view-v67:';
const TEST='qpjb2-test:';
const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
const plain=o=>o!==null&&typeof o==='object'&&!Array.isArray(o)&&(Object.getPrototypeOf(o)===Object.prototype||Object.getPrototypeOf(o)===null);
const token=s=>typeof s==='string'&&s.length>0&&s.length<=200&&/^[A-Za-z0-9._-]+$/.test(s);
const allowed=(o,required,optional=[])=>plain(o)&&required.every(k=>own(o,k))&&Object.keys(o).every(k=>required.includes(k)||optional.includes(k));
const isoDate=s=>{if(typeof s!=='string')return false;const n=Date.parse(s);return Number.isFinite(n)&&new Date(n).toISOString()===s};
const actualMode=mode=>mode==='normal'||mode==='beta';
const prefix=(mode,kind)=>(mode==='beta'?TEST:'')+kind;
const error=(errors,path,why)=>errors.push(path+': '+why);
const clone=o=>JSON.parse(JSON.stringify(o));
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b); // normalized fixed field ordering
function buildCatalog(catalog,errors){
 if(!plain(catalog)||!Array.isArray(catalog.items)||!Array.isArray(catalog.groups)||!Array.isArray(catalog.reviews)){
  error(errors,'catalog','items, groups et reviews requis');return null;
 }
 const items=new Map(),groups=new Map(),reviews=new Map();
 for(const q of catalog.items){
  if(!plain(q)||!token(q.id)||items.has(q.id)||!Array.isArray(q.options)||!q.options.length||!Number.isInteger(q.answerIndex)||q.answerIndex<0||q.answerIndex>=q.options.length){
   error(errors,'catalog.items','question invalide ou dupliquée');continue;
  }
  items.set(q.id,q);
 }
 for(const [name,source,target] of [['groups',catalog.groups,groups],['reviews',catalog.reviews,reviews]]){
  for(const g of source){
   if(!plain(g)||!token(g.id)||target.has(g.id)||!Array.isArray(g.items)||!g.items.length||new Set(g.items).size!==g.items.length||g.items.some(id=>!items.has(id))){
    error(errors,'catalog.'+name,'groupe invalide, dupliqué, ou référence inconnue');continue;
   }
   target.set(g.id,g.items.slice());
  }
 }
 return {items,groups,reviews};
}
function validate(input,catalog,mode='normal'){
 const errors=[];
 if(!actualMode(mode))error(errors,'scope','mode normal ou beta requis');
 const bank=buildCatalog(catalog,errors);
 if(!allowed(input,['scope','events','views'])||!plain(input.events)||!plain(input.views)){
  error(errors,'backup','enveloppe attendue : scope, events, views uniquement');
  return {ok:false,errors,data:null};
 }
 if(input.scope!==mode)error(errors,'scope','la sauvegarde doit correspondre au mode actif');
 if(errors.length)return {ok:false,errors,data:null};
 const evPrefix=prefix(mode,EVENT),viewPrefix=prefix(mode,VIEW),events={},views={};
 for(const [key,e] of Object.entries(input.events)){
  const path='events.'+key;
  if(!key.startsWith(evPrefix)||!token(key.slice(evPrefix.length))){error(errors,path,'clé événement hors périmètre ou invalide');continue}
  if(!allowed(e,['id','pick','correct','recalled','beta','at'],['pendingReview','review','reviewRun'])){error(errors,path,'structure événement invalide');continue}
  const q=bank.items.get(e.id);
  if(!q||!Number.isInteger(e.pick)||e.pick<0||e.pick>=q.options.length){error(errors,path,'question ou choix inconnu');continue}
  if(typeof e.recalled!=='boolean'||typeof e.beta!=='boolean'||(mode==='normal'&&e.beta)||(e.beta&&!e.recalled)){error(errors,path,'indicateurs de mode/rappel invalides');continue}
  if(!isoDate(e.at)){error(errors,path,'date ISO invalide');continue}
  const pending=own(e,'pendingReview');
  if((pending&&(e.pendingReview!==true||e.correct!==null))||(!pending&&(typeof e.correct!=='boolean'||e.correct!==(e.pick===q.answerIndex)))){error(errors,path,'résultat incohérent');continue}
  const reviewed=own(e,'review')||own(e,'reviewRun');
  if(reviewed&&(!own(e,'review')||!own(e,'reviewRun')||!token(e.reviewRun)||!bank.reviews.get(e.review)?.includes(e.id))){
   error(errors,path,'révision ou identifiant de série invalide');continue;
  }
  events[key]={id:e.id,pick:e.pick,correct:e.correct,...(pending?{pendingReview:true}:{}),recalled:e.recalled,beta:e.beta,at:e.at,...(reviewed?{review:e.review,reviewRun:e.reviewRun}:{})};
 }
 for(const [key,v] of Object.entries(input.views)){
  const path='views.'+key;
  if(!key.startsWith(viewPrefix)){error(errors,path,'clé vue hors périmètre');continue}
  const suffix=key.slice(viewPrefix.length),m=/^(practice|learn|review):([A-Za-z0-9._-]{1,200})$/.exec(suffix);
  if(!m){error(errors,path,'type ou identifiant de vue invalide');continue}
  const [,kind,id]=m;
  const reviewed=kind==='review';
  const deck=reviewed?bank.reviews.get(id):bank.items.has(id)?[id]:bank.groups.get(id);
  if(!deck){error(errors,path,'vue absente du catalogue');continue}
  if(!allowed(v,reviewed?['cursor','key','recalled','run']:['cursor','key','recalled'])){
   error(errors,path,'structure vue invalide');continue;
  }
  if(!Number.isInteger(v.cursor)||v.cursor<0||v.cursor>deck.length||typeof v.recalled!=='boolean'||(v.key!==null&&typeof v.key!=='string')||(reviewed&&!token(v.run))||(kind==='learn'&&!v.recalled)){
   error(errors,path,'curseur, rappel, clé ou série invalide');continue;
  }
  const last=v.key===null?null:events[v.key];
  if(v.key!==null&&(!last||last.id!==deck[v.cursor]||(reviewed?(last.review!==id||last.reviewRun!==v.run):own(last,'review')))){
   error(errors,path,'référence au choix courant absente ou incohérente');continue;
  }
  if(reviewed){
   const answered=new Set(Object.values(events).filter(e=>e.review===id&&e.reviewRun===v.run).map(e=>e.id));
   if(!deck.slice(0,v.cursor).every(q=>answered.has(q))){error(errors,path,'série incomplète avant le curseur');continue}
  }
  views[key]={cursor:v.cursor,key:v.key,recalled:v.recalled,...(reviewed?{run:v.run}:{})};
 }
 return errors.length?{ok:false,errors,data:null}:{ok:true,errors:[],data:{scope:mode,events,views}};
}
function plan(local,incoming,choices={},catalog,mode='normal'){
 const a=validate(local,catalog,mode),b=validate(incoming,catalog,mode);
 const errors=[...a.errors.map(e=>'local: '+e),...b.errors.map(e=>'incoming: '+e)];
 const conflicts=[],stats={eventsAdded:0,eventsIdentical:0,eventsConflicted:0,viewsAdded:0,viewsIdentical:0,viewsConflicted:0,viewsLocal:0,viewsIncoming:0};
 if(!allowed(choices,[],['views'])||(own(choices,'views')&&!plain(choices.views)))error(errors,'choices','seules les décisions explicites de vues sont admises');
 if(errors.length)return {ok:false,errors,conflicts,data:null,stats};
 const decisions=choices.views||{},used=new Set();
 const events={...a.data.events},views={...a.data.views};
 for(const [key,e] of Object.entries(b.data.events)){
  if(!own(events,key)){events[key]=e;stats.eventsAdded++}
  else if(same(events[key],e)){stats.eventsIdentical++}
  else {stats.eventsConflicted++;conflicts.push({type:'event',key,local:clone(events[key]),incoming:clone(e)});error(errors,'events.'+key,'même identifiant, contenu différent; import bloqué')}
 }
 for(const [key,v] of Object.entries(b.data.views)){
  if(!own(views,key)){views[key]=v;stats.viewsAdded++;continue}
  if(same(views[key],v)){stats.viewsIdentical++;continue}
  stats.viewsConflicted++;
  if(own(decisions,key)){
   used.add(key);
   if(decisions[key]==='local'){stats.viewsLocal++;continue}
   if(decisions[key]==='incoming'){views[key]=v;stats.viewsIncoming++;continue}
   error(errors,'choices.'+key,'choisir local ou incoming');
  }
  conflicts.push({type:'view',key,local:clone(views[key]),incoming:clone(v)});
 }
 for(const key of Object.keys(decisions))if(!used.has(key))error(errors,'choices.'+key,'aucun conflit de vue correspondant');
 if(conflicts.length||errors.length)return {ok:false,errors,conflicts,data:null,stats};
 const result=validate({scope:mode,events,views},catalog,mode);
 return {...result,conflicts:[],stats};
}
const api=Object.freeze({validate,plan,EVENT,VIEW,TEST});
if(typeof module==='object'&&module.exports)module.exports=api;
root.QPJB2FundamentalBackup=api;
})(globalThis);
