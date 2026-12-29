import json,pathlib,sys,collections,hashlib
P=pathlib.Path(__file__).parent
def read(p):return json.loads(pathlib.Path(p).read_text().split('=',1)[1].strip().rstrip(';'))
old=read(sys.argv[1]);new=read(P.parent/'data.js');w=json.loads((P/'v48-witnesses.json').read_text())
assert w['source_baseline_sha256']==hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
assert old['sessions']==new['sessions'][:85] and old['remediation']==new['remediation'][:341]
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
    assert set(q['choices'])==({'Arrêt présent','Arrêt absent'} if q['proof'].get('stopperStatus') else {'Contre d’appel','Contre punitif'} if q['proof'].get('counterStatus') else {'Non forcing','Forcing un tour','Auto-forcing','Forcing de manche'})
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
assert len(allq)==1374 and len(set(q['id'] for q in allq))==1374 and len(set(fp(q['hand']) for q in allq))==1374
qs=[q for s in new['sessions'][85:] for q in s['questions']]+new['remediation'][341:]
assert len(qs)==76 and set(w['witnesses'])=={q['id'] for q in qs};categories=collections.Counter()
# Recompute role, fit, strength, controls and convention from auction.
def qual(h,j):return len(set(h[j])&set('ARDV'))>=2 and bool(set(h[j])&set('AR'))
def regular(s):return sorted(s) in ([2,3,3,5],[2,3,4,4],[3,3,3,4]) and max(s[:2])<=4
def stop(h,j):return 'A' in h[j] or ('R' in h[j] and len(h[j])>=2) or ('D' in h[j] and len(h[j])>=3)
def ctrl(h,j):return len(h[j])<=1 or bool(set(h[j])&set('AR'))
def hld(h,m):return points(h)+sum(max(0,3-len(h[j])) for j in range(4) if j!=m)+max(0,len(h[m])-3)*2
def keys(h,m):return sum('A' in ss for ss in h)+('R' in h[m])
def code(h,m):
 k=keys(h,m)
 return '5♣' if k in (0,3) else '5♦' if k in (1,4) else '5♠' if 'D' in h[m] else '5♥'
for q in qs:
 h=q['hand'];sh=shape(h);H=points(h);p=q['proof'];assert p['H']==H and p['shape']==list(sh)
 a,calls=legal(q);W=w['witnesses'][q['id']]['witness'];world(W,h)
 n,e,o=W['Nord'],W['Est'],W['Ouest'];ns,es,os=map(shape,(n,e,o));nh,eh,oh=map(points,(n,e,o))
 k=p['rule'];categories[k]+=1
 if k.startswith('ra-'):
  en=S.index(calls[1][1:])
  if a[0][0]=='Sud':
   assert 15<=H<=17 and regular(sh) and os[en]==6 and qual(o,en) and a[1][0]=='Ouest' and 8<=oh<=11
   ask={3:'2SA',2:'3♣',1:'3♦',0:'3♥'}[en];assert calls[2]==ask and ns[en]==1 and nh>=10 and not stop(n,en)
   majors=[j for j in (0,1) if j!=en and sh[j]==4]
   if majors:ans='3'+S[majors[0]]
   else:assert stop(h,en);ans='3SA'
  else:
   assert 15<=nh<=17 and regular(ns) and es[en]==6 and qual(e,en) and H>=11 and 8<=eh<=11
   if sh[en]==1 and any(sh[j]>=4 for j in (0,1) if j!=en):
    assert not stop(h,en)
    ans={3:'2SA',2:'3♣',1:'3♦',0:'3♥'}[en]
   elif en==1 and sh[0]>=5:ans='3♥'
   elif stop(h,en):assert max(sh[:2])<=3;ans='3SA'
   else:assert en==1 and max(sh[:2])<=3;ans='3♠'
 elif k.startswith('ctl-'):
  m=S.index(calls[0][1:]);s=S[m];assert calls[:2]==['1'+s,'3'+s]
  side=[j for j in (3,2,1,0) if j!=m]
  if a[0][0]=='Sud':
   assert sh[m]==5 and ns[m]==4 and 11<=hld(n,m)<=12 and H==18
   j=next(j for j in side if ctrl(h,j));ans='4'+S[j]
   assert any(not ctrl(h,j) for j in side),('ambiguous Blackwood',q['id'])
  else:
   assert m==0 and sh[m]==4 and 11<=hld(h,m)<=12 and 17<=nh<=19 and ns[m]==5
   if calls[2]=='4♣':
    assert ctrl(n,3)
    ans='4♦' if ctrl(h,2) else '4♥' if ctrl(h,1) else '4♠'
    assert not (ctrl(h,2) and ctrl(h,1)),('ambiguous Blackwood',q['id'])
   else:
    assert calls[2]=='4♦' and not ctrl(n,3) and ctrl(n,2) and not ctrl(h,3)
    ans='4♠'
 elif k.startswith('spl-'):
  m=S.index(calls[0][1:]);assert ns[m]==5 and 12<=nh<=14
  if sh[m]<=2:
   assert sh[3]==5 and qual(h,3) and H>=12;ans='2♣'
  else:
   assert sh[m]==4 and 13<=hld(h,m)<=15 and min(sh)==1
   j=sh.index(1);assert j!=m and h[j][0] not in 'ARDV'
   ans='3♠' if m==1 and j==0 else '4'+S[j]
 else:
  assert k.startswith('bw-') and p['contractContext'];m=p['major']
  assert sh[m]+ns[m]>=8 and min(sh)>0 and min(ns)>0 and nh+H>=27
  assert all(ctrl(h,j) or ctrl(n,j) for j in range(4) if j!=m)
  if a[0][0]=='Nord':
   assert calls==['4SA'];ans=code(h,m)
  else:
   assert calls==['4SA',code(n,m)]
   allowed=[0,3] if calls[-1]=='5♣' else [1,4] if calls[-1]=='5♦' else [2]
   possible=[x for x in allowed if x+keys(h,m)<=5]
   assert possible==[keys(n,m)]
   total=keys(h,m)+possible[0]
   ans='5'+S[m] if total<=3 else '6'+S[m]
   if total>=4:assert 'D' in h[m] or calls[-1]=='5♠'
 assert ans==q['answer'],(q['id'],calls,ans,q['answer'])
 assert w['witnesses'][q['id']]['hand_fingerprint']=='|'.join(' '.join(ss) for ss in h)
 assert q['origin']['seed']==2912268690 and q['id'].startswith('ORIG-CALL-V48-')
pair=new['sessions'][88]['questions'][1:3]
a,b=pair;assert points(b['hand'])-points(a['hand'])==2 and shape(a['hand'])==shape(b['hand']) and a['answer']=='5♥' and b['answer']=='5♠' and keys(a['hand'],0)==keys(b['hand'],0)==2
ca=lambda q:{(j,c) for j,ss in enumerate(q['hand']) for c in ss}
assert len(ca(a)-ca(b))==len(ca(b)-ca(a))==1
assert all(len(new['sessions'][i]['questions'])==11 for i in range(85,89)) and len(new['sessions'][89]['questions'])==12
print(json.dumps(dict(oldUnchanged=1298,totalDistinct=1374,newDecisions=len(qs),witnesses=76,ruleCounts=categories,newMain=56,newRemediation=20,guidedPair={'forceDelta':2,'replacedCards':1,'sameShape':True,'sameKeys':2}),ensure_ascii=False,indent=2))
