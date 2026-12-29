import json,pathlib,sys,collections,hashlib
P=pathlib.Path(__file__).parent
def read(p):return json.loads(pathlib.Path(p).read_text().split('=',1)[1].strip().rstrip(';'))
old=read(sys.argv[1]);new=read(P.parent/'data.js');w=json.loads((P/'v44-witnesses.json').read_text())
assert w['source_baseline_sha256']==hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
assert old['sessions']==new['sessions'][:65] and old['remediation']==new['remediation'][:261]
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
    assert set(q['choices'])==({'Contre d’appel','Contre punitif'} if q['proof'].get('counterStatus') else {'Non forcing','Forcing un tour','Auto-forcing','Forcing de manche'})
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
assert len(allq)==1070 and len(set(q['id'] for q in allq))==1070 and len(set(fp(q['hand']) for q in allq))==1070
qs=[q for s in new['sessions'][65:] for q in s['questions']]+new['remediation'][261:]
assert len(qs)==81 and set(w['witnesses'])=={q['id'] for q in qs};categories=collections.Counter()
def honor(h,m):return sum(c in 'ARDV' for c in h[m])
def stop(h,j):return 'A' in h[j] or ('R' in h[j] and len(h[j])>=2) or ('D' in h[j] and len(h[j])>=3)
def qual(h,m):
 return honor(h,m)>=2 and bool(set(h[m])&{'A','R'}) and bool(set(h[m])&{'10','9','8'})
def weak(h,m):return len(h[m])==6 and 6<=points(h)<=10 and qual(h,m) and sum({'A':4,'R':3,'D':2,'V':1}.get(c,0) for c in h[m])>=5
def hld(h,m):return points(h)+sum(max(0,3-len(h[j])) for j in range(4) if j!=m)+max(0,len(h[m])-3)*2
def tally(vul,n):
 return (100,300,500,800,1100)[n-1] if not vul else (200,500,800,1100,1400)[n-1]
