import json,pathlib,sys,collections,hashlib
P=pathlib.Path(__file__).parent
def read(p):return json.loads(pathlib.Path(p).read_text().split('=',1)[1].strip().rstrip(';'))
old=read(sys.argv[1]);new=read(P.parent/'data.js');w=json.loads((P/'v43-witnesses.json').read_text())
assert w['source_baseline_sha256']==hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
assert old['sessions']==new['sessions'][:60] and old['remediation']==new['remediation'][:241]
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
assert len(allq)==989 and len(set(q['id'] for q in allq))==989 and len(set(fp(q['hand']) for q in allq))==989
qs=[q for s in new['sessions'][60:] for q in s['questions']]+new['remediation'][241:]
assert len(qs)==76 and set(w['witnesses'])=={q['id'] for q in qs};categories=collections.Counter()
def honor(h,m):return sum(c in 'ARDV' for c in h[m])
def stop(h,j):return 'A' in h[j] or ('R' in h[j] and len(h[j])>=2) or ('D' in h[j] and len(h[j])>=3)
def qual(h,m):
 return len(h[m])>=6 and honor(h,m)>=2 and bool(set(h[m])&{'A','R'}) and bool(set(h[m])&{'10','9','8'}) and sum({'A':4,'R':3,'D':2,'V':1}.get(c,0) for c in h[m])>=5
def weak(h,m):
 return len(h[m])==6 and 6<=points(h)<=10 and qual(h,m) and max(len(h[j]) for j in range(4) if j!=m)<=3 and sum({'A':4,'R':3,'D':2,'V':1}.get(c,0) for j,ss in enumerate(h) if j!=m for c in ss)<=4
