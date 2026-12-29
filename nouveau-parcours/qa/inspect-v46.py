import json,pathlib,sys,collections,hashlib
P=pathlib.Path(__file__).parent
def read(p):return json.loads(pathlib.Path(p).read_text().split('=',1)[1].strip().rstrip(';'))
old=read(sys.argv[1]);new=read(P.parent/'data.js');w=json.loads((P/'v46-witnesses.json').read_text())
assert w['source_baseline_sha256']==hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
assert old['sessions']==new['sessions'][:75] and old['remediation']==new['remediation'][:301]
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
assert len(allq)==1222 and len(set(q['id'] for q in allq))==1222 and len(set(fp(q['hand']) for q in allq))==1222
qs=[q for s in new['sessions'][75:] for q in s['questions']]+new['remediation'][301:]
assert len(qs)==76 and set(w['witnesses'])=={q['id'] for q in qs};categories=collections.Counter()
# Infer decision independently from public auction, cards, and rules.
def qual(h,j):return len(set(h[j])&set('ARDV'))>=2 and bool(set(h[j])&set('AR'))
def hld(h,m):return points(h)+sum(max(0,3-len(h[j])) for j in range(4) if j!=m)+max(0,len(h[m])-3)*2
def regular(s):return sorted(s) in ([2,3,3,5],[2,3,4,4],[3,3,3,4])
for q in qs:
 h=q['hand'];sh=shape(h);H=points(h);p=q['proof'];assert p['H']==H and p['shape']==list(sh)
 a,calls=legal(q);W=w['witnesses'][q['id']]['witness'];world(W,h)
 n,e,o=W['Nord'],W['Est'],W['Ouest'];ns,es=shape(n),shape(e);nh=points(n)
 k=p['rule'];categories[k]+=1
 if k.startswith('drury-'):
   m=S.index(calls[0][1:]);s=S[m];assert calls[0]=='1'+s and ns[m]==5 and 12<=nh<=14
   if a[0]==['Nord','1'+s]:
    assert k=='drury-natural' and H>=12 and sh[3]==5 and sh[m]<=2 and qual(h,3);ans='2♣'
   else:
    assert ['Sud','Passe'] in a and H<=11 and points(o)<=11 and points(e)<=11 and (a[0][0]=='Sud' and p['position']==3 or a[0][0]=='Est' and p['position']==4)
    if calls[-1]=='2♦':
     assert calls==['1'+s,'2♣','2♦'] and hld(h,m)>=11 and sh[m] in (3,4)
     ans=('2' if sh[m]==3 else '3')+s
    elif hld(h,m)<11:
     assert sh[m]==3;ans='2'+s
    elif sh[m]==4 and min(sh)==1:ans='2SA'
    else:
     assert sh[m]>=3 and (sh[m]==3 or min(sh)>=2) and hld(h,m)>=11;ans='2♣'
 elif k.startswith('cross-'):
   lvl=int(calls[0][0]);assert calls[0]==str(lvl)+'SA'
   ntpts=range(15,18) if lvl==1 else range(20,22);ask=str(lvl+1)+'♣';neg=str(lvl+1)+'♦'
   if a[0][0]=='Sud':
    assert H in ntpts and regular(sh) and max(sh[:2])<=3 and calls[:3]==[str(lvl)+'SA',ask,neg]
    m=1-S.index(calls[3][1:]);assert ns[m]==5 and ns[1-m]==4 and nh>= (10 if lvl==1 else 6)
    ans='4'+S[m] if sh[m]==3 else '3SA'
    assert sh[m] in (2,3)
   else:
    assert nh in ntpts and regular(ns) and max(ns[:2])<=4
    if sh[0]==sh[1]==5:
     assert len(calls)==1 and (8<=H<=12 if lvl==1 else 5<=H<=8);ans='4♦'
    else:
     assert sorted(sh[:2])==[4,5] and H>= (10 if lvl==1 else 6)
     m=0 if sh[0]==5 else 1
     if len(calls)==1:ans=ask
     else:
      assert calls==[str(lvl)+'SA',ask,neg] and max(ns[:2])<=3;ans='3'+S[1-m]
 elif k.startswith('mt-'):
   assert calls[0]=='1SA'
   if a[0][0]=='Sud':
    assert 15<=H<=17 and regular(sh) and max(sh[:2])<=4 and len(calls)==2
    m=3 if calls[1]=='2♠' else 2
    assert ns[m]>=6 and nh<=6
    ans='3♦' if m==2 else '2SA' if sh[3]>=3 and bool(set(h[3])&set('ARD')) else '3♣'
    if m==3 and ans=='3♣':assert sh[3]==2 and not set(h[3])&set('ARD')
   else:
    assert 15<=nh<=17 and regular(ns) and max(ns[:2])<=4 and H<=6 and max(sh[:2])<=3
    m=2 if sh[2]>=6 else 3;assert sh[m]>=6
    if len(calls)==1:ans='3♣' if m==2 else '2♠'
    elif calls[-1]=='2SA':
     assert calls[1]=='2♠' and m==3 and ns[3]>=3 and set(n[3])&set('ARD');ans='3♣'
    else:
     assert calls[-1]=='3'+S[m]
     if m==3:assert ns[3]==2 and not set(n[3])&set('ARD')
     ans='Passe'
 else:
   assert k.startswith('michael-') and a[0][0]=='Est' and p['vulnerability']=='favorable' and 12<=points(e)<=14
   en=S.index(calls[0][1:]);assert es[en]>= (5 if en<2 else 4)
   long={j for j in range(4) if sh[j]>=5}
   assert en not in long and all(qual(h,j) for j in long) and 10<=H<=11
   if len(long)==1:ans='1'+S[next(iter(long))]
   elif en>=2:
    assert len(long)==2
    remain=sorted(set(range(4))-{en},reverse=True)
    assert long in ({0,1},set(remain[:2]))
    ans='2♦' if long=={0,1} else '2SA'
   else:
    assert len(long)==2;ans='2SA' if long=={2,3} else '2'+S[en] if 3 in long else '3♣'
 assert ans==q['answer'],(q['id'],calls,ans,q['answer'])
 assert w['witnesses'][q['id']]['hand_fingerprint']=='|'.join(' '.join(ss) for ss in h)
 assert q['origin']['seed']==2912267680 and q['id'].startswith('ORIG-CALL-V46-')
pair=new['sessions'][75]['questions'][:2]
a,b=pair;assert points(b['hand'])-points(a['hand'])==3 and shape(a['hand'])==shape(b['hand']) and a['answer']=='2♠' and b['answer']=='2♣'
ca=lambda q:{(j,c) for j,ss in enumerate(q['hand']) for c in ss}
assert len(ca(a)-ca(b))==len(ca(b)-ca(a))==1
assert all(len(new['sessions'][i]['questions'])==11 for i in range(75,79)) and len(new['sessions'][79]['questions'])==12
print(json.dumps(dict(oldUnchanged=1146,totalDistinct=1222,newDecisions=len(qs),witnesses=76,ruleCounts=categories,newMain=56,newRemediation=20,guidedPair={'forceDelta':3,'replacedCards':1,'sameShape':True}),ensure_ascii=False,indent=2))
