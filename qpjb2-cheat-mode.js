/* QPJB2: mode de recette volontaire, isolé de la progression normale.
   Ce n'est pas un mécanisme d'authentification; le site demeure statique. */
(function(){
 'use strict';
 const flag='qpjb2-test-mode-v1', marker='qpjb2-test:';
 let active=false;
 const q=new URLSearchParams(location.search);
 try{
  if(q.get('cheat')==='1')sessionStorage.setItem(flag,'1');
  else if(q.get('cheat')==='0')sessionStorage.setItem(flag,'0');
  active=sessionStorage.getItem(flag)!=='0';
 }catch(_){active=q.get('cheat')!=='0'}
 const key=k=>active?marker+k:k;
 function exit(){try{sessionStorage.setItem(flag,'0')}catch(_){}const url=new URL(location.href);url.searchParams.set('cheat','0');location.replace(url.href)}
 // Reprendre une copie du parcours courant si le professeur active le mode
 // pour la première fois. Les écrasements et réinitialisations ne concernent que la copie.
 if(active)try{
   for(const [normal,test] of [['qpjb2-preview:qpjb2-fixed-interface-v17','qpjb2-preview:'+key('qpjb2-fixed-interface-v17')],['QPJB2_TRAINING_QCM_V19',key('QPJB2_TRAINING_QCM_V19')]]){
     const existing=localStorage.getItem(normal);
     if(existing!==null&&localStorage.getItem(test)===null)localStorage.setItem(test,existing);
   }
 }catch(_){}
 function button(host,action){
  if(!active||!host)return;
  host.querySelector('#qpjb2-test-answer')?.remove();
  const b=document.createElement('button');b.id='qpjb2-test-answer';b.type='button';b.className='qpjb2-test-answer';b.textContent='Afficher la bonne réponse';
  b.addEventListener('click',()=>{if(b.disabled)return;b.disabled=true;try{const result=action();if(result&&typeof result.finally==='function')result.finally(()=>{if(b.isConnected)b.disabled=false});else if(b.isConnected)b.disabled=false}catch(err){b.disabled=false;throw err}});
  host.append(b);
  return b;
 }
 function init(){
  if(!active||document.getElementById('qpjb2-test-banner'))return;
  const style=document.createElement('style');style.textContent='#qpjb2-test-banner{box-sizing:border-box;display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:.45rem;background:#fff3d4;color:#49300d;padding:.42rem .65rem;font:600 13px/1.35 system-ui,sans-serif;text-align:center;border-bottom:1px solid #e8c982}#qpjb2-test-banner button,.qpjb2-test-answer{font:600 14px/1.3 system-ui,sans-serif;border:1px solid #916921;border-radius:6px;padding:.42rem .7rem;background:#fff7e2;color:#503607;cursor:pointer}#qpjb2-test-banner button:focus-visible,.qpjb2-test-answer:focus-visible{outline:2px solid #a17210;outline-offset:3px}.qpjb2-test-answer{display:block;margin:.65rem auto;max-width:100%;min-height:40px}.qpjb2-test-answer:disabled{opacity:.55;cursor:default}';document.head.append(style);
  const bar=document.createElement('div');bar.id='qpjb2-test-banner';const label=document.createElement('span');label.textContent='Mode test bêta · progression séparée';const b=document.createElement('button');b.type='button';b.textContent='Quitter le mode test';b.onclick=exit;bar.append(label,b);document.body.prepend(bar);
 }
 window.QPJB2Test=Object.freeze({active,key,button,exit});
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();
