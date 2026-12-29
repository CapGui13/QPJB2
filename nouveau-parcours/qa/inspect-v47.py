import json,pathlib,sys,collections,hashlib
P=pathlib.Path(__file__).parent
def read(p):return json.loads(pathlib.Path(p).read_text().split('=',1)[1].strip().rstrip(';'))
old=read(sys.argv[1]);new=read(P.parent/'data.js');w=json.loads((P/'v47-witnesses.json').read_text())
assert w['source_baseline_sha256']==hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
assert old['sessions']==new['sessions'][:80] and old['remediation']==new['remediation'][:321]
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
assert len(allq)==1298 and len(set(q['id'] for q in allq))==1298 and len(set(fp(q['hand']) for q in allq))==1298
qs=[q for s in new['sessions'][80:] for q in s['questions']]+new['remediation'][321:]
assert len(qs)==76 and set(w['witnesses'])=={q['id'] for q in qs};categories=collections.Counter()
# Recompute role and convention from auction, independently of generator mode.
def qual(h,j):return len(set(h[j])&set('ARDV'))>=2 and bool(set(h[j])&set('AR'))
def regular(s):return sorted(s) in ([2,3,3,5],[2,3,4,4],[3,3,3,4]) and max(s[:2])<=4
def stop(h,j):return 'A' in h[j] or ('R' in h[j] and len(h[j])>=2) or ('D' in h[j] and len(h[j])>=3)
def classify(h):
 sh=shape(h);H=points(h)
 if H<=4 and max(sh)<=4:return 'Passe'
 if sh[2]==sh[3]==5 and qual(h,2) and qual(h,3):return '2SA'
 if min(sh[:2])>=4 and max(sh[:2])>=5 and qual(h,0) and qual(h,1):return '2♣'
 if max(sh[:2])==6 and max(sh[2:])<=3 and qual(h,0 if sh[0]==6 else 1):return '2♦'
 if max(sh[:2])==5 and max(sh[2:])>=4:
  m=0 if sh[0]==5 else 1;mm=2 if sh[2]>=sh[3] else 3
  assert qual(h,m) and qual(h,mm)
  return '2'+S[m]
 if max(sh[:2])==4 and max(sh[2:])>=5 and qual(h,0 if sh[0]==4 else 1) and qual(h,2 if sh[2]>=sh[3] else 3):return 'X'
 raise AssertionError(('unclassified',h))
for q in qs:
 h=q['hand'];sh=shape(h);H=points(h);p=q['proof'];assert p['H']==H and p['shape']==list(sh)
 a,calls=legal(q);W=w['witnesses'][q['id']]['witness'];world(W,h)
 n,e,o=W['Nord'],W['Est'],W['Ouest'];ns,es,os=map(shape,(n,e,o));nh,eh,oh=map(points,(n,e,o))
 k=p['rule'];categories[k]+=1
 if k=='ml-direct':
  assert a[0]==['Est','1SA'] and 15<=eh<=17 and regular(es) and p['vulnerability']=='favorable'
  ans=classify(h)
  assert ans=='Passe' or 10<=H<=11 and min(sh)==1
 elif k=='ml-reply':
  assert a[:2]==[['Ouest','1SA'],['Nord',calls[1]]] and 15<=oh<=17 and regular(os) and classify(n)==calls[1] and eh<=7
  c=calls[1]
  if c=='2♣':
   assert H<=6;ans='2♦' if sh[0]==sh[1] else '2'+S[0 if sh[0]>sh[1] else 1]
  elif c=='2♦':
   assert H<=7;ans='2♠' if sh[1]>=4 and sh[0]<=2 else '2♥'
  elif c=='X':
   assert H<=6;ans='2♦' if min(sh[:2])>=4 else '2♣'
  else:
   m=S.index(c[1:]);assert c in ('2♥','2♠')
   if H>=12:assert sh[m]==3;ans='2SA'
   else:assert H<=6 and sh[m]==1 and min(sh[2:])>=4;ans='3♣'
 elif k.startswith('sa-'):
  assert a[0]==['Nord','1SA'] and regular(ns) and 15<=nh<=17 and a[1][0]=='Est'
  en=S.index(calls[1][1:]);assert es[en]==6 and qual(e,en) and 8<=eh<=11
  if p.get('stopperStatus'):
   ans='Arrêt présent' if stop(h,en) else 'Arrêt absent'
  elif H>=10:
   assert max(sh[:2])<=3 and regular(sh) and stop(h,en);ans='3SA'
  else:
   longs=[j for j in range(en) if sh[j]>=5]
   ans='2'+S[longs[0]] if longs else 'Passe'
   assert H<=6 if longs else H<=3
 elif k.startswith('rub-'):
  opener=a[0][0]=='Sud'
  if opener:
   assert calls[0]=='1SA' and 15<=H<=17 and regular(sh)
   en=S.index(calls[1][1:]);assert a[1][0]=='Ouest' and os[en]==6 and qual(o,en) and 8<=oh<=12 and eh<=9 and es[en]<=2
   tr=calls[2];m={'2SA':3,'3♣':2,'3♦':1,'3♥':0}[tr];assert m>en and ns[m]==6 and nh<=6
   ans='3'+S[m]
  else:
   assert a[0]==['Nord','1SA'] and regular(ns) and 15<=nh<=17
   en=S.index(calls[1][1:]);assert a[1][0]=='Est' and es[en]==6 and qual(e,en) and 8<=eh<=11
   m=next(j for j in range(4) if sh[j]==6);assert m>en and H<=6
   tr={3:'2SA',2:'3♣',1:'3♦',0:'3♥'}[m]
   if len(calls)==2:ans=tr
   else:
    assert calls[2:]==[tr,'3'+S[m]] and oh<=9
    ans='Passe'
 else:raise AssertionError(k)
 assert ans==q['answer'],(q['id'],calls,ans,q['answer'])
 assert w['witnesses'][q['id']]['hand_fingerprint']=='|'.join(' '.join(ss) for ss in h)
 assert q['origin']['seed']==2912268185 and q['id'].startswith('ORIG-CALL-V47-')
pair=new['sessions'][82]['questions'][:2]
a,b=pair;assert points(b['hand'])-points(a['hand'])==3 and shape(a['hand'])==shape(b['hand']) and a['answer']=='Arrêt absent' and b['answer']=='Arrêt présent'
ca=lambda q:{(j,c) for j,ss in enumerate(q['hand']) for c in ss}
assert len(ca(a)-ca(b))==len(ca(b)-ca(a))==1
assert all(len(new['sessions'][i]['questions'])==11 for i in range(80,84)) and len(new['sessions'][84]['questions'])==12
print(json.dumps(dict(oldUnchanged=1222,totalDistinct=1298,newDecisions=len(qs),witnesses=76,ruleCounts=categories,newMain=56,newRemediation=20,guidedPair={'forceDelta':3,'replacedCards':1,'sameShape':True}),ensure_ascii=False,indent=2))
