"""Independent audit: no import of generation code, recompute promises and seating."""
import json,re,pathlib,sys,collections,hashlib
P=pathlib.Path(__file__).parent
def read(p):return json.loads(pathlib.Path(p).read_text().split('=',1)[1].strip().rstrip(';'))
old=read(sys.argv[1]); new=read(P.parent/'data.js')
w=json.loads((P/'v34-witnesses.json').read_text())
assert w['source_baseline_sha256']==hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
assert old['sessions']==new['sessions'][:15] and old['remediation']==new['remediation'][:56]
allq=[q for s in new['sessions'] for q in s['questions']]+new['remediation']
def fp(h):return tuple(tuple(sorted(s)) for s in h)
assert len(allq)==292 and len(set(q['id'] for q in allq))==292 and len(set(fp(q['hand']) for q in allq))==292
R=set('ARDV'.strip())|{'10','9','8','7','6','5','4','3','2'}; deck={(j,r) for j in range(4) for r in R}
def points(h):return sum({'A':4,'R':3,'D':2,'V':1}.get(c,0) for ss in h for c in ss)
def shape(h):return tuple(map(len,h))
def balance(h):return sorted(shape(h)) in ([2,3,3,5],[2,3,4,4],[3,3,3,4]) and max(shape(h)[:2])<=4
def value(a):return int(a[0])*5+['♣','♦','♥','♠','SA'].index(a[1:])
def response(h):
  s=shape(h)
  return '2SA' if s[0]==s[1]==4 else '2♠' if s[0]==4 else '2♥' if s[1]==4 else '2♦'
def valid_pass(x):return (points(x)<=10 and max(shape(x))<=5) or (points(x)<=13 and max(shape(x))<=4)
qs=[q for s in new['sessions'][15:] for q in s['questions']]+new['remediation'][56:]
assert len(qs)==76 and set(w['witnesses'])=={q['id'] for q in qs}
categories=collections.Counter()
for q in qs:
  h=q['hand']; sh=shape(h);H=points(h);p=q['proof'];assert p['H']==H and p['shape']==list(sh)
  a=[x.split(' : ') for x in q['auction']]
  seats=['Sud','Ouest','Nord','Est']; seatno=[seats.index(x[0]) for x in a]
  assert all((v-u)%4==1 for u,v in zip(seatno,seatno[1:])) and seatno[-1]==3
  calls=[x[1] for x in a if x[1]!='Passe']; assert all(value(u)<value(v) for u,v in zip(calls,calls[1:]))
  assert q['answer'] in q['choices'] and len(q['choices'])==len(set(q['choices'])) and all(x=='Passe' or value(x)>value(calls[-1]) for x in q['choices'])
  W=w['witnesses'][q['id']]['witness']; assert W['Sud']==h
  cc=collections.Counter((j,c) for x in W.values() for j,s in enumerate(x) for c in s)
  assert len(W)==4 and all(sum(shape(x))==13 for x in W.values()) and cc==collections.Counter(deck) and sum(points(x) for x in W.values())==40
  n=W['Nord']; nh=points(n); ns=shape(n); assert valid_pass(W['Est']) and valid_pass(W['Ouest'])
  k=p['rule'];categories[k]+=1
  if k in ('stayman-response','stayman-suite','texas-response','texas-pass','recall-sa'):
    assert a[0]==['Nord','1SA'] and balance(n) and 15<=nh<=17
  if k in ('stayman-opener','texas-opener'):
    assert a[0]==['Sud','1SA'] and balance(h) and 15<=H<=17
  if k=='forcing-response':
    m=0 if calls[0]=='1♠' else 1;assert ns[m]==5 and 12<=nh<=14 and sh[m]<=2 and (m==0 or sh[0]<4)
    if H in range(6,9):expected='1SA'
    else:
      assert 12<=H<=14 and max(sh)==5
      m2=sh.index(5);assert m2!=m
      expected='2'+['♠','♥','♦','♣'][m2]
  elif k=='forcing-opener':
    assert calls==['1♠','2♣'] and sh[0]==6 and sh[3]<=2 and max(sh[1:3])<4 and ns[3]==5 and ns[0]==2 and 12<=nh<=13
    expected='2♠'
  elif k=='stayman-response':
    assert balance(h) and H in range(8,14)
    expected='2♣' if max(sh[:2])==4 else '2SA' if H<=9 else '3SA'
  elif k=='stayman-opener':
    assert calls==['1SA','2♣'] and max(ns[:2])==4 and 8<=nh<=12
    expected=response(h)
  elif k=='stayman-suite':
    assert calls[:2]==['1SA','2♣'] and calls[2]==response(n) and balance(h) and max(sh[:2])==4
    fits=[j for j in range(2) if sh[j]==ns[j]==4];assert len(fits)<=1
    expected=(('3' if H<=9 else '4')+['♠','♥'][fits[0]]) if fits else ('2SA' if H<=9 else '3SA')
  elif k=='texas-response':
    assert calls==['1SA'] and max(sh[:2])>=5 and min(sh[:2])<4
    expected='2♥' if sh[0]>=5 else '2♦'
  elif k=='texas-opener':
    m=0 if calls[1]=='2♥' else 1;assert calls[1] in ('2♥','2♦') and sh[m]==3 and ns[m]==6 and 15<=H<=16
    expected='2♠' if m==0 else '2♥'
  elif k=='texas-pass':
    m=0 if calls[1]=='2♥' else 1;assert calls[2]==('2♠' if m==0 else '2♥') and ns[m]==3 and sh[m]==6 and H<=4
    expected='Passe'
  elif k=='recall-sa':
    assert max(sh[:2])<=3 and balance(h);expected='Passe' if H<=7 else '2SA' if H<=9 else '3SA'
  else:raise AssertionError(k)
  assert q['answer']==expected,(q['id'],q['answer'],expected)
  assert q['origin']['seed']==2912261620
# Four pairs have stable physical/strength features, with only relevant
# changes: one honour; one small moved; one small replaced + response; two small moved.
out=[]
for s in new['sessions'][15:19]:
  a,b=s['questions'][1:3]; assert a['teaching']==b['teaching']=='guided'
  A={(j,c) for j,ss in enumerate(a['hand']) for c in ss};B={(j,c) for j,ss in enumerate(b['hand']) for c in ss}
  assert a['answer']!=b['answer']
  diff=len(A-B); dh=points(b['hand'])-points(a['hand'])
  assert (diff,dh)=={16:(1,4),17:(1,0),18:(1,0),19:(2,0)}[s['number']]
  out.append(dict(session=s['number'],cardReplacements=diff,honorPointDelta=dh,fromAnswer=a['answer'],toAnswer=b['answer']))
assert all(s['questions'][0]['teaching']=='recall' for s in new['sessions'][15:19]);assert all(q['teaching']=='review' for q in new['sessions'][19]['questions'])
print(json.dumps(dict(oldUnchanged=216,totalDistinct=292,newDecisions=len(qs),witnesses=76,ruleCounts=categories,guidedPairs=out,newMain=56,newRemediation=20),ensure_ascii=False,indent=2))
