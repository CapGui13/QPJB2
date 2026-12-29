import json,pathlib,sys,collections,hashlib
P=pathlib.Path(__file__).parent
def read(p):return json.loads(pathlib.Path(p).read_text().split('=',1)[1].strip().rstrip(';'))
old=read(sys.argv[1]);new=read(P.parent/'data.js');w=json.loads((P/'v49-witnesses.json').read_text())
assert w['source_baseline_sha256']==hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
assert old['sessions']==new['sessions'][:90] and old['remediation']==new['remediation'][:361]
R={'A','R','D','V','10','9','8','7','6','5','4','3','2'}; deck={(j,r) for j in range(4) for r in R}; S=['♠','♥','♦','♣']
def points(h):return sum({'A':4,'R':3,'D':2,'V':1}.get(c,0) for ss in h for c in ss)
def shape(h):return tuple(map(len,h))
def fp(h):return tuple(tuple(sorted(s)) for s in h)
def value(a):return int(a[0])*5+['♣','♦','♥','♠','SA'].index(a[1:])
def world(W,h):
 assert W['Sud']==h
 cc=collections.Counter((j,c) for x in W.values() for j,s in enumerate(x) for c in s)
 assert len(W)==4 and all(sum(shape(x))==13 for x in W.values()) and cc==collections.Counter(deck) and sum(points(x) for x in W.values())==40
def legal(q):
 a=[x.split(' : ') for x in q['auction']]; seats=['Sud','Ouest','Nord','Est']; seatno=[seats.index(x[0]) for x in a]
 if a==[['Sud','à toi d’ouvrir']]:calls=[]
 else:
    assert all((v-u)%4==1 for u,v in zip(seatno,seatno[1:])) and seatno[-1]==3
    calls=[x[1] for x in a if x[1]!='Passe']; contracts=[x for x in calls if x not in ('X','XX')];assert all(value(u)<value(v) for u,v in zip(contracts,contracts[1:]))
    last=None
    for seat,bid in a:
      if bid=='Passe':continue
      if bid=='X':assert last and last[1]!='X' and (seats.index(seat)-seats.index(last[0]))%2==1
      last=seat,bid
 assert q['answer'] in q['choices'] and len(q['choices'])==len(set(q['choices']))
 if q['proof'].get('statusOnly'):
    assert set(q['choices'])==({'Passe forcing','Passe non forcing','Accord à préciser'} if q['proof'].get('passStatus') else {'Arrêt présent','Arrêt absent'} if q['proof'].get('stopperStatus') else {'Contre d’appel','Contre punitif'} if q['proof'].get('counterStatus') else {'Non forcing','Forcing un tour','Auto-forcing','Forcing de manche'})
 else:
    last=next((v for v in reversed(a) if v[1]!='Passe'),None)
    lastContract=next((v for v in reversed(a) if v[1] not in ('Passe','X','XX','à toi d’ouvrir')),None)
    def option(x):
      if x=='Passe':return True
      if x=='X':return bool(pq.get('competitiveContext') and last and last[0] in ('Ouest','Est') and last[1] not in ('Passe','X','XX','à toi d’ouvrir'))
      if x=='XX':return bool(pq.get('redoubleScope') and last and last[0] in ('Ouest','Est') and last[1]=='X' and lastContract and lastContract[0] in ('Sud','Nord'))
      return not calls or value(x)>max(value(z) for z in calls if z not in ('X','XX'))
    pq=q['proof'];assert all(option(x) for x in q['choices']),(q['id'],q['choices'])

 return a,calls
allq=[q for s in new['sessions'] for q in s['questions']]+new['remediation']
assert len(allq)==1457 and len(set(q['id'] for q in allq))==1457 and len(set(fp(q['hand']) for q in allq))==1457
qs=[q for s in new['sessions'][90:] for q in s['questions']]+new['remediation'][361:]
assert len(qs)==83 and set(w['witnesses'])=={q['id'] for q in qs};categories=collections.Counter()
def keys(h,m):return sum('A' in s for s in h)+('R' in h[m])
def code(h,m):
 k=keys(h,m);return '5♣' if k in (0,3) else '5♦' if k in (1,4) else '5♠' if 'D' in h[m] else '5♥'
