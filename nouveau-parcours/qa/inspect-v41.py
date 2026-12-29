import json,pathlib,sys,collections,hashlib
P=pathlib.Path(__file__).parent
def read(p):return json.loads(pathlib.Path(p).read_text().split('=',1)[1].strip().rstrip(';'))
old=read(sys.argv[1]);new=read(P.parent/'data.js');w=json.loads((P/'v41-witnesses.json').read_text())
assert w['source_baseline_sha256']==hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
assert old['sessions']==new['sessions'][:50] and old['remediation']==new['remediation'][:201]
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
    assert all(x=='Passe' or x=='X' and q['proof'].get('competitiveContext') and next(v[0] for v in reversed(a) if v[1]!='Passe') in ('Ouest','Est') or not calls or value(x)>value(calls[-1]) for x in q['choices'])
 return a,calls
allq=[q for s in new['sessions'] for q in s['questions']]+new['remediation']
assert len(allq)==837 and len(set(q['id'] for q in allq))==837 and len(set(fp(q['hand']) for q in allq))==837
qs=[q for s in new['sessions'][50:] for q in s['questions']]+new['remediation'][201:]
assert len(qs)==76 and set(w['witnesses'])=={q['id'] for q in qs};categories=collections.Counter()
for q in qs:
 h=q['hand'];sh=shape(h);H=points(h);p=q['proof'];assert p['H']==H and p['shape']==list(sh)
 a,calls=legal(q);W=w['witnesses'][q['id']]['witness'];world(W,h)
 n=W['Nord'];nh=points(n);ns=shape(n);k=p['rule'];categories[k]+=1
 if k.startswith('redemand-'):
    o=S.index(calls[0][1:]);reply=calls[1];assert calls[0]==p['opening'] and reply==p['response'] and a[0][0]=='Sud' and a[2][0]=='Nord' and 6<=nh<=9
    HL=H+sum(max(0,x-4) for x in sh); assert p['HL']==HL and sh[o]>=4
    for x in (W['Est'],W['Ouest']):
      assert points(x)<=11 and max(shape(x))<=5 and (points(x)<10 or max(shape(x))<=4) and (points(x)<11 or len(x[o])>=2)
    if reply=='1SA':assert o<2 and ns[o]==2 and (o==0 or ns[0]<=3)
    else:
      m=S.index(reply[1:]);assert m<2 and ns[m]==4 and (m==1 or ns[1]<=3) and (o>=2 or ns[o]<=2)
    if o<2:assert sh[o]>=5
    else:assert sh[o]>=4 and all(sh[z]<=4 for z in (0,1))
 if k.startswith('second-') or k=='strong-nt-suite':
    o=S.index(calls[0][1:]);f=S.index(calls[1][1:]);rb=calls[2]
    assert p['opening']==calls[0] and p['response']==calls[1] and p['rebid']==rb and a[0][0]=='Nord' and a[2][0]=='Sud' and a[4][0]=='Nord'
    assert p['HL']==H+sum(max(0,x-4) for x in sh) and f<2 and sh[f]>=4
    for x in (W['Est'],W['Ouest']):
      assert points(x)<=11 and max(shape(x))<=5 and (points(x)<10 or max(shape(x))<=4) and (points(x)<11 or len(x[o])>=2)
    if rb in ('1SA','2SA'):
       assert o>=2 and ns[o]==4 and max(ns[:2])<=3 and sorted(ns)==[3,3,3,4]
       assert (12<=nh<=14 if rb=='1SA' else 18<=nh<=19)
    else:
       m=S.index(rb[1:]);assert ns[o]==5 and ns[m]==4 and ns[f]<=3 and 12<=nh<=14
       assert m>o if rb[0]=='2' else rb=='1♠' and o>=2 and calls[1]=='1♥'
 if k=='redemand-jump':
    m=sh.index(4);assert o<2 and m>o and sh[o]==5 and sorted(sh)==[1,3,4,5] and HL in (14,15,16,17,20,21,22)
    expected=('3' if HL>=20 else '2')+S[m]
 elif k=='second-preference':
    m=S.index(rb[1:]);assert rb[0]=='2' and m>o and H in (6,7,8,9) and sh[o]<=2
    if sh[f]>=6:
      assert sh[o]<=1 and sh[m]<=2 and H+sum(max(0,x-4) for x in sh)<=10
      expected='2'+S[f]
    elif sh[m]>=4:
      assert sh[o]==1 and sh[f]==4;expected='Passe'
    else:
      assert sh[o]==2 and sh[m] in (2,3) and sh[f]==4;expected='2'+S[o]
 elif k=='second-nt':
    assert sorted(sh)==[3,3,3,4] and sh[f]==4
    if rb=='1SA':
      assert H in (7,8,11,13,14);expected='Passe' if H<=8 else '2SA' if H==11 else '3SA'
    else:assert rb=='2SA' and H in (7,8,9);expected='3SA'
 elif k=='second-fit':
    assert max(sh)<=4
    if rb=='1♠':
      assert sh[0]==sh[1]==4 and f==1 and sorted(sh)==[2,3,4,4]
      m=0
    else:
      assert o==1 and f==0 and rb in ('2♣','2♦') and sh[1]==3 and sh[0]==4
      m=1
    HLD=H+sum(max(0,3-sh[j]) for j in range(4) if j!=m);assert p['HLD']==HLD
    assert HLD in (8,9,10,13,14,15)
    expected=('2' if HLD<=10 else '4')+S[m]
 elif k=='redemand-nt':
    m=S.index(reply[1:]);assert sh[m]<=3 and sorted(sh) in ([2,3,3,5],[2,3,4,4],[3,3,3,4])
    if o>=2:
      assert max(sh[:2])<=3 and (sh[o]>sh[5-o] or sh[o]==sh[5-o]==4 and o==2)
      assert 12<=H<=14 or 18<=H<=19 and max(sh)==4
    else:assert o==1 and sh[1]==5 and 12<=H<=14
    expected='1SA' if H<=14 else '2SA'
 elif k=='redemand-single':
    assert sh[o]==6 and max(sh[j] for j in range(4) if j!=o)<=3
    assert sum(c in 'ARDV' for c in h[o])>=2 and any(c in h[o] for c in ('A','R'))
    assert HL in (14,15,16,18,19);expected=('2' if HL<=16 else '3')+S[o]
 elif k=='redemand-fit':
    m=S.index(reply[1:]);assert m<2 and sh[m]==4 and sh[o]==5 and H==12 and sorted(sh)==[2,2,4,5];expected='2'+S[m]
 elif k=='redemand-economic':
    m=next(j for j in range(4) if sh[j]==4);assert sh[o]==5 and m>o and 12<=H<=14
    expected='2'+S[m];assert value(expected)<value('2'+S[o]) and (reply=='1SA' or sh[S.index(reply[1:])]<=3)
 elif k=='redemand-costly':
    m=next(j for j in range(4) if sh[j]==4);assert o>=2 and m<o and sh[o]==5 and sorted(sh)==[1,3,4,5] and reply=='1♠' and sh[0]==1
    assert value('2'+S[m])>value('2'+S[o]) and H in (12,13,14,17,18);expected='2'+S[m] if HL>=18 else '2'+S[o]
 elif k=='opening-review':
    assert not calls and 15<=H<=17 and sorted(sh)==[3,3,3,4] and max(sh[:2])<=3;expected='1SA'
 elif k=='intervention-natural':
    em=S.index(calls[0][1:]);m=sh.index(5);assert a[0][0]=='Est' and m<em and m<2 and 9<=H<=13
    assert 12<=points(W['Est'])<=14 and shape(W['Est'])[em]==5;expected='1'+S[m]
 elif k.startswith('forcing-status-'):
    assert p['statusOnly'] and q['prompt']=='Quel est le statut précis de '+a[-2][1]+' ?'
    if k=='forcing-status-nf':
      assert calls==['1♠','1SA'] and sh[0]==5 and ns[0]==2 and H in (12,13,14) and 6<=nh<=9;expected='Non forcing'
    elif k=='forcing-status-auto':
      assert calls==['1♠','2♦'] and sh[0]==5 and ns[0]==2 and ns[2]==6 and 12<=nh<=13;expected='Auto-forcing'
    elif k=='forcing-status-one':
      assert calls==['1♠','2♣','2♦'] and sh[0]==5 and ns[2]==6 and ns[0]==2 and 9<=nh<=11 and nh+2>=11
      assert len(W['Ouest'][3])==6 and 10<=points(W['Ouest'])<=13 and sum(c in 'ARDV' for c in W['Ouest'][3])>=2
      assert points(W['Est'])<=7 and max(shape(W['Est']))<=5;expected='Forcing un tour'
    else:
      assert k=='forcing-status-game' and calls==['1♥','1♠','3♣'] and sh[0]==4 and 6<=H<=8 and ns==(1,5,3,4) and 19<=nh<=21;expected='Forcing de manche'
 elif k=='strong-opening':
    assert not calls and p['HL']==H+sum(max(0,x-4) for x in sh)
    mode=p['strongMode'];m=p['major']
    if mode=='regular':
      assert sorted(sh) in ([2,3,4,4],[3,3,3,4]) and max(sh[:2])<=4 and 20<=H<=25;expected='2SA' if H<=21 else '2♣' if H<=23 else '2♦'
    else:
      assert m in (0,1) and set(h[m])==set(('A','R','D','V','10','9') if mode=='fi' else ('A','R','D','V','10','9','8'))
      outside=[h[j] for j in range(4) if j!=m];outsideA=sum('A' in s for s in outside);outsideK=sum('R' in s for s in outside)
      if mode=='fi':assert H==21 and outsideA==2 and outsideK==1 and sh[m]==6 and all(not ('R' in s and len(s)<2) for s in outside);expected='2♣'
      elif mode=='fm':assert H==18 and outsideA==2 and sh[m]==7;expected='2♦'
      else:assert mode=='natural' and H==13 and outsideA==0 and outsideK==1 and sh[m]==7;expected='1'+S[m]
 elif k=='relay-response':
    assert calls==['2♣'] and 0<=H<=7 and max(sh)<=4 and 22<=nh<=23 and sorted(ns)==[3,3,3,4];expected='2♦'
 elif k=='relay-rebid':
    assert calls==['2♣','2♦'] and 0<=nh<=6 and max(ns)<=5
    m=p['major']
    if m is None:assert H in (22,23) and sorted(sh)==[3,3,3,4];expected='2SA'
    else:assert H==21 and m<2 and sh[m]==6 and set(h[m])==set(('A','R','D','V','10','9')) and sum('A' in h[j] for j in range(4) if j!=m)==2;expected='2'+S[m]
 elif k=='relay-end':
    m=S.index(calls[2][1:]);assert calls==['2♣','2♦','2'+S[m]] and nh==21 and ns[m]==6 and set(n[m])==set(('A','R','D','V','10','9'))
    assert sum('A' in n[j] for j in range(4) if j!=m)==2
    assert (H in (0,1,2) and sh[m]<=2) or (H in (6,7,8) and sh[m]==3)
    expected='Passe' if H<=2 else '4'+S[m]
 elif k=='fm-response':
    assert calls==['2♦'] and 24<=nh<=27 and sorted(ns)==[3,3,3,4]
    aa={j for j in range(4) if 'A' in h[j]};K=sum('R' in s for s in h)
    if not aa:expected='2SA' if H>=8 or K>=2 else '2♥'
    elif len(aa)==1:
      j=next(iter(aa));expected='2♠' if j<2 else '3'+S[j]
    else:
      assert len(aa)==2
      expected='3♥' if aa in ({0,3},{1,2}) else '3♠' if aa in ({0,1},{2,3}) else '3SA'
 elif k=='strong-nt-suite':
    assert rb=='2SA' and sh[f] in (4,5,6) and sh[1-f]<=3 and H in (7,8,9,10,11,12)
    if sh[f]==4:assert sorted(sh)==[3,3,3,4] and H<=10;expected='3SA'
    elif sh[f]==5:assert sorted(sh)==[2,3,3,5] and H<=10;expected='3'+S[5-o]
    else:assert sorted(sh)==[2,2,3,6] and H in (7,8,11,12);expected=('4' if H<=8 else '3')+S[f]
 elif k=='quant-response':
    level=int(calls[0][0]);assert a[0][0]=='Nord' and calls==[str(level)+'SA'] and level in (1,2) and sorted(sh)==sorted(ns)==[3,3,3,4] and max(sh[:2])<=3 and max(ns[:2])<=3
    assert (15<=nh<=17 and H in (15,17,18)) if level==1 else (20<=nh<=21 and H in (11,12,14))
    expected='3SA' if H in (15,11) else '4SA' if H in (17,12) else '6SA'
 elif k=='quant-opener':
    level=int(calls[0][0]);assert a[0][0]=='Sud' and calls==[str(level)+'SA','4SA'] and level in (1,2) and sorted(sh)==sorted(ns)==[3,3,3,4] and max(sh[:2])<=3 and max(ns[:2])<=3
    assert (H in (15,17) and nh==17) if level==1 else (H in (20,21) and nh==12)
    expected='6SA' if H in (17,21) else 'Passe'
 elif k=='strain-texas':
    m=p['major'];assert calls==['1SA','2♥' if m==0 else '2♦','2'+S[m],'3SA'] and a[0][0]=='Sud' and sh[m] in (2,3) and ns[m]==5 and sorted(ns)==[2,3,3,5] and 10<=nh<=12 and 15<=H<=17
    assert sorted(sh) in ([2,3,4,4],[3,3,3,4]) and sh[1-m]<=3
    expected='4'+S[m] if sh[m]==3 else 'Passe'
 elif k=='strain-relay':
    m=p['major'];o=S.index(calls[0][1:]);assert calls==['1'+S[o],'1'+S[m],'2SA','3'+S[5-o]] and a[0][0]=='Sud' and 18<=H<=19 and sh[m] in (2,3) and sh[1-m]<=3 and sh[o]==4
    assert ns[m]==5 and 7<=nh<=10 and sorted(ns)==[2,3,3,5]
    expected='3'+S[m] if sh[m]==3 else '3SA'
 elif k.startswith('linked-'):
    fam=p['family'];step=p['step'];assert k=='linked-'+fam and step in (1,2) and p.get('linkedSequence')
    if fam=='ntopen':
       if step==1:assert not calls and H==16 and sorted(sh)==[3,3,3,4] and max(sh[:2])<=3;expected='1SA'
       else:assert calls==['1SA'] and 8<=H<=9 and sorted(sh)==[3,3,3,4] and max(sh[:2])<=3;expected='2SA'
    elif fam=='majorfit':
       if step==1:assert not calls and H==13 and sh[0]==5;expected='1♠'
       else:assert calls==['1♠'] and sh[0]==3 and 7<=H<=9 and sorted(sh)==[3,3,3,4];expected='2♠'
    elif fam=='ntrebid':
       if step==1:assert calls==['1♦','1♠'] and H==13 and sh==(3,3,4,3);expected='1SA'
       else:assert calls==['1♦','1♠','1SA'] and H==11 and sh==(4,3,3,3);expected='2SA'
    elif fam=='strongrebid':
       if step==1:assert calls==['1♣','1♠'] and H==18 and sh==(3,3,3,4);expected='2SA'
       else:assert calls==['1♣','1♠','2SA'] and H==8 and sh==(4,3,3,3);expected='3SA'
    else:
       assert fam=='economic'
       if step==1:assert calls==['1♥','1♠'] and H==13 and sh==(2,5,2,4);expected='2♣'
       else:assert calls==['1♥','1♠','2♣'] and H==7 and sh==(4,2,4,3);expected='2♥'
 elif k=='recall-sa':
    assert calls==['1SA'] and 15<=nh<=17 and max(sh[:2])<=3
    expected='Passe' if H<=7 else '2SA' if H<=9 else '3SA'
 elif k=='stayman-response':
    assert calls==['1SA'] and 15<=nh<=17 and max(sh[:2])==4 and H>=8;expected='2♣'
 elif k=='texas-response':
    assert calls==['1SA'] and 15<=nh<=17 and max(sh[:2])>=5
    expected='2♥' if sh[0]>=5 else '2♦'
 elif k=='trial-opener':
    m=S.index(calls[0][1:]);assert a[0][0]=='Sud' and calls==['1'+S[m],'2'+S[m]] and ns[m]==3 and sorted(ns)==[3,3,3,4] and 6<=nh<=9 and sorted(sh)==[2,3,3,5] and not any(c in 'ARDV' for c in h[sh.index(2)]) and H==16;expected='2SA'
 elif k in ('overcall-1','overcall-2','overcall-nt','takeout-select'):
    em=p['enemy'];assert calls==['1'+S[em]] and a[0][0]=='Est' and p['competitiveContext'] and p['vulnerability'] in ('favorable','defavorable','equal-v','equal-nv')
    E=W['Est'];eh=points(E);es=shape(E)
    assert 12<=eh<=14 and (es[em]==5 if em<2 else es[em]==4 and max(es[:2])<=3 and (es[em]>es[5-em] or em==2 and es[em]==es[5-em]))
    if k in ('overcall-1','overcall-2'):
      lev=int(k[-1]);m=p['suit'];assert sh[m] in (5,6) and (m<em if lev==1 else m>em) and sorted(sh)==([2,3,3,5] if sh[m]==5 else [2,2,3,6])
      assert p['HL']==H+sum(max(0,x-4) for x in sh)
      if p['good']:
       assert sum(c in 'ARDV' for c in h[m])>=2 and any(c in h[m] for c in 'AR') and any(c in ('10','9','8') for c in h[m])
       if lev==1:assert 8<=H<=13 and (H>=10 or p['vulnerability'] in ('favorable','equal-nv'))
       else:assert 11<=H<=14 and (sh[m]==6 or set('ARDV').issubset(h[m]))
       expected=str(lev)+S[m]
      else:
       assert H<=9 and sum(c in 'ARDV' for c in h[m])<=1 and not any(c in h[m] for c in 'AR');expected='Passe'
    elif k=='overcall-nt':
      assert sh[em]==4 and sorted(sh)==[3,3,3,4]
      has='A' in h[em] and (em>=2 or any(c in h[em] for c in 'RD'))
      if p['good']:assert has and H in (16,17,18);expected='1SA'
      elif p['hasStop']:assert has and H in (14,15);expected='Passe'
      else:assert not any(c in 'ARDV' for c in h[em]) and H in (14,15,16,17);expected='Passe'
    else:
      assert em<2
      if p['strong']:assert H==19 and sh[em]==4 and sorted(sh)==[3,3,3,4];expected='X'
      elif p['good']:assert sh[em]==1 and sorted(sh)==[1,4,4,4] and 12<=H<=15;expected='X'
      else:assert sh[em]==4 and sorted(sh)==[3,3,3,4] and 11<=H<=13;expected='Passe'
 elif k=='penalty-select':
    assert a[0][0]=='Nord' and calls==['1SA','2♣'] and p['vulnerability']=='favorable' and 11<=H<=12 and 15<=nh<=17 and sorted(ns)==[3,3,3,4] and max(shape(h)[:2])==4
    E=W['Est'];es=shape(E);assert sorted(es[:2])==[4,5] and 8<=points(E)<=11
    assert sum(c in 'ARDV' for c in h[0])>=2 and sum(c in 'ARDV' for c in h[1])>=1 and sum({'A':4,'R':3,'D':2,'V':1}.get(c,0) for c in h[0]+h[1])>=7
    expected='X'
 elif k=='counter-status-takeout':
    assert p['statusOnly'] and p['counterStatus'] and calls==['1♥','X'] and a[0][0]=='Ouest' and a[1][0]=='Nord' and H==15 and ns==(4,1,4,4) and 12<=nh<=13
    assert shape(W['Ouest'])==(3,5,3,2) and 12<=points(W['Ouest'])<=13 and points(W['Est'])<=1
    expected='Contre d’appel'
 elif k=='counter-status-penalty':
    assert p['statusOnly'] and p['counterStatus'] and calls==['1SA','2♣','X'] and a[0][0]=='Sud' and a[1][0]=='Ouest' and a[2][0]=='Nord' and H in (15,16) and sorted(sh)==[3,3,3,4] and nh in (11,12)
    assert sorted(shape(W['Ouest'])[:2])==[4,5] and 8<=points(W['Ouest'])<=11 and points(W['Est'])<=6
    expected='Contre punitif'
 elif k=='stop-response':
    assert a[0]==['Nord','1♦'] and a[1][0]=='Est';m=S.index(calls[1][1:])
    assert m<2 and max(sh[:2])<=3 and sh[2]==3 and ns[2]==5 and 12<=nh<=14
    E=W['Est'];assert len(E[m])==5 and 8<=points(E)<=12 and sum(c in 'ARDV' for c in E[m])>=2 and points(W['Ouest'])<=8
    has='A' in h[m] or 'R' in h[m] and sh[m]>=2 or 'D' in h[m] and sh[m]>=3
    if not has:
      assert not any(c in 'ARDV' for c in h[m]) and sh[3]==5 and H>=13 and sum(c in 'ARDV' for c in h[3])>=2;expected='2♣'
    else:
      assert sorted(sh)==[3,3,3,4] and sh[3]==4 and H in (11,13,14);expected='2SA' if H==11 else '3SA'
 elif k=='limit-fit':
    m=S.index(calls[0][1:]);assert a[0][0]=='Nord' and m<2 and ns[m]==5 and 12<=nh<=14 and sh[m] in (3,4)
    hld=H+sum(max(0,3-sh[j]) for j in range(4) if j!=m)+2*(sh[m]-3);assert p['HLD']==hld and hld in (8,9,10,11,12)
    expected='2'+S[m] if hld<=10 else '2SA' if sh[m]==3 else '3'+S[m]
 elif k=='trial-opener':
    m=S.index(calls[0][1:]);assert a[0][0]=='Sud' and calls==['1'+S[m],'2'+S[m]] and ns[m]==3 and sorted(ns)==[3,3,3,4] and 6<=nh<=9 and sh[m]==5 and sorted(sh)==[2,3,3,5] and not any(c in "ARDV" for c in h[sh.index(2)])
    assert H in (12,13,16,19);expected='Passe' if H<=13 else '2SA' if H==16 else '4'+S[m]
 elif k=='trial-response':
    m=S.index(calls[0][1:]);assert a[0][0]=='Nord' and calls==['1'+S[m],'2'+S[m],'2SA'] and ns[m]==5 and nh==16 and sh[m]==3 and sorted(sh)==[3,3,3,4] and H in (6,7,9,10)
    expected=('3' if H<=7 else '4')+S[m]
 elif k=='minor-contract':
    m=p['minor'];em=p['danger'];assert m in (2,3) and em<2 and not calls and p['goalOnly'] and 'quel contrat viser' in q['prompt']
    assert ns[m]==6 and sh[m]>=4 and max(sh[:2])<=3 and 28<=H+nh<=31 and not any(c in 'ARDV' for c in n[em])
    assert 'A' in n[m]+h[m] and 'R' in n[m]+h[m] and sum(c in 'ARDV' for c in n[m]+h[m])>=3
    def stopped(j):return 'A' in h[j] or 'R' in h[j] and sh[j]>=2 or 'D' in h[j] and sh[j]>=3
    assert all(stopped(j) for j in range(4) if j not in (m,em))
    if not stopped(em):assert not any(c in 'ARDV' for c in h[em])
    expected='3SA' if stopped(em) else '5'+S[m]
 elif k=='competitive-fit':
    em=S.index(calls[0][1:]);m=S.index(calls[1][1:]);assert em>=2 and m<2 and sh[m]==3 and ns[m]==5 and 7<=H<=9 and 9<=nh<=14
    E=W['Est'];assert points(E)<=7 and max(shape(E))<=5 and (points(E)<=5 or max(shape(E))<=4 and len(E[1-m])<=3 and len(E[em])<=3)
    assert shape(W['Ouest'])[em]==4 and max(shape(W['Ouest'])[:2])<=3 and (12<=points(W['Ouest'])<=14 or 18<=points(W['Ouest'])<=19);expected='2'+S[m]
 else:raise AssertionError(k)
 assert q['answer']==expected,(q['id'],q['answer'],expected)
 assert q['origin']['seed']==2912265155
pairs=[]
for s in new['sessions'][50:54]:
 a,b=s['questions'][1:3];assert a['teaching']==b['teaching']=='guided'
 A={(j,c) for j,ss in enumerate(a['hand']) for c in ss};B={(j,c) for j,ss in enumerate(b['hand']) for c in ss}
 d=len(A-B);delta=points(b['hand'])-points(a['hand'])
 assert a['answer']!=b['answer'] and (d,delta)=={51:(1,4),52:(1,4),53:(1,4),54:(1,0)}[s['number']]
 pairs.append(dict(session=s['number'],cardReplacements=d,honorPointDelta=delta,fromAnswer=a['answer'],toAnswer=b['answer']))
assert all(s['questions'][0]['teaching']=='recall' for s in new['sessions'][50:54]) and all(q['teaching']=='review' for q in new['sessions'][54]['questions'])
assert sum(q['proof'].get('competitiveContext',False) for q in qs)>=72
print(json.dumps(dict(oldUnchanged=761,totalDistinct=837,newDecisions=len(qs),witnesses=76,ruleCounts=categories,guidedPairs=pairs,newMain=56,newRemediation=20),ensure_ascii=False,indent=2))
