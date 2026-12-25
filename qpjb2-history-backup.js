/* V100 — historical quiz, card and workshop backup: pure validation and merge planning. */
(function(root){
'use strict';
const FREE='qpjb2-free-bidding-event-v1:',WORK='qpjb2-guided-workshop-v1:',TEST='qpjb2-test:';
const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
const obj=x=>x!==null&&typeof x==='object'&&!Array.isArray(x)&&Object.prototype.toString.call(x)==='[object Object]';
const safeKey=k=>typeof k==='string'&&k.length>0&&k.length<=256&&!['__proto__','constructor','prototype'].includes(k);
const str=x=>typeof x==='string'&&x.length>0&&x.length<=1024;
const bool=x=>typeof x==='boolean';
const date=x=>str(x)&&Number.isFinite(Date.parse(x));
const count=x=>Number.isSafeInteger(x)&&x>=0;
const bid=x=>typeof x==='string'&&/^(?:[1-7](?:♣|♦|♥|♠|SA)|Passe|Contre|Surcontre)$/.test(x);
const unique=x=>Array.isArray(x)&&new Set(x).size===x.length;
const clone=x=>JSON.parse(JSON.stringify(x));
const canonical=x=>Array.isArray(x)?'['+x.map(canonical).join(',')+']':obj(x)?'{'+Object.keys(x).sort().map(k=>JSON.stringify(k)+':'+canonical(x[k])).join(',')+'}':JSON.stringify(x);
const same=(a,b)=>canonical(a)===canonical(b);
const allowed=(o,fields)=>Object.keys(o).every(k=>fields.includes(k));
const prefix=(mode,p)=>(mode==='beta'||mode==='test'||mode?.test===true?TEST:'')+p;
function makeMap(arr,key){const m=new Map();if(Array.isArray(arr))for(const x of arr){const id=typeof x==='string'?x:x?.[key];if(safeKey(id)){if(m.has(id))throw Error('Catalogue ambigu : '+id);m.set(id,x)}}return m;}
function validFree(e,q){
 if(!obj(e)||!allowed(e,['id','at','result','choice','mode','assisted','firstGuess','hadFreeError']))return false;
 if(!str(e.id)||!date(e.at)||!['correct','wrong','skipped'].includes(e.result)||!bool(e.assisted)||!bool(e.hadFreeError)||!['qcm','libre','skip'].includes(e.mode))return false;
 if(e.hadFreeError!==(e.firstGuess!==null)||e.firstGuess!==null&&(!bid(e.firstGuess)||e.firstGuess===q.answer))return false;
 if(e.result==='skipped')return e.choice===null&&e.mode==='skip'&&!e.assisted;
 if(!Array.isArray(q.choices)||!q.choices.includes(e.choice)||(e.result==='correct')!==(e.choice===q.answer))return false;
 return e.mode==='qcm'?e.assisted:e.mode==='libre'&&!e.assisted&&!e.hadFreeError&&e.result==='correct';
}
function cardChoice(q,pick,ok){
 if(!bool(ok))return false;
 if(Array.isArray(q.options)&&Number.isInteger(q.answerIndex))return Number.isInteger(pick)&&pick>=0&&pick<q.options.length&&ok===(pick===q.answerIndex);
 // The two open historical formats have explicit self-evaluation, not a scored choice.
 return q.exerciseFormat==='original_free'?pick==='auto-évaluation source'||pick===null:pick===null;
}
function validCard(r,q){
 if(!obj(r)||!allowed(r,['done','ok','attempts','history','pick','validated','lastAttemptAt','_syncBaseAttempts','_syncVisits','_syncAt','_syncId','reviewMastered','needsReview','firstTryOk']))return false;
 if(r.done!==true||!bool(r.ok))return false;
 if(own(r,'attempts')&&!count(r.attempts))return false;
 for(const field of ['validated','reviewMastered','needsReview','firstTryOk'])if(own(r,field)&&!bool(r[field]))return false;
 for(const field of ['lastAttemptAt','_syncAt'])if(own(r,field)&&!date(r[field]))return false;
 if(own(r,'_syncId')&&!str(r._syncId))return false;
 if(!cardChoice(q,own(r,'pick')?r.pick:null,r.ok))return false;
 const sync=own(r,'_syncBaseAttempts')||own(r,'_syncVisits');
 if(sync&&(!count(r._syncBaseAttempts)||!unique(r._syncVisits)||!r._syncVisits.every(str)||r.attempts!==r._syncBaseAttempts+r._syncVisits.length))return false;
 if(own(r,'history')){
  if(!Array.isArray(r.history)||r.history.length>30)return false;
  const ids=new Set();
  for(const h of r.history){
   if(!obj(h)||!allowed(h,['pick','ok','at','syncId'])||!date(h.at)||!cardChoice(q,h.pick,h.ok))return false;
   if(own(h,'syncId')){if(!str(h.syncId)||ids.has(h.syncId))return false;ids.add(h.syncId);}
  }
  if(own(r,'_syncId')){
   const last=r.history.find(h=>h.syncId===r._syncId);
   if(!last||last.at!==r._syncAt||last.ok!==r.ok||last.pick!==(own(r,'pick')?r.pick:null))return false;
  }
 }else if(own(r,'_syncId')||sync)return false;
 return true;
}
function validWorkshop(w,id,q){
 if(!obj(w)||!allowed(w,['schema','objective','completed','ids','firstCompletedAt','attempted','graded','correct']))return false;
 if(w.schema!=='QPJB2_WORKSHOP_V1'||w.objective!==id||w.completed!==true||!date(w.firstCompletedAt)||!unique(w.ids)||!w.ids.length||!w.ids.every(safeKey)||w.attempted!==w.ids.length||!count(w.graded)||!count(w.correct)||w.correct>w.graded||w.graded>w.attempted)return false;
 if(!q)return false;
 if(obj(q)&&Array.isArray(q.ids)&&!same([...q.ids].sort(),[...w.ids].sort()))return false;
 if(obj(q)&&count(q.graded)&&q.graded!==w.graded)return false;
 return true;
}
function validate(raw,catalog={},mode='normal'){
 const errors=[],data={free:{},card:{},workshops:{}};
 const bad=(path,why)=>errors.push(path+': '+why);
 if(!obj(raw)||!allowed(raw,['free','card','workshops']))return {ok:false,errors:['Historique : structure inconnue.'],data:null};
 let bids,cards,workshops;
 try{bids=makeMap(catalog.bids,'id');cards=makeMap(catalog.cards,'id');workshops=makeMap(catalog.workshops,'objective');}catch(e){return{ok:false,errors:[e.message],data:null};}
 const fp=prefix(mode,FREE),wp=prefix(mode,WORK);
 for(const section of ['free','card','workshops']){
  if(!own(raw,section))continue;
  const values=raw[section];if(!obj(values)){bad(section,'collection invalide');continue;}
  for(const [key,value] of Object.entries(values)){
   if(!safeKey(key)){bad(section,'clé invalide');continue;}
   let valid=false;
   if(section==='free'){
    const suffix=key.slice(fp.length),q=bids.get(value?.id);
    valid=key.startsWith(fp)&&/^[A-Za-z0-9_-]{1,128}$/.test(suffix)&&!!q&&validFree(value,q);
   }else if(section==='card'){
    const q=cards.get(key);valid=!!q&&validCard(value,q);
   }else{
    const id=key.slice(wp.length);valid=key.startsWith(wp)&&safeKey(id)&&validWorkshop(value,id,workshops.get(id));
   }
   if(!valid)bad(section+' / '+key,'donnée invalide, inconnue ou incohérente avec le catalogue');else data[section][key]=clone(value);
  }
 }
 return{ok:errors.length===0,errors,data:errors.length?null:data};
}
function plan(local,incoming,catalog={},mode='normal',choices={}){
 const lhs=validate(local,catalog,mode),rhs=validate(incoming,catalog,mode);
 if(!lhs.ok||!rhs.ok)return {ok:false,errors:[...lhs.errors.map(e=>'Local : '+e),...rhs.errors.map(e=>'Import : '+e)],conflicts:[],data:null};
 const errors=[],conflicts=[],data=clone(lhs.data);
 const choice=(section,key)=>own(choices?.[section]||{},key)?choices[section][key]:own(choices||{},key)?choices[key]:undefined;
 for(const section of ['free','card','workshops'])for(const [key,val] of Object.entries(rhs.data[section])){
  if(!own(data[section],key)){data[section][key]=clone(val);continue;}
  if(same(data[section][key],val))continue;
  if(section==='free'){conflicts.push({section,key,blocking:true,local:clone(data[section][key]),incoming:clone(val)});errors.push('Événement libre contradictoire : '+key);continue;}
  const selected=choice(section,key);
  if(selected==='incoming'){data[section][key]=clone(val);continue;}
  if(selected==='local')continue;
  conflicts.push({section,key,blocking:false,local:clone(data[section][key]),incoming:clone(val)});
 }
 const ok=errors.length===0&&conflicts.length===0;
 return{ok,errors,conflicts,data:ok?data:null};
}
const api=Object.freeze({validate,plan,keys:Object.freeze({free:FREE,card:'QPJB2_TRAINING_QCM_V19',workshops:WORK,test:TEST})});
root.QPJB2HistoryBackup=api;if(typeof module==='object'&&module.exports)module.exports=api;
})(globalThis);
