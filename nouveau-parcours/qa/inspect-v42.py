import json,pathlib,sys,collections,hashlib
P=pathlib.Path(__file__).parent
def read(p):return json.loads(pathlib.Path(p).read_text().split('=',1)[1].strip().rstrip(';'))
old=read(sys.argv[1]);new=read(P.parent/'data.js');w=json.loads((P/'v42-witnesses.json').read_text())
assert w['source_baseline_sha256']==hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
assert old['sessions']==new['sessions'][:55] and old['remediation']==new['remediation'][:221]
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
    calls=[x[1] for x in a if x[1]!='Passe']; contracts=[x for x in calls if x!='X'];assert all(value(u)<value(v) for u,v in zip(contracts,contracts[1:]))
    last=None
    for seat,bid in a:
      if bid=='Passe':continue
      if bid=='X':assert last and last[1]!='X' and (seats.index(seat)-seats.index(last[0]))%2==1
      last=seat,bid
 assert q['answer'] in q['choices'] and len(q['choices'])==len(set(q['choices']))
 if q['proof'].get('statusOnly'):
    assert set(q['choices'])==({'Contre d’appel','Contre punitif'} if q['proof'].get('counterStatus') else {'Non forcing','Forcing un tour','Auto-forcing','Forcing de manche'})
 else:
    assert all(x=='Passe' or x=='X' and q['proof'].get('competitiveContext') and next(v[0] for v in reversed(a) if v[1]!='Passe') in ('Ouest','Est') or not calls or value(x)>max(value(z) for z in calls if z!="X") for x in q['choices'])
 return a,calls
allq=[q for s in new['sessions'] for q in s['questions']]+new['remediation']
assert len(allq)==913 and len(set(q['id'] for q in allq))==913 and len(set(fp(q['hand']) for q in allq))==913
qs=[q for s in new['sessions'][55:] for q in s['questions']]+new['remediation'][221:]
assert len(qs)==76 and set(w['witnesses'])=={q['id'] for q in qs};categories=collections.Counter()
def honor(h,m):return sum(c in 'ARDV' for c in h[m])
def stop(h,j):return 'A' in h[j] or ('R' in h[j] and len(h[j])>=2) or ('D' in h[j] and len(h[j])>=3)
for q in qs:
 h=q['hand'];sh=shape(h);H=points(h);p=q['proof'];assert p['H']==H and p['shape']==list(sh)
 a,calls=legal(q);W=w['witnesses'][q['id']]['witness'];world(W,h)
 n,e,o=W['Nord'],W['Est'],W['Ouest'];nh,eh,oh=map(points,(n,e,o));ns,es,os=map(shape,(n,e,o))
 k=p['rule'];categories[k]+=1
 if k=='competitive-fit':
  assert calls==['1♣','1♠'] and sh[0]==3 and ns[0]==5 and H==8 and 9<=nh<=14 and os[3]==4
  expected='2♠'
 elif k=='takeout-select':
  assert calls==['1♥'] and sh==(4,1,4,4) and H==13 and es[1]==5 and 12<=eh<=14
  expected='X'
 elif k=='overcall-1':
  assert calls==['1♥'] and sh[0]==5 and H==11 and es[1]==5 and honor(h,0)>=2
  expected='1♠'
 elif k.startswith('overcall-answer-'):
  m=p['intervened'];en=p['enemy'];assert calls==['1'+S[en],'1'+S[m]] and ns[m]==5 and 10<=nh<=15 and honor(n,m)>=2 and os[en]==4 and 12<=oh<=20
  assert es[en]<=2 or eh<=4
  if sh[m]==3 and 7<=H<=9:expected='2'+S[m]
  elif sh[m]<=2 and H<=4 and max(sh)<=4:expected='Passe'
  else:
   assert sh[m]<=2 and sh[1-m]>=5 and H>=12 and honor(h,1-m)>=2
   expected='1♠' if m==1 else '2♥'
 elif k.startswith('double-answer-'):
  m=p['major'];assert ns==(4,4,1,4) and 12<=nh<=17 and os[2]==5 and 12<=oh<=20 and sh[m]>=4 and sh[1-m]<=3
  if p['freeAnswer']:
   assert calls==['1♦','X','2♦'] and es[2]>=3 and 6<=eh<=9
   if H<=3:assert sh[m]==4;expected='Passe'
   else:assert 8<=H<=10 and sh[m]==5;expected='2'+S[m]
  else:
   assert calls==['1♦','X'] and eh<=6
   if H<=7:expected='1'+S[m]
   else:assert 8<=H<=10;expected='2'+S[m]
 elif k.startswith('double-rebid-'):
  m=p['major'];assert calls==['1♦','X','1'+S[m]] and a[0][0]=='Est' and ns[m]==4 and ns[1-m]<=3 and 1<=nh<=6 and es[2]==5 and 12<=eh<=20
  if H<=14:assert sh[m]==4 and sh[2]==1;expected='Passe'
  elif sh[m]==4 and sh[2]==1:
   assert H==18;expected='2'+S[m]
  else:
   assert H>=18 and sh[m]<=2 and sh[1-m]>=6 and honor(h,1-m)>=2;expected='1♠' if m==1 else '2♥'
 elif k.startswith('competitive-cue-'):
  if calls==['1♦','X']:
   assert H>=12 and max(sh[:2])<=3 and not stop(h,2) and ns==(4,4,1,4) and 12<=nh<=15;expected='2♦'
  else:
   assert calls==['1♦','1♠','2♦'] and sh[0]==4 and ns[0]==5 and 10<=nh<=12 and os[2]==5 and es[2]>=3 and 6<=eh<=9
   if H<=9:assert H>=7;expected='2SA'
   else:assert 10<=H<=12;expected='3♦'
 else:raise AssertionError(k)
 assert q['answer']==expected,(q['id'],q['answer'],expected)
 assert q['origin']['seed']==2912265660
pairs=[]
for ses in new['sessions'][55:59]:
 a,b=ses['questions'][1:3]
 assert a['teaching']==b['teaching']=='guided' and a['answer']!=b['answer']
 A={(j,c) for j,ss in enumerate(a['hand']) for c in ss};B={(j,c) for j,ss in enumerate(b['hand']) for c in ss}
 d=len(A-B);delta=points(b['hand'])-points(a['hand'])
 if ses['number']>56:assert d==1 and delta==4
 pairs.append(dict(session=ses['number'],cardReplacements=d,honorPointDelta=delta,fromAnswer=a['answer'],toAnswer=b['answer']))
q1,q2=new['sessions'][59]['questions'][2:4]
w1,w2=[w['witnesses'][q['id']]['witness'] for q in (q1,q2)]
assert q1['answer']=='1♠' and q2['answer']=='Passe' and q1['proof']['linkedSequence']==q2['proof']['linkedSequence']
assert all(w1[x]==w2[y] for x,y in [('Sud','Nord'),('Nord','Sud'),('Est','Ouest'),('Ouest','Est')])
assert q1['hand']!=q2['hand']
assert all(s['questions'][0]['teaching']=='recall' for s in new['sessions'][55:59]) and all(q['teaching']=='review' for q in new['sessions'][59]['questions'])
print(json.dumps(dict(oldUnchanged=837,totalDistinct=913,newDecisions=len(qs),witnesses=76,ruleCounts=categories,guidedPairs=pairs,linked=True,newMain=56,newRemediation=20),ensure_ascii=False,indent=2))