def ctl(h,j):return len(h[j])<=1 or bool(set(h[j])&set('AR'))
def held(h,j):return 'A' in h[j] or ('R' in h[j] and len(h[j])>=2) or ('D' in h[j] and len(h[j])>=3)
def qual(h,j):return len(set(h[j])&set('ARDV'))>=2 and bool(set(h[j])&set('AR'))
pairs={}
for q in qs:
 a,calls=legal(q);p=q['proof'];k=p['rule'];categories[k]+=1;h=q['hand'];W=w['witnesses'][q['id']]['witness'];world(W,h);n=W['Nord'];H=points(h);nh=points(n);sh=shape(h);ns=shape(n)
 assert p['H']==H and tuple(p['shape'])==sh
 assert q['origin']['seed']==2912269195 and q['id'].startswith('ORIG-CALL-V49-')
 if k.startswith('bw-follow-'):
  m=p['major'];assert p['contractContext'] and m==0 and sh[m]+ns[m]>=8 and H+nh>=27
  assert all(ctl(h,j) or ctl(n,j) for j in range(1,4)),(q['id'],'control')
  if calls==['4SA','5♦']:
   assert keys(h,m)==3 and keys(n,m)==1 and 'D' not in h[m]
   ans='5♥'
  elif calls==['4SA','5♦','5♥']:
   assert keys(h,m)==1 and keys(n,m)==3 and 'D' not in n[m]
   ans='5♠' if 'D' not in h[m] else next(('6'+S[j] for j in (3,2,1) if 'R' in h[j]),'6♠')
  elif calls==['4SA','5♥']:
   assert keys(h,m)==3 and keys(n,m)==2 and 'D' in h[m] and 'D' not in n[m]
   ans='5SA';assert 'Grand chelem' in q['prompt']
  else:
   assert calls==['4SA','5♠','5SA'] and keys(h,m)==2 and keys(n,m)==3 and 'D' in h[m]
   ans=next(('6'+S[j] for j in (3,2,1) if 'R' in h[j]),'6♠')
 elif k=='bw-finish':
  assert p['contractContext'] and calls==['4SA',code(n,0)] and sh[0]+ns[0]>=8 and H+nh>=27
  ans='5♠' if keys(h,0)+keys(n,0)<=3 else '6♠'
 elif k=='bw-response':
  assert p['contractContext'] and calls==['4SA'] and sh[p['major']]+ns[p['major']]>=8
  ans=code(h,p['major'])
 elif k.startswith('grand-quant-') or k.startswith('quant-'):
  # SA is opening natural, no fit or prior transfer. Hand regular without four-card major.
  assert sorted(sh)==[3,3,3,4] and max(sh[:2])<=3 and max(ns[:2])<=3 and sorted(ns) in ([3,3,3,4],[2,3,4,4],[2,3,3,5])
  level=int(calls[0][0]);assert calls[0]==str(level)+'SA'
  if len(calls)==1:
   assert nh in (range(15,18) if level==1 else range(20,22))
   totalmin=H+(15 if level==1 else 20);totalmax=H+(17 if level==1 else 21)
   ans='5SA' if totalmin>=33 and totalmax>=37 and totalmin<37 else '6SA' if totalmin>=33 else '4SA' if totalmax>=33 else '3SA'
  else:
   assert a[0][0]=='Sud' and H in (range(15,18) if level==1 else range(20,22))
   ans=('7SA' if H+nh>=37 else '6SA') if calls[-1]=='5SA' else ('6SA' if H+nh>=33 else 'Passe')
 elif k.startswith('pass-judgment-'):
  assert calls==['1♦','1♠','2♥','3♠','4♥','4♠'] and sh[2]==5 and sh[1]==4 and ns[1]==5 and nh>=12 and len(W['Ouest'][0])>=5 and len(W['Est'][0])>=4
  assert p.get('passStatus') and p.get('statusOnly') and p['competitiveContext']
  ans='Passe forcing' if q['prompt'].startswith('Accord annoncé : en attaque') else 'Passe non forcing' if q['prompt'].startswith('Accord annoncé : Passe est naturel') else 'Accord à préciser'
  assert 'accord' in q['explain'].lower()
 elif k=='score-choice':
  vul=p['vulnerability'];ed=p['enemyDown'];d=p['sacrificeDown'];nsV=vul in ('equal-v','defavorable');eoV=vul in ('equal-v','favorable')
  def pen(v,d):
   if not d:return 790 if v else 590
   return -((200+300*(d-1)) if v else (100+200*min(d-1,2)+300*max(0,d-3)))
  scores={'Passe':(100 if eoV else 50)*ed if ed else -(620 if eoV else 420),'X':-pen(eoV,ed),'5♦':pen(nsV,d)}
  assert scores==p['scores'];ans=max(scores,key=scores.get);assert sorted(scores.values())[-1]>sorted(scores.values())[-2]
 elif k.startswith('linked-'):
  fam=p['family'];step=p['step'];tag=p['linkedSequence'];pairs.setdefault(tag,[]).append((q,W));assert p['linkedSequence']
  if fam=='ntopen':ans='1SA' if step==1 else '2SA';assert (15<=H<=17 if step==1 else 8<=H<=9)
  elif fam=='majorfit':ans='1♠' if step==1 else '2♠';assert sh[0]==(5 if step==1 else 3)
  elif fam=='ntrebid':ans='1SA' if step==1 else '2SA';assert H==(13 if step==1 else 11)
  elif fam=='strongrebid':ans='2SA' if step==1 else '3SA';assert H==(18 if step==1 else 8)
  elif fam=='economic':ans='2♣' if step==1 else '2♥';assert (sh[1],sh[3])==((5,4) if step==1 else (2,3))
  else:raise AssertionError(fam)
 elif k.startswith('forcing-status-'):
  ans={'nf':'Non forcing','auto':'Auto-forcing','one':'Forcing un tour'}[k.split('-')[-1]]
  assert p['statusOnly']
 elif k=='strain-texas':
  m=p['major'];ans='4'+S[m] if sh[m]==3 else 'Passe';assert ns[m]==5 and H in range(15,18)
 elif k.startswith('ra-'):
  enemy=p['enemy'];assert len(W['Est'][enemy])==6
  if k=='ra-impossible':
   assert sh[enemy]==1 and max(sh[:2])==4 and not held(h,enemy);ans={2:'3♣',1:'3♦',0:'3♥'}[enemy]
  elif k=='ra-stopask':assert enemy==1 and not held(h,enemy);ans='3♠'
  else:assert k=='ra-strongtx' and sh[0]>=5 and enemy==1;ans='3♥'
 elif k=='ctl-stop':
  assert calls==['1♠','3♠','4♦'] and not ctl(n,3) and not ctl(h,3);ans='4♠'
 elif k=='spl-short':
  m=p['major'];j=sh.index(1);assert sh[m]==4 and j!=m and ns[m]==5 and h[j][0] not in 'ARDV';ans='3♠' if m==1 and j==0 else '4'+S[j]
 elif k.startswith('opening'):
  ans='1SA' if H==16 else '1♠';assert H==16 and max(sh[:2])<=4 or H==13 and sh[0]==5
 else:raise AssertionError((k,q['id']))
 assert ans==q['answer'],(q['id'],k,ans,q['answer'])
 assert w['witnesses'][q['id']]['hand_fingerprint']=='|'.join(' '.join(ss) for ss in h)
for tag,ls in pairs.items():
 if tag.startswith('R'):assert len(ls)==1 and ls[0][0]['proof']['standalone'];continue
 assert len(ls)==2
 (a,wa),(b,wb)=ls
 assert a['proof']['step']==1 and b['proof']['step']==2 and wa['Sud']==wb['Nord'] and wa['Nord']==wb['Sud'] and wa['Est']==wb['Ouest'] and wa['Ouest']==wb['Est']
a,b=new['sessions'][93]['questions'][-2:];ca=lambda q:{(j,c) for j,ss in enumerate(q['hand']) for c in ss}
assert len(ca(a)-ca(b))==len(ca(b)-ca(a))==1 and points(b['hand'])-points(a['hand'])==2 and a['answer']=='3SA' and b['answer']=='4SA'
area=collections.Counter(q['proof']['finalArea'] for q in new['sessions'][94]['questions'])
assert set(area)=={'base','natural','competitive','conventions','slam'}
print(json.dumps(dict(oldUnchanged=1374,totalDistinct=1457,newDecisions=len(qs),witnesses=83,ruleCounts=categories,newMain=63,newRemediation=20,pairs=5,oneCardContrast=True,bilan=area),ensure_ascii=False,indent=2))
