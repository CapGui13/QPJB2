"""Separate recomputation of all new decisions, exact historical delta, and 52-card witnesses."""
import json,re,pathlib,sys,collections,hashlib
P=pathlib.Path(__file__).parent
def read(p):return json.loads(pathlib.Path(p).read_text().split('=',1)[1].strip().rstrip(';'))
old=read(sys.argv[1]);new=read(P.parent/'data.js')
w=json.loads((P/'v35-witnesses.json').read_text());fix=json.loads((P/'v35-corrigendum.json').read_text())
assert w['source_baseline_sha256']==hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
prior=[q for s in old['sessions'] for q in s['questions']]+old['remediation']
current=[q for s in new['sessions'][:20] for q in s['questions']]+new['remediation'][:76]
assert [q['id'] for q in prior]==[q['id'] for q in current]
assert {a['id'] for a,b in zip(prior,current) if a!=b}==set(fix)=={'ORIG-CALL-V34-E18-08','ORIG-CALL-V34-E18-09','ORIG-CALL-V34-E20-09','ORIG-CALL-V34-E99-14'}
assert all(a['hand']==b['hand'] and a['origin']==b['origin'] for a,b in zip(prior,current))
R={'A','R','D','V','10','9','8','7','6','5','4','3','2'}; deck={(j,r) for j in range(4) for r in R}
def points(h):return sum({'A':4,'R':3,'D':2,'V':1}.get(c,0) for ss in h for c in ss)
def shape(h):return tuple(map(len,h))
def balance(h):return sorted(shape(h)) in ([2,3,3,5],[2,3,4,4],[3,3,3,4]) and max(shape(h)[:2])<=4
def fp(h):return tuple(tuple(sorted(s)) for s in h)
def value(a):return int(a[0])*5+['♣','♦','♥','♠','SA'].index(a[1:])
def response(h):
 s=shape(h);return '2SA' if s[0]==s[1]==4 else '2♠' if s[0]==4 else '2♥' if s[1]==4 else '2♦'
def valid_pass(x):return (points(x)<=10 and max(shape(x))<=5) or (points(x)<=13 and max(shape(x))<=4)
def world(W,h):
 assert W['Sud']==h
 cc=collections.Counter((j,c) for x in W.values() for j,s in enumerate(x) for c in s)
 assert len(W)==4 and all(sum(shape(x))==13 for x in W.values()) and cc==collections.Counter(deck) and sum(points(x) for x in W.values())==40
def legal(q):
 a=[x.split(' : ') for x in q['auction']]; seats=['Sud','Ouest','Nord','Est']; seatno=[seats.index(x[0]) for x in a]
 if a==[['Sud','à toi d’ouvrir']]:calls=[]
 else:
    assert all((v-u)%4==1 for u,v in zip(seatno,seatno[1:])) and seatno[-1]==3
    calls=[x[1] for x in a if x[1]!='Passe']; assert all(value(u)<value(v) for u,v in zip(calls,calls[1:]))
 assert q['answer'] in q['choices'] and len(q['choices'])==len(set(q['choices'])) and all(x=='Passe' or not calls or value(x)>value(calls[-1]) for x in q['choices'])
 return a,calls
for id,cor in fix.items():
 q=next(x for x in current if x['id']==id);b=next(x for x in prior if x['id']==id);assert cor['before']==b and cor['after']==q
 world(cor['witness'],q['hand']);a,calls=legal(q);n=cor['witness']['Nord'];assert balance(n) and 15<=points(n)<=17 and calls[-1]==response(n)
 if id.endswith('18-09'):assert q['answer']=='3♠' and calls[-1]=='2♠' and shape(q['hand'])[0]==4 and points(q['hand'])==8
 else:
    assert calls[-1]=='2SA' and shape(q['hand'])[1]==4
    assert q['answer']==('3♣' if points(q['hand']) in (8,9) else '4♣')
