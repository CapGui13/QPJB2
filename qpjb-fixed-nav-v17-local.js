(() => {
 document.title='QPJB — Parcours guidé V17 (aperçu local)';
 const importButton=document.getElementById('fixed-import');
 if(importButton)importButton.textContent='Importer un fichier de progression (JSON)';
 document.getElementById('qpjb-build-identification')?.remove();
 const intro=document.querySelector('#parcours-card > p');
 if(intro)intro.textContent='100 séances et 20 révisions générales. Une révision personnalisée est proposée à partir de cinq cartes en erreur.';
 const p=new URLSearchParams(location.search);
 const href=legacy=>{const u=new URL('quizz.html',location.href);if(p.get('embedded')==='1')u.searchParams.set('embedded','1');if(legacy)u.searchParams.set('legacy','1');return u.href;};
 // Embedded navigation must not add joint session-history entries ahead of the parent route.
 const replaceEmbedded=a=>{if(p.get('embedded')==='1')a.addEventListener('click',e=>{if(e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;e.preventDefault();const url=new URL(a.href);parent.postMessage({type:'qpjb-quizz-loading-free',legacy:url.searchParams.get('legacy')==='1'},location.origin);location.replace(a.href);});};
 const nav=document.querySelector('.qpjb-quiz-nav');
 const back=document.getElementById('qpjb-quiz-return');
 if(back){
   // Dans l'iframe, le gestionnaire existant ferme le quiz vers l'accueil.
   // Hors iframe, le lien doit rejoindre cette même destination.
   back.href=new URL('./',location.href).href;
   back.textContent='← Accueil QPJB';
 }
 if(nav){const a=document.createElement('a');a.id='qpjb-v55-free-return';a.href=href(false);a.textContent='Quiz libre';replaceEmbedded(a);a.className='qpjb-quiz-back';nav.append(a);}
 const box=document.getElementById('fixed-migration-note');

})();
