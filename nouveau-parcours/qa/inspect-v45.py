import json,pathlib,sys,collections,hashlib
P=pathlib.Path(__file__).parent
def read(p):return json.loads(pathlib.Path(p).read_text().split('=',1)[1].strip().rstrip(';'))
old=read(sys.argv[1]);new=read(P.parent/'data.js');w=json.loads((P/'v45-witnesses.json').read_text())
assert w['source_baseline_sha256']==hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
assert old['sessions']==new['sessions'][:70] and old['remediation']==new['remediation'][:281]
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
assert len(allq)==1146 and len(set(q['id'] for q in allq))==1146 and len(set(fp(q['hand']) for q in allq))==1146
qs=[q for s in new['sessions'][70:] for q in s['questions']]+new['remediation'][281:]
assert len(qs)==76 and set(w['witnesses'])=={q['id'] for q in qs};categories=collections.Counter()
# Infer actual role and convention from auction; recompute H and holdings.
def stop(h,j):return 'A' in h[j] or ('R' in h[j] and len(h[j])>=2) or ('D' in h[j] and len(h[j])>=3)
def regular(s):return sorted(s) in ([2,3,4,4],[3,3,3,4])
def mn(s):return 2 if s[2]>=s[3] else 3
for q in qs:
 h=q['hand'];sh=shape(h);H=points(h);p=q['proof'];assert p['H']==H and p['shape']==list(sh)
 a,calls=legal(q);W=w['witnesses'][q['id']]['witness'];world(W,h)
 n=W['Nord'];ns=shape(n);nh=points(n);assert all(points(W[x])<=13 for x in ('Est','Ouest'))
 opener=(a[0][0]=='Sud')
 oo=h if opener else n;rr=n if opener else h
 os,rs=shape(oo),shape(rr);oh,rh=points(oo),points(rr)
 m=S.index(calls[1][1:]);o=S.index(calls[0][1:]);k=p['rule'];categories[k]+=1
 assert rs[m]==(4 if k=='natural-contrast' else 5) and rh>=7 and all(x=='Passe' for seat,x in a if seat in ('Est','Ouest'))
 if calls[2] in ('1SA','2SA'):
  assert regular(os) and os[m] in (2,3) and os[1-m]<=3 and mn(os)==o
  if k=='natural-contrast':
   assert not opener and rh==8 and rs[m]==4 and sorted(rs)==[3,3,3,4]
   assert (12<=oh<=14 if calls[2]=='1SA' else 18<=oh<=19)
   ans='Passe' if calls[2]=='1SA' else '3SA'
  elif calls[2]=='1SA':
   assert 12<=oh<=14 and rh>=10 and k.startswith('roudi-')
   if opener:
    assert calls[3]=='2♣' and H in (12,14)
    ans='2♦' if sh[m]==2 else '2♥' if H==12 else '2♠'
   else:ans='2♣'
  else:
   assert 18<=oh<=19 and k.startswith('cb-')
   relay='3'+S[5-o]
   if opener:
    assert calls[3]==relay
    ans='3'+S[m] if sh[m]==3 else '3SA'
   else:ans=relay
 elif calls[2]=='2'+S[o]:
  assert k.startswith('third-') and o>=2 and m==0 and os[o]==6 and 12<=oh<=14 and rh>=12
  ask=2 if o==3 else 1;free=1 if o==3 else 3;assert not stop(rr,free)
  if opener:
   assert calls[3]=='2'+S[ask]
   ans='2♠' if sh[0]==3 else '2SA' if stop(h,free) else '3'+S[o]
  else:ans='2'+S[ask]
 else:
  assert k.startswith('fourth-') and rh>=12 and 12<=oh<=14 and not stop(rr,2)
  assert (calls[:3]==['1♣','1♥','1♠'] and os[3]>=5 and os[0]==4) or (calls[:3]==['1♥','1♠','2♣'] and os[1]>=5 and os[3]==4)
  if opener:
   assert calls[3]=='2♦'
   ans='2'+S[m] if sh[m]==3 else '2SA' if stop(h,2) else '3♣' if o==3 else '2♥'
  else:ans='2♦'
 assert ans==q['answer'],(q['id'],calls,ans,q['answer'])
 assert w['witnesses'][q['id']]['hand_fingerprint']=='|'.join(' '.join(ss) for ss in h)
 assert q['origin']['seed']==2912267175 and q['id'].startswith('ORIG-CALL-V45-')
pair=new['sessions'][70]['questions'][1:3]
a,b=pair;assert points(b['hand'])-points(a['hand'])==2 and shape(a['hand'])==shape(b['hand']) and a['answer']=='2♥' and b['answer']=='2♠'
ca=lambda q:{(j,c) for j,ss in enumerate(q['hand']) for c in ss}
assert len(ca(a)-ca(b))==len(ca(b)-ca(a))==1
assert all(len(new['sessions'][i]['questions'])==11 for i in range(70,74)) and len(new['sessions'][74]['questions'])==12
print(json.dumps(dict(oldUnchanged=1070,totalDistinct=1146,newDecisions=len(qs),witnesses=76,ruleCounts=categories,newMain=56,newRemediation=20,guidedPair={'forceDelta':2,'replacedCards':1,'sameShape':True}),ensure_ascii=False,indent=2))
