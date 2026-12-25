/* Intentional spaced recall: pointers only, never a second question bank. */
window.QPJB2SpacedReview=[{"id":"r03","before":17,"title":"Premiers réflexes et lecture de la défense","items":["F67-C02","F71-C03","F74-L04"]},{"id":"r06","before":27,"title":"Communications, affranchissement et troisième main","items":["F67-C07","F73-AF01","F74-M02"]},{"id":"r09","before":40,"title":"Impasse, rentrées et entame","items":["F68-C14","F73-CO02","F74-EN02"]},{"id":"r11","before":50,"title":"Coupes, atouts et signal de parité","items":["F71-C08","F73-AT04","F74-SI04"]},{"id":"r13","before":60,"title":"Levées de tête, plan et préférence","items":["F73-T03","F73-PL01","F74-PR02"]},{"id":"r14","before":71,"title":"Règle du pli, arrêts et décompte","items":["F67-C03","F73-AF03","F74-L03"]},{"id":"r16","before":85,"title":"Levées sûres, déblocage et seconde main","items":["F67-C08","F73-CO01","F74-M03"]},{"id":"r17","before":94,"title":"Choisir sa rentrée, compter les atouts, entamer","items":["F68-C12","F73-AT03","F74-EN01"]},{"id":"r19","before":111,"title":"Plan, compte d’atouts et refus","items":["F71-C05","F73-PL03","F74-SI02"]},{"id":"r20","before":119,"title":"Plan de jeu, levées de tête et défense de chute","items":["F71-C09","F73-T01","F74-PL01"]}];
/* A series is done only when the current run has all three valid events. Previous practice cannot mark recall complete. */
window.QPJB2SpacedReviewProgress=function(row){
 try{
 const view=JSON.parse(localStorage.getItem(QPJB2Test.key('qpjb2-fundamental-view-v67:review:'+row.id))||'null');
 if(typeof view?.run!=='string'||!view.run)return {done:0,correct:0};
 const prefix=QPJB2Test.key('qpjb2-fundamental-event-v67:'),bank=new Map(QPJB2Fundamentals.items.map(q=>[q.id,q])),ev=new Map();
 for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(!k?.startsWith(prefix))continue;const e=JSON.parse(localStorage.getItem(k)),q=bank.get(e?.id);if(!q||e.review!==row.id||e.reviewRun!==view.run||!row.items.includes(e.id)||!Number.isInteger(e.pick)||e.pick<0||e.pick>=q.options.length||typeof e.recalled!=='boolean'||typeof e.beta!=='boolean'||e.correct!==(e.pick===q.answerIndex)||!Number.isFinite(Date.parse(e.at)))continue;ev.set(e.id,e)}
 return {done:ev.size,correct:[...ev.values()].filter(e=>e.correct&&!e.recalled&&!e.beta).length};
 }catch(_){return {done:0,correct:0}}
};