allq=[q for s in new['sessions'] for q in s['questions']]+new['remediation']
assert len(allq)==372 and len(set(q['id'] for q in allq))==372 and len(set(fp(q['hand']) for q in allq))==372
qs=[q for s in new['sessions'][20:] for q in s['questions']]+new['remediation'][76:]
assert len(qs)==80 and set(w['witnesses'])=={q['id'] for q in qs}
categories=collections.Counter()
for q in qs:
 h=q['hand'];sh=shape(h);H=points(h);p=q['proof'];assert p['H']==H and p['shape']==list(sh)
 a,calls=legal(q);W=w['witnesses'][q['id']]['witness'];world(W,h)
 n=W['Nord'];nh=points(n);ns=shape(n);k=p['rule'];categories[k]+=1
 if k in ('stayman-response','stayman-suite','texas-response','texas-pass','recall-sa','texas-suite'):
    assert a[0]==['Nord','1SA'] and balance(n) and 15<=nh<=17 and valid_pass(W['Est']) and valid_pass(W['Ouest'])
 elif k in ('stayman2-response','texas2-response'):assert a[0]==['Nord','2SA'] and balance(n) and nh in (20,21)
 elif k in ('stayman2-opener','texas2-opener'):assert a[0]==['Sud','2SA'] and balance(h) and H in (20,21)
 if k=='texas-suite':
    m=0 if calls[1]=='2♥' else 1;L=sh[m];assert calls[2]==('2♠' if m==0 else '2♥') and L in (5,6)
    if H<=4:expected='Passe'
    elif L==5:
      assert balance(h) is False and sorted(sh)==[2,3,3,5] and H in (8,11,12)
      expected='2SA' if H==8 else '3SA'
    else:
      assert H>=11 or H==7 and sorted(sh)==[2,2,3,6]
      expected=('3' if H==7 else '4')+['♠','♥'][m]
 elif k=='stayman2-response':
    assert balance(h) and H>=5
    expected='3♣' if max(sh[:2])==4 else '3SA'
 elif k=='stayman2-opener':
    assert calls==['2SA','3♣'] and max(ns[:2])==4 and 5<=nh<=8
    expected='3'+response(h)[1:]
 elif k=='texas2-response':
    assert max(sh[:2])>=5 and min(sh[:2])<=3
    expected='3♥' if sh[0]>=5 else '3♦'
 elif k=='texas2-opener':
    m=0 if calls[1]=='3♥' else 1;assert ns[m]==5 and 5<=nh<=8 and sh[m] in (2,3,4)
    expected='3'+['♠','♥'][m] if sh[m]>=3 else '3SA'
 elif k=='intervention-natural':
    assert a[0][0]=='Est';em=['♠','♥','♦','♣'].index(calls[0][1:]);m=sh.index(5);assert m<em and m<2
    E=W['Est'];ep=points(E);es=shape(E)
    assert 12<=ep<=14 and (es[em]==5 if em<2 else es[em]==4 and max(es[:2])<=3)
    if H>=9:
      assert sum(r in 'ARDV' for r in h[m])>=2 and any(r in h[m] for r in ('A','R'))
      expected='1'+['♠','♥'][m]
    else:
      assert 3<=H<=5 and sum(r in 'ARDV' for r in h[m])<=1 and not any(r in h[m] for r in ('A','R'))
      expected='Passe'
 elif k=='competitive-fit':
    assert a[0][0]=='Ouest' and a[1][0]=='Nord' and a[2]==['Est','Passe'];em=['♠','♥','♦','♣'].index(calls[0][1:]);m=['♠','♥'].index(calls[1][1:])
    assert em>=2 and ns[m]==5 and 9<=nh<=14 and sum(r in 'ARDV' for r in n[m])>=2 and any(r in n[m] for r in ('A','R'))
    O=W['Ouest'];assert shape(O)[em]==4 and max(shape(O)[:2])<=3 and (12<=points(O)<=14 or 18<=points(O)<=19)
    E=W['Est'];assert points(E)<=7 and max(shape(E))<=5 and (points(E)<=5 or max(shape(E))<=4 and len(E[1-m])<=3 and len(E[em])<=3)
    if H>=7:assert sh[m]==3 and H<=9;expected='2'+['♠','♥'][m]
    else:assert H<=3 and sh[m]<=2;expected='Passe'
 elif k=='opening-review':
    assert not calls
    expected='Passe' if H<5 else '1SA' if 15<=H<=17 and balance(h) else '1'+['♠','♥'][sh.index(5)]
 elif k=='forcing-response':
    m=0 if calls[0]=='1♠' else 1;assert ns[m]==5 and 12<=nh<=14 and sh[m]<=2
    expected='1SA' if H<=8 else '2'+['♠','♥','♦','♣'][sh.index(5)]
 elif k=='stayman-response':
    assert balance(h) and H>=8;expected='2♣' if max(sh[:2])==4 else '2SA' if H<=9 else '3SA'
 elif k=='stayman-suite':
    assert calls[2]==response(n);fits=[m for m in (0,1) if sh[m]==ns[m]==4];assert len(fits)<=1
    expected=('3' if H<=9 else '4')+['♠','♥'][fits[0]] if fits else '2SA' if H<=9 else '3SA'
 elif k=='texas-pass':
    m=0 if calls[1]=='2♥' else 1;assert sh[m]>=6 and H<=4 and calls[2]=='2'+['♠','♥'][m];expected='Passe'
 elif k=='recall-sa':
    assert balance(h) and max(sh[:2])<=3;expected='Passe' if H<=7 else '2SA' if H<=9 else '3SA'
 else:raise AssertionError(k)
 assert q['answer']==expected,(q['id'],q['answer'],expected)
 assert q['origin']['seed']==2912262125
pairs=[]
for s in new['sessions'][20:24]:
 a,b=s['questions'][1:3];assert a['teaching']==b['teaching']=='guided'
 A={(j,c) for j,ss in enumerate(a['hand']) for c in ss};B={(j,c) for j,ss in enumerate(b['hand']) for c in ss}
 d=len(A-B);delta=points(b['hand'])-points(a['hand'])
 assert a['answer']!=b['answer'] and (d,delta)=={21:(1,0),22:(1,0),23:(1,4),24:(1,-4)}[s['number']]
 pairs.append(dict(session=s['number'],cardReplacements=d,honorPointDelta=delta,fromAnswer=a['answer'],toAnswer=b['answer']))
assert all(s['questions'][0]['teaching']=='recall' for s in new['sessions'][20:24]) and all(q['teaching']=='review' for q in new['sessions'][24]['questions'])
print(json.dumps(dict(oldUnchanged=288,oldCorrected=4,totalDistinct=372,newDecisions=len(qs),witnesses=80,correctedWitnesses=4,ruleCounts=categories,guidedPairs=pairs,newMain=60,newRemediation=20),ensure_ascii=False,indent=2))