for q in qs:
 h=q['hand'];sh=shape(h);H=points(h);p=q['proof'];assert p['H']==H and p['shape']==list(sh)
 a,calls=legal(q);W=w['witnesses'][q['id']]['witness'];world(W,h)
 n,e,o=W['Nord'],W['Est'],W['Ouest'];nh,eh,oh=map(points,(n,e,o));ns,es,os=map(shape,(n,e,o))
 k=p['rule'];categories[k]+=1
 if k=='opening-review':assert not calls and 15<=H<=17 and sorted(sh)==[3,3,3,4];ans='1SA'
 elif k=='recall-sa':assert calls==['1SA'] and H==9 and sorted(sh)==[3,3,3,4] and 15<=nh<=17;ans='2SA'
 elif k=='stayman-response':assert calls==['1SA'] and H==10 and sh[0]==4 and 15<=nh<=17;ans='2♣'
 elif k=='texas-response':assert calls==['1SA'] and sh[0]==5 and H==7 and 15<=nh<=17;ans='2♥'
 elif k=='limit-fit':assert calls==['1♠'] and sh[0]==3 and hld(h,0)==11 and ns[0]==5;ans='2SA'
 elif k=='quant-response':assert calls==['1SA'] and H==17 and sorted(sh)==[3,3,3,4] and max(sh[:2])<=3;ans='4SA'
 elif k=='overcall-nt':
  m=p['enemy'];assert calls==['1'+S[m]] and H==17 and stop(h,m) and sorted(sh)==[3,3,3,4];ans='1SA'
 elif k=='overcall-1':assert calls==['1♥'] and sh[0]==5 and H==11 and es[1]==5 and qual(h,0);ans='1♠'
 elif k=='takeout-select':assert calls==['1♥'] and sh==(4,1,4,4) and H==13;ans='X'
 elif k in ('double-answer-jump','double-answer-freecall'):
  m=p['major'];assert ns==(4,4,1,4) and sh[m]>=4 and 8<=H<=10 and calls[:2]==['1♦','X']
  if k.endswith('freecall'):assert calls[-1]=='2♦' and sh[m]==5
  else:assert calls==['1♦','X'] and sh[m]==4
  ans='2'+S[m]
 elif k=='double-rebid-min':assert calls==['1♦','X','1♠'] and H==13 and sh==(4,4,1,4) and ns[0]==4 and nh<=7;ans='Passe'
 elif k=='weak-open-weak':assert not calls and weak(h,p['suit']);ans='2'+S[p['suit']]
 elif k=='after-counter-xx':assert calls==['1♣','X'] and H==12 and p['redoubleScope'];ans='XX'
 elif k=='sputnik-general':assert calls==['1♥','1♠'] and sh==(3,2,4,4) and H==11 and stop(h,0);ans='X'
 elif k=='weak-defense-nt':assert calls==['2♥'] and H==17 and stop(h,1) and weak(e,1);ans='2SA'
 elif k=='after-color-fit':assert calls==['1♠','2♥'] and sh[0]==3 and 11<=hld(h,0)<=15;ans='2SA'
 elif k=='penalty-select':assert calls==['1SA','2♣'] and H==11 and p['vulnerability']=='favorable';ans='X'
 elif k.startswith('balancing-'):
  m=p['enemy'];opener=e if p['direct'] else o
  assert calls==[('2' if p['weakBid'] else '1')+S[m]]
  if p['direct']:assert a[0][0]=='Est' and len(a)==1
  else:
   assert a==[['Ouest',calls[0]],['Nord','Passe'],['Est','Passe']]
   if p['weakBid']:
    assert weak(o,m) and (len(e[m])<=2 or eh<=2) and (max(ns)<=4 or nh<=6)
   else:assert len(o[m])==5 and (nh<=7 or max(ns)<=4) and (es[m]<=2 or eh<=2 or es[m]==3 and eh<=4)
  if k=='balancing-nt':
   assert stop(h,m) and sorted(sh)==[3,3,3,4] and sh[m]==4
   if p['direct']:assert H in (11,12);ans='Passe'
   elif p['weakBid']:assert H==15;ans='2SA'
   else:assert H in (11,12,18,19);ans='1SA' if H<=13 else '2SA'
  elif k=='balancing-x':assert H in (10,11) and sorted(sh)==[1,4,4,4] and sh[m]==1 and not p['direct'];ans='X'
  elif k=='balancing-suit':assert H in (7,8) and sh[0]==5 and honor(h,0)>=2 and m!=0 and p['vulnerability']=='favorable';ans='1♠'
  else:assert H<=6 and max(sh)<=4;ans='Passe'
 elif k in ('competitive-cue-mixed','competitive-cue-fitcue'):
  assert calls==['1♦','1♠','2♦'] and sh[0]==4 and ns[0]==5
  ans='2SA' if H<=9 else '3♦'
  assert 7<=H<=12
 elif k.startswith('fit-comp-'):
  if calls==['1♦','1♠','2♦']:
   assert sh[0]==4 and ns[0]==5 and H<=5 and p['vulnerability']=='favorable';ans='3♠'
  else:
   assert calls==['1♠','2♥'] and sh[0]==ns[0]==5 and sh[1]==1 and H<=6 and p['vulnerability']=='favorable';ans='4♠'
 elif k=='score-choice':
  assert calls==['1♠','2♦','4♠'] and sh[2]==4 and ns[2]==6 and es[0]==4 and os[0]==5
  v=p['vulnerability'];nv=v in ('defavorable','equal-v');ev=v in ('favorable','equal-v')
  d=p['enemyDown'];sac=p['sacrificeDown'];assert 0<=d<=2 and 1<=sac<=4
  p0=-(620 if ev else 420) if d==0 else d*(100 if ev else 50)
  x=-(790 if ev else 590) if d==0 else tally(ev,d)
  s=-tally(nv,sac)
  scores={'Passe':p0,'X':x,'5♦':s};assert p['scores']==scores and sorted(scores.values())[-1]>sorted(scores.values())[-2]
  assert 'Hypothèse' in q['prompt'] and 'Contre punitif' in q['prompt'] and '5♦ contré' in q['prompt'];ans=max(scores,key=scores.get)
 elif k.startswith('linked4-'):
  step=p['step'];f=p['family'];assert q['kind']=='sequenceComp' and p['linkedSequence'] in 'ABC'
  if f=='mixed':
   ans=['1♦','1♠','2♦','2SA'][step-1]
   if step==1:assert sh[2]==5 and max(sh[:2])<=4 and 12<=H<=17
   elif step==2:assert sh[0]==5 and honor(h,0)>=2 and 10<=H<=13
   elif step==3:assert sh[2]==4 and 6<=H<=9 and ns[2]==5
   else:assert sh[0]==4 and H==8 and ns[0]==5
  elif f=='takeout':
   ans=['1♥','X','2♥','2♠'][step-1]
   if step==1:assert sh[1]==6 and 12<=H<=15
   elif step==2:assert sh==(4,1,4,4) and 12<=H<=14
   elif step==3:assert sh[1]==3 and 6<=H<=9 and ns[1]==6
   else:assert sh[0]==5 and H==9 and ns[0]==4
  else:
   ans=['2♥','2SA','Passe','3SA'][step-1]
   if step==1:assert weak(h,1)
   elif step==2:assert H==17 and stop(h,1) and sorted(sh) in ([3,3,3,4],[2,3,4,4])
   elif step==3:assert H<=7 and sh[1]<=2
   else:assert H==9 and max(sh[:2])<=3 and nh==17
 else:raise AssertionError(k)
 assert q['answer']==ans,(q['id'],ans,q['answer'])
 assert q['origin']['seed']==2912266670
# Verify all 12 linked prompts and each physical rotation independently.
seats=['Sud','Ouest','Nord','Est'];les=new['sessions'][68]['questions']
assert len(les)==12
for group in [les[i:i+4] for i in (0,4,8)]:
 ref=w['witnesses'][group[0]['id']]['witness']
 for j,q in enumerate(group):
  assert q['proof']['step']==j+1
  ww=w['witnesses'][q['id']]['witness']
  assert all(ww[seats[i]]==ref[seats[(i+j)%4]] for i in range(4))
  assert q['auction']==(['Sud : à toi d’ouvrir'] if j==0 else [seats[(i-j)%4]+' : '+group[i]['answer'] for i in range(j)])
diag=new['sessions'][69]['questions'];assert len(diag)==16 and collections.Counter(q['proof']['level3Area'] for q in diag)=={'natural':6,'competitive':10}
pairs=[]
for ses in new['sessions'][65:68]:
 a,b=ses['questions'][1:3];assert a['answer']!=b['answer'] and a['teaching']==b['teaching']=='guided'
 A={(j,c) for j,ss in enumerate(a['hand']) for c in ss};B={(j,c) for j,ss in enumerate(b['hand']) for c in ss}
 d=len(A-B);delta=points(b['hand'])-points(a['hand']);assert d==1 and delta=={66:0,67:4,68:0}[ses['number']]
 pairs.append(dict(session=ses['number'],cardReplacements=d,honorPointDelta=delta,fromAnswer=a['answer'],toAnswer=b['answer']))
print(json.dumps(dict(oldUnchanged=989,totalDistinct=1070,newDecisions=len(qs),witnesses=81,ruleCounts=categories,guidedPairs=pairs,linkedDeals=3,linkedCalls=12,diagnostic={'natural':6,'competitive':10},newMain=61,newRemediation=20),ensure_ascii=False,indent=2))
