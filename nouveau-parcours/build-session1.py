import json, random, pathlib
p=pathlib.Path('data.js');base=json.loads(p.read_text().split('=',1)[1].rstrip('\n;'))
allq=[q for s in base['sessions'] for q in s['questions']]+base['remediation']
seen={tuple(tuple(s) for s in q['hand']) for q in allq}
r=random.Random(30122652)
ranks=['A','R','D','V','10','9','8','7','6','5','4','3','2']; points={'A':4,'R':3,'D':2,'V':1}
choices=['Passe','1♣','1♦','1♥','1♠','1SA','2SA']
def make(id,shape,h,answer,explain,teaching=None):
 for _ in range(100000):
  hand=[sorted(r.sample(ranks,n),key=ranks.index) for n in shape]
  if sum(points.get(c,0) for suit in hand for c in suit)!=h:continue
  fp=tuple(tuple(s) for s in hand)
  if fp in seen:continue
  seen.add(fp);break
 else:raise AssertionError(id)
 opts=choices[:];r.shuffle(opts)
 q={'id':id,'kind':'first','prompt':'Sud doit-il ouvrir ? Quelle est son enchère ?','choices':opts,'answer':answer,'explain':explain,'hand':hand,'auction':['Sud : à toi d’ouvrir'],'proof':{'type':'opening','seat':1,'H':h,'shape':shape},'origin':{'method':'construction indépendante, tirage et contraintes originales','seed':30122652}}
 if teaching:q['teaching']=teaching
 return q
specs=[
 (2,[3,3,2,5],13,'1♣','13 H, pas de majeure cinquième et pas assez de points pour 1SA. Les Trèfles sont la couleur la plus longue : 1♣.'),
 (4,[3,3,4,3],16,'1SA','16 H et une distribution régulière 4–3–3–3, sans majeure cinquième : 1SA.'),
 (5,[3,2,5,3],13,'1♦','13 H, pas de majeure cinquième. Les Carreaux sont la couleur la plus longue : 1♦.'),
 (8,[4,2,3,4],12,'1♣','12 H, 4 Piques mais pas 5, et 4 Trèfles contre 3 Carreaux : 1♣.'),
 (9,[3,4,3,3],20,'2SA','20 H et une main régulière 4–3–3–3 sans majeure cinquième : 2SA.'),
 (10,[4,1,5,3],14,'1♦','14 H, seulement 4 Piques et 5 Carreaux : 1♦.'),
]
new={str(i):make(f'ORIG-CALL-V52-E01-{i:02d}',s,h,a,e) for i,s,h,a,e in specs}
# Keep four original questions exactly, with no changed answer or identity.
order=['ORIG-CALL-V3-E01-01',new['2']['id'],'ORIG-CALL-V3-E01-07',new['4']['id'],new['5']['id'],'ORIG-CALL-V3-E01-08','ORIG-CALL-V3-E01-05',new['8']['id'],new['9']['id'],new['10']['id']]
rem_specs=[
 ([4,3,3,3],10,'Passe','10 H réguliers, sans longue ni force d’ouverture naturelle : Passe.'),
 ([3,5,2,3],13,'1♥','13 H et 5 Cœurs : 1♥.'),
 ([5,3,3,2],12,'1♠','12 H et 5 Piques : 1♠.'),
 ([2,4,3,4],13,'1♣','13 H, ni majeure cinquième ni ouverture à Sans-Atout. 4 Trèfles contre 3 Carreaux : 1♣.'),
 ([2,3,5,3],14,'1♦','14 H, 5 Carreaux et aucune majeure cinquième : 1♦.'),
 ([4,3,3,3],15,'1SA','15 H réguliers, sans majeure cinquième : 1SA.'),
 ([4,3,2,4],21,'2SA','21 H et une distribution régulière 4–4–3–2 : 2SA.')
]
rem=[make(f'ORIG-CALL-V52-E96-{i:02d}',s,h,a,e,'remediation') for i,(s,h,a,e) in enumerate(rem_specs,1)]
new_obj={'order':order,'questions':list(new.values()),'remediation':rem}
s="""/* V5.2 : première séance diversifiée. Les anciennes questions restent lisibles
   pour les reprises et historiques déjà enregistrés ; les nouvelles séances
   utilisent uniquement la sélection équilibrée. data.js d'origine est intact. */
(()=>{'use strict';
const d=window.QPJB2_ORIGINAL_B1,patch=PATCH;
const original=d.sessions[0].questions,oldRem=d.remediation.filter(q=>q.kind==='first'),byID=new Map([...original,...patch.questions].map(q=>[q.id,q]));
d.legacySession1={ids:original.map(q=>q.id),questions:original.filter(q=>!patch.order.includes(q.id)),remediation:oldRem};
d.sessions[0]={...d.sessions[0],goal:'Distinguer Passe et les ouvertures naturelles : majeure, mineure, Sans-Atout.',questions:patch.order.map(id=>byID.get(id))};
d.remediation=[...d.remediation.filter(q=>q.kind!=='first'),...patch.remediation];
})();
""".replace('PATCH',json.dumps(new_obj,ensure_ascii=False,separators=(',',':')))
pathlib.Path('session1-v52.js').write_text(s)
for q in new_obj['questions']+rem: print(q['id'],q['answer'],q['proof']['H'],q['hand'])