for q in qs:
 h=q['hand'];sh=shape(h);H=points(h);p=q['proof'];assert p['H']==H and p['shape']==list(sh)
 a,calls=legal(q);W=w['witnesses'][q['id']]['witness'];world(W,h)
 n,e,o=W['Nord'],W['Est'],W['Ouest'];nh,eh,oh=map(points,(n,e,o));ns,es,os=map(shape,(n,e,o))
 k=p['rule'];categories[k]+=1
 if k=='opening-review':assert not calls and 15<=H<=17 and sorted(sh)==[3,3,3,4];ans='1SA'
 elif k=='double-answer-weak':
  assert calls==['1♦','X'] and H<=7 and ns==(4,4,1,4) and sh[p['major']]>=4;ans='1'+S[p['major']]
 elif k=='competitive-cue-fitcue':
  assert calls==['1♦','1♠','2♦'] and sh[0]==4 and 10<=H<=12;ans='3♦'
 elif k.startswith('weak-open-'):
  m=p['suit'];assert not calls and p['vulnerability'] in ('equal-v','equal-nv','favorable','defavorable')
  pos=p['position']
  if pos==1:assert a==[['Sud','à toi d’ouvrir']]
  elif pos==3:assert a==[['Nord','Passe'],['Est','Passe']] and all(points(x)<=11 and max(shape(x))<=4 for x in (n,e))
  else:assert pos==4 and len(a)==3 and all(points(x)<=11 and max(shape(x))<=4 for x in (n,e,o))
  if H>=12:assert sh[m]==6 and qual(h,m);ans='1'+S[m]
  elif sh[m]==7:assert 6<=H<=9 and qual(h,m);ans='3'+S[m]
  elif pos==4:assert weak(h,m);ans='Passe'
  elif weak(h,m):ans='2'+S[m]
  else:assert H<=5 and not qual(h,m) and p['vulnerability']=='defavorable';ans='Passe'
 elif k.startswith('weak-reply-'):
  m=p['suit'];assert calls==['2'+S[m]] and weak(n,m) and (eh<=6 or max(es)<=4)
  if H==15:assert sh[m]==3;ans='2SA'
  else:
   assert H<=7
   ans={1:'Passe',3:'3'+S[m],4:'4'+S[m]}[sh[m]]
 elif k.startswith('weak-rebid-'):
  m=p['suit'];assert calls==['2'+S[m],'2SA'] and weak(h,m) and nh==15 and ns[m]==3 and all(max(shape(x))<=4 or points(x)<=5 for x in (e,o))
  if H<=7:ans='3'+S[m]
  else:
   kside=p['sideHonor'];assert H>=9 and 'R' in h[kside] and sh[kside]>=2 and sum(c in ('A','R') for j,ss in enumerate(h) if j!=m for c in ss)==1
   ans='3'+S[kside]
 elif k.startswith('weak-defense-'):
  m=p['suit'];assert calls==['2'+S[m]] and weak(e,m)
  if H==17:assert sorted(sh)==[3,3,3,4] and sh[m]==4 and 'A' in h[m];ans='2SA'
  elif H>=15:assert sh[m]==1 and sorted(sh)==[1,4,4,4];ans='X'
  else:assert H<=7 and max(sh)<=4;ans='Passe'
 elif k.startswith('after-counter-'):
  assert calls==['1♣','X'] and a[-1]==['Est','X'] and p['redoubleScope'] and ns==(3,3,3,4) and es==(4,4,4,1) and 12<=nh<=14 and 12<=eh<=14
  if H>=12:assert max(sh[:2])<=3 and sh[3]<=3;ans='XX'
  else:assert 7<=H<=9 and sh[0]==4;ans='1♠'
 elif k.startswith('after-color-'):
  m=p['major'];assert ns[m]==5 and es[1-m]==5 and 12<=nh<=14 and 9<=eh<=12
  if m==1:
   assert calls==['1♥','1♠'] and sh[1]<=2 and sh[3]>=5 and H>=12 and honor(h,3)>=2;ans='2♣'
  else:
   assert calls==['1♠','2♥'] and sh[0]==3
   HLD=H+sum(max(0,3-sh[j]) for j in range(1,4))
   assert 11<=HLD<=15;ans='2SA'
 elif k.startswith('sputnik-'):
  if calls==['1♣','1♥']:
   assert ns[3]>=4 and es[1]==5 and 12<=nh<=14 and 10<=eh<=13
   if sh[0]==4:assert 8<=H<=10;ans='1♠'
   else:assert H in (9,10) and sh[:2]==(3,3) and sh[2]==4 and not stop(h,1);ans='X'
  else:
   assert calls==['1♥','1♠'] and sh==(3,2,4,4) and H==11 and stop(h,0) and ns[1]==5 and es[0]==5;ans='X'
 elif k=='free-status':
  assert calls==['1♥','1♠','2♣'] and a[0]==['Sud','1♥'] and a[1]==['Ouest','1♠'] and a[2]==['Nord','2♣'] and p['statusOnly']
  assert sh[1]==5 and ns[3]>=5 and nh==12 and os[0]==5;ans='Forcing un tour'
 else:raise AssertionError(k)
 assert q['answer']==ans,(q['id'],ans,q['answer'])
 assert q['origin']['seed']==2912266165
pairs=[]
for ses in new['sessions'][60:64]:
 a,b=ses['questions'][1:3];assert a['answer']!=b['answer'] and a['teaching']==b['teaching']=='guided'
 A={(j,c) for j,ss in enumerate(a['hand']) for c in ss};B={(j,c) for j,ss in enumerate(b['hand']) for c in ss}
 d=len(A-B);delta=points(b['hand'])-points(a['hand'])
 if ses['number']==61:assert d==1 and delta==4
 if ses['number']==64:assert d==1 and delta==0
 pairs.append(dict(session=ses['number'],cardReplacements=d,honorPointDelta=delta,fromAnswer=a['answer'],toAnswer=b['answer']))
assert all(s['questions'][0]['teaching']=='recall' for s in new['sessions'][60:64]) and all(q['teaching']=='review' for q in new['sessions'][64]['questions'])
print(json.dumps(dict(oldUnchanged=913,totalDistinct=989,newDecisions=len(qs),witnesses=76,ruleCounts=categories,guidedPairs=pairs,newMain=56,newRemediation=20),ensure_ascii=False,indent=2))
