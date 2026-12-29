"""Original new exercises S36–40, append-only. Witness deals never shown to pupils."""
import collections,itertools,random,json,hashlib,sys,pathlib
P=pathlib.Path(__file__).parent
raw=pathlib.Path(sys.argv[1]).read_text()
D=json.loads(raw.split('=',1)[1].strip().rstrip(';'))
assert len(D['sessions'])==35 and sum(len(s['questions']) for s in D['sessions'])==388 and len(D['remediation'])==136
R=['A','R','D','V','10','9','8','7','6','5','4','3','2']; suits=['♠','♥','♦','♣']; hv=dict(zip(R,[4,3,2,1]+[0]*9))
deck={(i,r) for i in range(4) for r in R}; rng=random.Random(2912263640)
def hp(h):return sum(hv[r] for s in h for r in s)
def fp(h):return '|'.join(' '.join(sorted(s,key=R.index)) for s in h)
def shape(h):return list(map(len,h))
def cards(h):return {(i,r) for i,s in enumerate(h) for r in s}
used={fp(q['hand']) for q in [q for s in D['sessions'] for q in s['questions']]+D['remediation']}
def deal(sh,points,avail=deck,test=lambda h:True,attempts=1500):
    a=[[r for r in R if (i,r) in avail] for i in range(4)]
    if any(n>len(x) for n,x in zip(sh,a)):return None
    for _ in range(attempts):
        h=[sorted(rng.sample(x,n),key=R.index) for n,x in zip(sh,a)]
        if hp(h) in points and test(h):return h
def unique(sh,points,test=lambda h:True):
    h=deal(sh,points,deck,lambda h:fp(h) not in used and test(h),50000);assert h,(sh,points)
    used.add(fp(h));return h
reg=sorted(set(itertools.permutations([4,3,3,3]))|set(itertools.permutations([4,4,3,2]))|set(itertools.permutations([5,3,3,2])))
reg=[s for s in reg if max(s[:2])<=4]
def sresponse(sh):return '2SA' if sh[0]>=4 and sh[1]>=4 else '2♠' if sh[0]>=4 else '2♥' if sh[1]>=4 else '2♦'
def witness(h,nsh,npts,ncheck=lambda n:True):
    avail=deck-cards(h)
    for _ in range(1000):
        n=deal(rng.choice(nsh),npts,avail,ncheck,350)
        if not n:continue
        remainder=sorted(avail-cards(n),key=lambda c:(c[0],R.index(c[1])))
        for _ in range(120):
            e=set(rng.sample(remainder,13)); w=set(remainder)-e
            E=[[r for r in R if (i,r) in e] for i in range(4)];W=[[r for r in R if (i,r) in w] for i in range(4)]
            if all((hp(x)<=10 and max(shape(x))<=5) or (hp(x)<=13 and max(shape(x))<=4) for x in (E,W)):return dict(Sud=h,Nord=n,Est=E,Ouest=W)
    raise RuntimeError(('no witness',fp(h),nsh,npts))
proofs={}
def form(id,kind,h,auction,answer,options,explain,teaching,rule,nsh,npts,ncheck=lambda n:True,group=''):
    assert answer in options and len(options)==len(set(options))
    opts=list(options);rng.shuffle(opts)
    q=dict(id=id,kind=kind,prompt='Quelle enchère en Sud ?',choices=opts,answer=answer,explain=explain,hand=h,auction=auction,proof={'rule':rule,'H':hp(h),'shape':shape(h),'contrast':group},origin={'method':'construction indépendante de zéro, tirage sous contraintes; aucun exercice externe','seed':2912263640,'ordinal':len(proofs)+1},teaching=teaching)
    proofs[id]=dict(witness=witness(h,nsh,npts,ncheck),hand_fingerprint=fp(h));return q
def major(m):return [z for z in itertools.permutations([5,3,3,2]) if z[m]==5]
def auc(*calls):
    return [seat+' : '+a for seat,a in calls]
def resp(a):return auc(('Nord',a),('Est','Passe'))
def op(a,b):return auc(('Sud',a),('Ouest','Passe'),('Nord',b),('Est','Passe'))
def seq(a,b,c):return resp(a)+auc(('Sud',b),('Ouest','Passe'),('Nord',c),('Est','Passe'))
def forc(i,m,sh,pts,new,t='practice',h=None,g=''):
    h=h or unique(sh,pts);H=hp(h); a='1'+suits[m]; target='2'+suits[new]
    assert len(h[m])<=2 and len(h[new])>=5 and (m==0 or len(h[0])<4)
    if H>=12:ans=target;reason=f'{len(h[new])} cartes à {suits[new]} et {H} H : annonce naturellement {ans}. Ce changement de couleur est forcing : Nord doit reparler.'
    else:ans='1SA';reason=f'{H} H sans fit, malgré {len(h[new])} cartes à {suits[new]} : la force ne suffit pas pour le changement au palier 2. Réponds 1SA, non forcing dans QPJB.'
    return form(i,'forcing2',h,resp(a),ans,['Passe','1SA',target,'2SA'],reason,t,'forcing-response',major(m),range(12,15),group=g)
def rebid(i,sh,pts,t='practice'):
    h=unique(sh,pts);assert sh[0]==6 and sh[3]<=2 and sh[1]<4 and sh[2]<4
    return form(i,'forcing2',h,op('1♠','2♣'),'2♠',['Passe','2♦','2♥','2♠','2SA'],f'{hp(h)} H, six Piques, pas de fit à Trèfle ni seconde couleur quatrième : répète économiquement les Piques. Le 2♣ de Nord est forcing : Passe est exclu.',t,'forcing-opener',[z for z in itertools.permutations([5,4,2,2]) if z[3]==5 and z[0]==2],range(12,14))
def stay(i,sh,pts,t='practice',h=None,g=''):
    h=h or unique(sh,pts);H=hp(h); assert max(shape(h)[:2])<=4
    if max(shape(h)[:2])==4:ans='2♣';why='Au moins une majeure quatrième et une force de proposition ou plus : 2♣ Stayman pour chercher le fit de huit cartes.'
    else:ans='2SA' if H in (8,9) else '3SA';why='Pas de majeure quatrième à rechercher, main régulière : réponse naturelle '+ans+'.'
    return form(i,'stayman',h,resp('1SA'),ans,['Passe','2♣','2SA','3SA'],f'{H} H. '+why,t,'stayman-response',reg,range(15,18),group=g)
def stay_open(i,sh,pts,t='practice'):
    h=unique(sh,pts);a=sresponse(sh)
    meanings={'2♦':'aucune majeure quatrième','2♥':'quatre Cœurs, pas quatre Piques','2♠':'quatre Piques, pas quatre Cœurs','2SA':'quatre cartes dans chaque majeure'}
    return form(i,'stayman',h,op('1SA','2♣'),a,['Passe','2♦','2♥','2♠','2SA'],f'Le 2♣ est une demande conventionnelle. Réponds {a} : '+meanings[a]+'.',t,'stayman-opener',[z for z in reg if max(z[:2])==4],range(8,13))
def stay_next(i,sh,pts,reply,t='practice',h=None,g=''):
    h=h or unique(sh,pts);H=hp(h);assert max(shape(h)[:2])==4
    fits=[m for m in (0,1) if shape(h)[m]==4 and reply in ('2SA','2'+suits[m])]
    assert len(fits)<=1
    if fits:
        m=fits[0];ans=('3' if H<=9 else '4')+suits[m];why=f'Le fit dans la majeure est établi (quatre cartes chacun). {H} H : '+('propose la manche à ' if H<=9 else 'annonce la manche à ')+ans+'.'
    else:
        ans='2SA' if H<=9 else '3SA';why=f'Pas de fit majeur. {H} H réguliers : '+('propose à 2SA.' if H<=9 else 'conclus à 3SA.')
    opts=['3SA','3♥','3♠','4♥','4♠']
    if reply!='2SA':opts.insert(0,'2SA')
    if ans not in opts:opts.append(ans)
    return form(i,'staymanSuite',h,seq('1SA','2♣',reply),ans,opts,why,t,'stayman-suite',[z for z in reg if sresponse(z)==reply],range(15,18),group=g)
def texas(i,sh,pts,t='practice',h=None,g=''):
    h=h or unique(sh,pts);m=0 if sh[0]>=5 else 1; assert sh[m]>=5 and sh[1-m]<4
    a='2♥' if m==0 else '2♦'
    return form(i,'texas',h,resp('1SA'),a,['Passe','2♣','2♦','2♥','2♠','2SA','3SA'],f'{hp(h)} H, {sh[m]} cartes à {suits[m]}. Annonce {a}, Texas pour demander au partenaire de nommer la majeure. Le Texas décrit d’abord la longueur, pas une force de manche.',t,'texas-response',reg,range(15,18),group=g)
def txopen(i,sh,pts,m,t='practice'):
    h=unique(sh,pts);a='2♥' if m==0 else '2♦';ans='2'+suits[m];assert sh[m]==3
    return form(i,'texas',h,op('1SA',a),ans,['Passe','2♥','2♠','2SA','3♥','3♠'] if m==1 else ['Passe','2♠','2SA','3♠'],f'Le partenaire a transféré vers {suits[m]}. Avec trois cartes de soutien et {hp(h)} H, rectifie simplement à {ans}.',t,'texas-opener',[z for z in itertools.permutations([6,3,2,2]) if z[m]==6],range(2,7))
def txpass(i,sh,pts,t='practice'):
    h=unique(sh,pts);m=0 if sh[0]>=5 else 1;assert sh[m]>=6 and max(pts)<=4
    a='2♥' if m==0 else '2♦';b='2'+suits[m]
    return form(i,'texas',h,seq('1SA',a,b),'Passe',['Passe','2SA','3'+suits[m],'4'+suits[m]],f'{hp(h)} H, {sh[m]} cartes dans la majeure. Le partenaire a rectifié : le but était de jouer cette partielle. Passe.',t,'texas-pass',[z for z in reg if z[m]==3],range(15,17))
def nt(i,sh,pts,t='recall'):
    h=unique(sh,pts);H=hp(h);ans='Passe' if H<=7 else '2SA' if H<=9 else '3SA';assert max(sh[:2])<=3
    return form(i,'response1SA',h,resp('1SA'),ans,['Passe','2♣','2SA','3SA'],f'{H} H et main régulière sans majeure quatrième : {ans}.',t,'recall-sa',reg,range(15,18))
def build(fun,*args,**kw):return lambda i:fun(i,*args,**kw)
F=lambda *a,**k:build(forc,*a,**k)
B=lambda *a,**k:build(rebid,*a,**k)
S=lambda *a,**k:build(stay,*a,**k)
O=lambda *a,**k:build(stay_open,*a,**k)
C=lambda *a,**k:build(stay_next,*a,**k)
T=lambda *a,**k:build(texas,*a,**k)
X=lambda *a,**k:build(txopen,*a,**k)
PSS=lambda *a,**k:build(txpass,*a,**k)
N=lambda *a,**k:build(nt,*a,**k)
def complete3(h,known,opener,open_suit,open_pts,strict=None):
 # known holds Sud + partner if partner called; search a legal witness for the
 # named opposing opener, then an arbitrary plausible fourth hand.
 avail=deck-cards(h)
 if known:avail-=cards(known)
 nsh=major(open_suit) if open_suit<2 else [z for z in reg if z[open_suit]==4 and max(z[:2])<=3]
 for _ in range(100):
    a=deal(rng.choice(nsh),open_pts,avail,attempts=75)
    if a is None:continue
    rem=sorted(avail-cards(a),key=lambda c:(c[0],R.index(c[1])))
    if known:
      e=[[r for r in R if (i,r) in rem] for i in range(4)]
      if len(rem)!=13:raise RuntimeError('rest')
      if hp(e)<=7 and max(shape(e))<=5 and (strict is None or strict(e)):return dict(Sud=h,Nord=known,Ouest=a,Est=e)
    else:
      for _ in range(80):
        n=set(rng.sample(rem,13));other=set(rem)-n
        N=[[r for r in R if (i,r) in n] for i in range(4)]
        W=[[r for r in R if (i,r) in other] for i in range(4)]
        if opener=='Est':return dict(Sud=h,Nord=N,Ouest=W,Est=a)
 raise RuntimeError(('competition witness',fp(h),opener))
def form_comp(i,kind,h,auction,answer,options,explain,t,rule,W,g=''):
 # identical schema; explicit public context has two opponents rather than
 # a hypothetical always-passing partner. No witness is produced randomly twice.
 opts=list(options);rng.shuffle(opts);assert answer in opts and len(opts)==len(set(opts))
 proof=dict(rule=rule,H=hp(h),shape=shape(h),contrast=g)
 origin=dict(method='construction indépendante de zéro, tirage sous contraintes; aucun exercice externe',seed=2912263640,ordinal=len(proofs)+1)
 q=dict(id=i,kind=kind,prompt='Quelle enchère en Sud ?',choices=opts,answer=answer,explain=explain,hand=h,auction=auction,proof=proof,origin=origin,teaching=t)
 proofs[i]={'witness':W,'hand_fingerprint':fp(h)};return q
def quality(h,m):return sum(r in 'ARDV' for r in h[m])
def inter(i,sh,pts,enemy,m,t='practice',h=None,g=''):
 Hset=list(pts)
 h=h or unique(sh,Hset,lambda h:(quality(h,m)>=2 and any(c in h[m] for c in ('A','R'))) if min(Hset)>=9 else (quality(h,m)<=1 and not any(c in h[m] for c in ('A','R'))))
 H=hp(h);assert sh[m]==5 and sh[enemy]<=3 and m<2 and m<enemy
 a='1'+suits[m];b='1'+suits[enemy]
 ans=a if H>=9 else 'Passe'
 why=f'{H} H, cinq cartes à {suits[m]}. '+('Deux honneurs ou davantage dans la couleur, intervention naturelle économique.' if H>=9 else 'Longueur peu solide et force insuffisante : n’interviens pas dans ces cas francs.')
 return form_comp(i,'intervention',h,auc(('Est',b)),ans,['Passe',a,'1SA','2'+suits[m]],why,t,'intervention-natural',complete3(h,None,'Est',enemy,range(12,15)),g)
def compfit(i,sh,pts,enemy,m,t='practice',h=None,g=''):
 h=h or unique(sh,pts);H=hp(h);assert enemy in (2,3) and m<2 and (H<=3 and sh[m]<=2 or 7<=H<=9 and sh[m]==3)
 avail=deck-cards(h);n=None;W=None
 for _ in range(1000):
   n=deal(rng.choice(major(m)),range(11,14) if H<=3 else range(9,13),avail,lambda x:quality(x,m)>=2 and any(c in x[m] for c in ('A','R')),350)
   if n:
     try:W=complete3(h,n,'Ouest',enemy,range(18,20) if H<=3 else range(12,15));break
     except RuntimeError:pass
 assert W
 ans='2'+suits[m] if H>=7 else 'Passe'
 why=''
 # Correct the support/Pass wording independently of selected enum.
 if H>=7:why=f'{H} H et trois atouts. Nord promet au moins cinq cartes par son intervention à la couleur : fit de huit, soutien simple à {ans}.'
 else:why=f'{H} H, seulement {sh[m]} cartes dans la majeure du partenaire. Aucun fit garanti et main très faible : Passe.'
 return form_comp(i,'competitiveFit',h,auc(('Ouest','1'+suits[enemy]),('Nord','1'+suits[m]),('Est','Passe')),ans,['Passe','1SA','2'+suits[m],'3'+suits[m]],why,t,'competitive-fit',W,g)
def opening(i,sh,pts,t='review'):
 h=unique(sh,pts);H=hp(h)
 if H<5:ans='Passe';why='Force insuffisante pour ouvrir.'
 elif sorted(sh) in ([2,3,3,5],[2,3,4,4],[3,3,3,4]) and max(sh[:2])<5 and 15<=H<=17:ans='1SA';why='Main régulière de 15–17 H, sans majeure cinquième.'
 elif max(sh[:2])==5 and H>=12:ans='1'+suits[sh.index(5)];why='Majeure cinquième et force d’ouverture naturelle.'
 else:raise ValueError((sh,H))
 rem=sorted(deck-cards(h),key=lambda c:(c[0],R.index(c[1])));rng.shuffle(rem);W={'Sud':h}
 for idx,seat in enumerate(['Ouest','Nord','Est']):
  W[seat]=[[r for r in R if (j,r) in rem[idx*13:(idx+1)*13]] for j in range(4)]
 return form_comp(i,'major' if ans.startswith('1') and ans!='1SA' else 'oneNT' if ans=='1SA' else 'first',h,['Sud : à toi d’ouvrir'],ans,['Passe','1♠','1♥','1♦','1♣','1SA','2SA'],f'{H} H. '+why,t,'opening-review',W)
def HL(h):return hp(h)+sum(max(0,len(ss)-4) for ss in h)
def partner_shapes(open_suit,reply):
 if reply=='1SA':
    assert open_suit in (0,1)
    return [z for z in reg if z[open_suit]==2 and (open_suit==0 or z[0]<4)]
 m=suits.index(reply[1:]);assert m<2
 return [z for z in reg if z[m]==4 and (m==1 or z[1]<4) and (open_suit>=2 or z[open_suit]<=2)]
def redemand(i,kind,h,o,reply,ans,choices,why,t,rule,g=''):
    q=form(i,kind,h,op('1'+suits[o],reply),ans,choices,why,t,rule,partner_shapes(o,reply),range(6,10),group=g)
    q['prompt']='Quelle redemande décrit ta main ?'
    q['proof'].update({'HL':HL(h),'opening':'1'+suits[o],'response':reply})
    return q
def nt_rebid(i,sh,pts,o,reply,t='practice',h=None,g=''):
 h=h or unique(sh,pts);H=hp(h);L=shape(h);m=suits.index(reply[1:])
 assert m<2 and L[m]<=3 and sorted(L) in ([2,3,3,5],[2,3,4,4],[3,3,3,4])
 if o>=2:
    assert L[o]>=4 and max(L[:2])<=3 and (L[o]>L[5-o] or L[o]==L[5-o]==4 and o==2)
    assert 12<=H<=14 or 18<=H<=19 and max(L)==4
 else:
    assert o==1 and m==0 and L[o]==5 and H in (12,13,14)
 ans='1SA' if H<=14 else '2SA'
 why=f'{H} H, main régulière, sans quatre cartes dans la majeure nommée par Nord. '+('12–14 H : redemande naturelle de 1SA.' if ans=='1SA' else '18–19 H : redemande naturelle de 2SA à saut. La zone 15–17 H aurait justifié l’ouverture de 1SA.')
 return redemand(i,'rebidNT',h,o,reply,ans,['Passe','1SA','2'+suits[o],'2SA','3SA'],why,t,'redemand-nt',g)
def single(i,sh,pts,o,reply,t='practice',h=None,g=''):
 h=h or unique(sh,pts,lambda x:quality(x,o)>=2 and any(c in x[o] for c in ('A','R')));H=hp(h);L=shape(h);assert L[o]==6 and max(L[j] for j in range(4) if j!=o)<=3
 assert quality(h,o)>=2 and any(c in h[o] for c in ('A','R'))
 if reply!='1SA':assert L[suits.index(reply[1:])]<=3
 assert HL(h) in (14,15,16,18,19)
 ans=('2' if HL(h)<=16 else '3')+suits[o]
 why=f'{H} H + 2 L = {HL(h)} HL, six cartes dans la couleur d’ouverture, sans autre couleur quatrième ni fit majeur. '+('Répète sans saut, dans la zone de 13 à 16 HL.' if HL(h)<=16 else 'Répète à saut, dans la zone de 17 à 19 HL. Ce n’est pas forcing.')
 choices=['Passe','2'+suits[o],'3'+suits[o],'2SA','3SA']
 if reply!='1SA':choices.insert(1,'1SA')
 return redemand(i,'rebidSingle',h,o,reply,ans,choices,why,t,'redemand-single',g)
def fit_rebid(i,sh,pts,o,reply,t='practice'):
 h=unique(sh,pts);H=hp(h);L=shape(h);m=suits.index(reply[1:]);assert m<2 and L[m]==4 and L[o]==5 and H==12
 ans='2'+suits[m];why=f'{H} H et quatre cartes dans la majeure de réponse. Nord en promet quatre au moins : huit atouts sont connus. Donne le soutien simple à {ans} avant de décrire ta longueur d’ouverture.'
 return redemand(i,'rebidSingle',h,o,reply,ans,['Passe','1SA','2'+suits[o],ans,'3'+suits[m],'2SA'],why,t,'redemand-fit')
def eco(i,sh,pts,o,reply,m,t='practice',h=None,g=''):
 h=h or unique(sh,pts);H=hp(h);L=shape(h)
 assert L[o]==5 and L[m]==4 and o<m and 12<=H<=14
 assert reply=='1SA' or suits.index(reply[1:]) not in (o,m) and L[suits.index(reply[1:])]<=3
 ans='2'+suits[m];why=f'{H} H + 1 L = {HL(h)} HL. Cinq cartes à {suits[o]} et quatre à {suits[m]}. Annoncer {ans} laisse au répondant la possibilité de revenir à 2{suits[o]} : c’est un bicolore économique, sans promesse de force supplémentaire.'
 choices=['Passe','2'+suits[o],ans,'2SA','3'+suits[o]]
 if reply!='1SA':choices.insert(1,'1SA')
 return redemand(i,'rebidEco',h,o,reply,ans,choices,why,t,'redemand-economic',g)
def costly(i,sh,pts,o,reply,m,t='practice',h=None,g=''):
 h=h or unique(sh,pts);H=hp(h);L=shape(h);assert o>=2 and o>m and L[o]==5 and L[m]==4 and sorted(L)==[1,3,4,5]
 assert reply=='1♠' and m!=0 and L[0]==1
 assert H in (12,13,14,17,18)
 if HL(h)>=18:
    ans='2'+suits[m];why=f'{H} H + 1 L = {HL(h)} HL, cinq cartes à {suits[o]} et quatre à {suits[m]}. {ans} rend le retour dans la première couleur impossible au palier 2. C’est un bicolore cher, forcing, avec le supplément de force requis.'
 else:
    ans='2'+suits[o];why=f'{H} H + 1 L = {HL(h)} HL. Annoncer 2{suits[m]} obligerait le partenaire à monter s’il préfère la première couleur : trop faible pour ce bicolore cher. Répète économiquement {suits[o]}, même avec cinq cartes seulement.'
 return redemand(i,'rebidCostly',h,o,reply,ans,['Passe','1SA','2'+suits[o],'2'+suits[m],'2SA','3'+suits[o]],why,t,'redemand-costly',g)
def lesson(n,title,goal,bs):
 D['sessions'].append(dict(number=n,title=title,goal=goal,questions=[b(f'ORIG-CALL-V38-E{n:02d}-{i:02d}') for i,b in enumerate(bs,1)]))
NT=lambda *a,**k:build(nt_rebid,*a,**k)
U=lambda *a,**k:build(single,*a,**k)
FR=lambda *a,**k:build(fit_rebid,*a,**k)
EC=lambda *a,**k:build(eco,*a,**k)
CH=lambda *a,**k:build(costly,*a,**k)
OR=lambda *a,**k:build(opening,*a,**k)
INT=lambda *a,**k:build(inter,*a,**k)
CF=lambda *a,**k:build(compfit,*a,**k)
def pair(sh,pts,change,test=lambda h:True):
 for _ in range(500):
    a=unique(sh,pts,test);b=change(a)
    if b and fp(b) not in used:used.add(fp(b));return a,b
 raise RuntimeError('contrast')
def ace(a,j=None):
 b=[list(s) for s in a]
 for m in ([j] if j is not None else (3,2,1,0)):
    low=[r for r in b[m] if hv[r]==0]
    if low and 'A' not in b[m]:
      b[m].remove(low[-1]);b[m].append('A');return [sorted(s,key=R.index) for s in b]
def move(a,src,dst):
 b=[list(s) for s in a];x=[r for r in b[src] if hv[r]==0];y=[r for r in R if hv[r]==0 and r not in b[dst]]
 if x and y:
    b[src].remove(x[-1]);b[dst].append(y[-1]);return [sorted(s,key=R.index) for s in b]
def jump(i,sh,pts,o,reply,m,t='practice',h=None,g=''):
 h=h or unique(sh,pts);H=hp(h);L=shape(h); assert o<2 and m>o and L[o]==5 and L[m]==4 and sorted(L)==[1,3,4,5]
 assert reply=='1SA' or L[suits.index(reply[1:])]<=3
 assert HL(h) in (14,15,16,17,20,21,22)
 ans=('3' if HL(h)>=20 else '2')+suits[m]
 why=f'{H} H + 1 L = {HL(h)} HL ; cinq cartes à {suits[o]}, quatre à {suits[m]}. '+('Annonce la seconde couleur à saut : le bicolore à saut promet 20–23 HL et impose la manche après une réponse au palier 1.' if HL(h)>=20 else 'Annonce la seconde couleur sans saut. La force est insuffisante pour imposer la manche par un bicolore à saut.')
 choices=['Passe','2'+suits[o],'2'+suits[m],'3'+suits[m],'2SA','3'+suits[o]]
 if reply!='1SA':choices.insert(1,'1SA')
 return redemand(i,'rebidJump',h,o,reply,ans,choices,why,t,'redemand-jump',g)
def predicted_opener(o,first,rebid):
 if rebid in ('1SA','2SA'):
    assert o in (2,3) and first in ('1♥','1♠')
    sh=[z for z in reg if z[o]==4 and max(z[:2])<=3 and z[5-o]==3]
    return sh,range(12,15) if rebid=='1SA' else range(18,20)
 m=suits.index(rebid[1:]);f=suits.index(first[1:]);assert m!=o and f not in (o,m)
 sh=[z for z in itertools.product(range(1,6),repeat=4) if sum(z)==13 and z[o]==5 and z[m]==4 and z[f]<=3]
 if rebid[0]=='1':assert o>=2 and m==0 and first=='1♥'
 else:assert rebid[0]=='2' and m>o
 return sh,range(12,15)
def second_witness(h,o,first,rebid):
 avail=deck-cards(h);nsh,npts=predicted_opener(o,first,rebid)
 def plausible(x):return hp(x)<=11 and max(shape(x))<=5 and (hp(x)<10 or max(shape(x))<=4) and (hp(x)<11 or len(x[o])>=2)
 for _ in range(1000):
    n=deal(rng.choice(nsh),npts,avail,attempts=150)
    if not n:continue
    rem=sorted(avail-cards(n),key=lambda c:(c[0],R.index(c[1])))
    for _ in range(250):
      east=set(rng.sample(rem,13));west=set(rem)-east
      E=[[r for r in R if (i,r) in east] for i in range(4)]
      O=[[r for r in R if (i,r) in west] for i in range(4)]
      if plausible(E) and plausible(O):return dict(Sud=h,Nord=n,Est=E,Ouest=O)
 raise RuntimeError(('second witness',fp(h),o,first,rebid))
def second(i,kind,h,o,first,rebid,ans,choices,why,t,rule,g=''):
 W=second_witness(h,o,first,rebid)
 q=form_comp(i,kind,h,seq('1'+suits[o],first,rebid),ans,choices,why,t,rule,W,g)
 q['prompt']='Quelle deuxième enchère en Sud ?'
 q['proof'].update({'HL':HL(h),'opening':'1'+suits[o],'response':first,'rebid':rebid})
 return q
def preference(i,sh,pts,o,first,m,t='practice',h=None,g=''):
 h=h or unique(sh,pts);L=shape(h);H=hp(h);f=suits.index(first[1:]);assert o!=f and m>o and m!=f and f<2
 assert H in (6,7,8,9) and L[f]>=4 and L[o]<=2
 if L[f]>=6:
    assert L[o]<=1 and L[m]<=2
    ans='2'+suits[f];why=f'{H} H, six cartes dans ta majeure de réponse et aucun fit encore établi. Répète-la à {ans} ; cette répétition simple est non forcing.'
 elif L[m]>=4:
    assert L[o]==1 and L[f]==4
    ans='Passe';why=f'{H} H, quatre cartes dans la seconde couleur de Nord, seulement une dans la première. Le bicolore économique n’est pas forcing : Passe permet de jouer ce fit connu.'
 else:
    assert L[o]==2 and L[m] in (2,3) and L[f]==4
    ans='2'+suits[o];why=f'{H} H, seulement deux cartes dans la première couleur et pas de fit franc dans la seconde. Reviens à {ans} par préférence ; cela ne promet pas trois cartes ni un fit de huit.'
 choices=['Passe','2'+suits[o],'2'+suits[f],'2SA','3'+suits[f]]
 return second(i,'secondPreference',h,o,first,'2'+suits[m],ans,choices,why,t,'second-preference',g)
def second_nt(i,sh,pts,o,first,rebid,t='practice',h=None,g=''):
 h=h or unique(sh,pts);L=shape(h);H=hp(h);f=suits.index(first[1:])
 assert o>=2 and f<2 and sorted(L)==[3,3,3,4] and L[f]==4
 if rebid=='1SA':
    assert H in (7,8,11,13,14)
    ans='Passe' if H<=8 else '2SA' if H==11 else '3SA'
    why=f'Nord a zoné sa main à 12–14 H réguliers sans fit majeur. Tu as {H} H et pas de majeure supplémentaire à rechercher. '+('La manche est trop lointaine : Passe.' if ans=='Passe' else 'Propose la manche à 2SA.' if ans=='2SA' else 'La force de manche est acquise : 3SA.')
    choices=['Passe','2SA','3SA','2'+suits[f]]
 else:
    assert rebid=='2SA' and H in (7,8,9)
    ans='3SA';why=f'Nord a montré 18–19 H réguliers, sans fit majeur. Avec {H} H et quatre cartes seulement dans ta majeure, le total permet la manche à Sans-Atout : 3SA.'
    choices=['Passe','3SA','3'+suits[f],'4'+suits[f]]
 return second(i,'secondContract',h,o,first,rebid,ans,choices,why,t,'second-nt',g)
def fit_delayed(i,sh,pts,o,first,rebid,t='practice',h=None,g=''):
 h=h or unique(sh,pts);L=shape(h);H=hp(h);assert max(L)<=4
 if rebid=='1♠':
    assert o>=2 and first=='1♥' and L[0]==L[1]==4 and sorted(L)==[2,3,4,4]
    m=0;HLD=H+sum(max(0,3-L[j]) for j in range(4) if j!=m);assert H in (7,8,9,12,13,14)
    ans=('2' if HLD<=10 else '4')+'♠'
    why=f'Nord vient de nommer quatre Piques ; tu en possèdes quatre également. Le fit est certain. {H} H et {HLD} HLD : '+('soutien simple à 2♠.' if HLD<=10 else 'conclus à la manche à 4♠.')
    choices=['Passe','1SA','2♠','3♠','4♠','2SA']
 else:
    assert o==1 and first=='1♠' and rebid in ('2♣','2♦') and L[1]==3 and L[0]==4 and H in (12,13,14)
    m=1;HLD=H+sum(max(0,3-L[j]) for j in range(4) if j!=m);assert HLD in (13,14,15)
    ans='4♥';why=f'Nord a confirmé une distribution au moins 5–4 ; avec tes trois Cœurs, huit atouts sont connus. {H} H, {HLD} HLD. Ta main dépassait la force du soutien simple ; tu as d’abord nommé tes Piques. Il est temps de fixer la manche : 4♥.'
    choices=['Passe','2♥','3♥','4♥','2SA','3SA']
 q=second(i,'delayedFit',h,o,first,rebid,ans,choices,why,t,'second-fit',g)
 q['proof']['HLD']=HLD;return q
def queen(a,j):
 b=[list(s) for s in a];low=[r for r in b[j] if hv[r]==0]
 if low and 'D' not in b[j]:b[j].remove(low[-1]);b[j].append('D');return [sorted(s,key=R.index) for s in b]
J=lambda *a,**k:build(jump,*a,**k)
PREF=lambda *a,**k:build(preference,*a,**k)
SNT=lambda *a,**k:build(second_nt,*a,**k)
DF=lambda *a,**k:build(fit_delayed,*a,**k)
def stop(h,m):return 'A' in h[m] or 'R' in h[m] and len(h[m])>=2 or 'D' in h[m] and len(h[m])>=3
def honors(h,m):return sum(hv[c] for c in h[m])
def stop_response(i,sh,pts,m,t='practice',h=None,g='',nostop=False):
 # 1D (1M), 2SA natural in this context, no fit or unannounced four-card major.
 # No-stop cases choose a natural forcing 2C with a strong five-card suit.
 h=h or unique(sh,pts,lambda x: (not honors(x,m) and quality(x,3)>=2 and any(c in x[3] for c in 'AR')) if nostop else stop(x,m) and not ('A' in x[m] and 'R' in x[m]))
 H=hp(h);L=shape(h);assert m in (0,1) and L[2]<=3 and max(L[:2])<=3
 if nostop:
    assert L[3]==5 and H>=13 and not honors(h,m)
    ans='2♣';why=f'{H} H mais pas d’arrêt à {suits[m]}. Annoncer SA exposerait le camp à la couleur d’intervention. Nomme les cinq Trèfles : ce changement de couleur est forcing.'
 else:
    assert sorted(L)==[3,3,3,4] and L[3]==4 and stop(h,m) and H in (11,13,14)
    ans='2SA' if H==11 else '3SA';why=f'{H} H, main régulière sans majeure quatrième ni fit assuré à Carreau, avec un arrêt à {suits[m]}. '+('Propose la manche à 2SA, naturel ici après une ouverture mineure.' if H==11 else 'Le total permet de proposer le contrat de manche à 3SA.')
 # physical witness: Nord opens 1D, Est naturally intervenes in five-card major, Ouest passes
 avail=deck-cards(h)
 for _ in range(1200):
    n=deal([2,3,5,3] if m==0 else [3,2,5,3],range(12,15),avail,attempts=150)
    if not n:continue
    e=deal(rng.choice(major(m)),range(8,13),avail-cards(n),lambda x:quality(x,m)>=2 and (any(c in x[m] for c in 'AR') or '10' in x[m]),350)
    if not e:continue
    rem=avail-cards(n)-cards(e); w=[[r for r in R if (j,r) in rem] for j in range(4)]
    if hp(w)<=8 and max(shape(w))<=5:break
 else:raise RuntimeError(('stop response witness',fp(h)))
 q=form_comp(i,'stoppers',h,auc(('Nord','1♦'),('Est','1'+suits[m])),ans,['Passe','2♣','2SA','3SA','3♦'],why,t,'stop-response',dict(Sud=h,Nord=n,Est=e,Ouest=w),g)
 return q
def support(i,sh,pts,m,t='practice',h=None,g=''):
 h=h or unique(sh,pts);H=hp(h);L=shape(h);assert L[m] in (3,4) and max(L)<=4
 HLD=H+sum(max(0,3-L[j]) for j in range(4) if j!=m)+2*(L[m]-3)
 assert HLD in (8,9,10,11,12) and (L[m]==3 or HLD>=11)
 ans='2'+suits[m] if HLD<=10 else '2SA' if L[m]==3 else '3'+suits[m]
 why=f'{H} H, {L[m]} atouts, {HLD} HLD. '+('Le soutien simple suffit : ' if HLD<=10 else 'Trois atouts seulement, proposition conventionnelle : ' if L[m]==3 else 'Quatre atouts et force de proposition : ')+ans+'.'
 q=form(i,'limitFit',h,resp('1'+suits[m]),ans,['Passe','2'+suits[m],'2SA','3'+suits[m],'4'+suits[m]],why,t,'limit-fit',major(m),range(12,15),group=g)
 q['proof']['HLD']=HLD;return q
def trial(i,sh,pts,m,t='practice',h=None,g='',responder=False):
 h=h or unique(sh,pts,lambda x:responder or not honors(x,shape(x).index(2)));H=hp(h);L=shape(h);s=suits[m]
 if responder:
    assert L[m]==3 and sorted(L)==[3,3,3,4] and H in (6,7,9,10)
    ans=('3' if H<=7 else '4')+s
    why=f'{H} HLD dans cette main sans courte avec trois atouts. Nord fait une invitation générale à 2SA : '+('minimum du soutien, refuse à '+ans+'.' if H<=7 else 'haut de la zone du soutien simple, accepte à '+ans+'.')
    q=form(i,'gameTrial',h,seq('1'+s,'2'+s,'2SA'),ans,['Passe','3'+s,'4'+s,'3SA'],why,t,'trial-response',major(m),[16],group=g)
 else:
    assert L[m]==5 and sorted(L)==[2,3,3,5] and H in (12,13,16,19)
    ans='Passe' if H<=13 else '2SA' if H==16 else '4'+s
    assert not honors(h,L.index(2))
    why=f'{H} H + 1 D = {H+1} HLD, cinq atouts et un petit doubleton. '+('Ouverture minimale : arrête-toi à 2'+s+'.' if H<=13 else 'La manche est possible mais pas certaine : interroge le partenaire par 2SA, essai généralisé.' if H==16 else 'Avec le minimum du soutien simple, la manche est déjà en vue : conclus à 4'+s+'.')
    q=form(i,'gameTrial',h,op('1'+s,'2'+s),ans,['Passe','2SA','3'+s,'4'+s,'3SA'],why,t,'trial-opener',[z for z in reg if z[m]==3 and sorted(z)==[3,3,3,4]],range(6,10),group=g)
 return q
def minorcontract(i,sh,pts,m,enemy,t='practice',h=None,g='',nostop=False):
 # Decision of strain, NOT a direct response or a new convention. The missing
 # facts are explicitly supplied as information already established at the table.
 h=h or unique(sh,pts,lambda x: quality(x,m)>=2 and all(stop(x,j) for j in range(4) if j!=m and j!=enemy) and (not honors(x,enemy) if nostop else stop(x,enemy)))
 H=hp(h);L=shape(h);assert m in (2,3) and enemy<2 and L[m]>=4 and max(L[:2])<=3 and H in (14,15,16,17)
 assert all(stop(h,j) for j in range(4) if j not in (m,enemy)) and quality(h,m)>=2
 assert (not honors(h,enemy) if nostop else stop(h,enemy))
 # East/West cards are not provided to pupils; partner confirmed six-card
 # plentiful minor, no stopper in enemy suit, no major fit, game values.
 ns=[z for z in itertools.permutations([6,3,2,2]) if z[m]==6 and z[enemy]==2]
 W=witness(h,ns,range(13,17),lambda n: not honors(n,enemy) and quality(n,m)>=1 and 'A' in n[m]+h[m] and 'R' in n[m]+h[m] and quality(n,m)+quality(h,m)>=3 and hp(n)+H>=28 and hp(n)+H<=31)
 ans='5'+suits[m] if nostop else '3SA'
 why=('Nord n’a pas d’arrêt à '+suits[enemy]+', toi non plus. Le danger est immédiat à Sans-Atout ; or le fit mineur long et les valeurs de manche sont établis : privilégie '+ans+'.' if nostop else 'Ton arrêt à '+suits[enemy]+' complète les autres tenues. Malgré le fit mineur, 3SA ne demande que neuf levées, contre onze en manche mineure : privilégie 3SA dans ce choix de contrat.')
 q=form_comp(i,'minorGame',h,['Sud : à toi d’ouvrir'],ans,['3SA','4'+suits[m],'5'+suits[m],'6'+suits[m]],why,t,'minor-contract',W,g)
 q['prompt']=f'Fit {suits[m]} long, manche acquise, Nord sans arrêt {suits[enemy]} : quel contrat viser ?'
 q['proof'].update({'minor':m,'danger':enemy,'goalOnly':True})
 return q
ST=lambda *a,**k:build(stop_response,*a,**k)
LF=lambda *a,**k:build(support,*a,**k)
TR=lambda *a,**k:build(trial,*a,**k)
MC=lambda *a,**k:build(minorcontract,*a,**k)
# Contrasts: two-point queen; move one small card to add fourth trump; three
# points king exchanged with a low card; one honor added into a missing stop.
st1,st2=pair([3,3,3,4],[11],lambda h:queen(h,3),lambda h:stop(h,0) and not ('A' in h[0] and 'R' in h[0]))
# 3 -> 4 trump adds 2 HLD; contrast same HLD by starting 8–? instead:
# use 10 H with one outside doubleton to maintain 11 HLD before transfer
# instead, construct 11 HLD for both by transferring a card from 3->4 from a doubleton? 
# we use 10 H (3-3-3-4) vs 12 H with one queen, both 3 trump.
lf1,lf2=pair([3,3,3,4],[9],lambda h:queen(h,3))
def king(a,j):
 b=[list(s) for s in a];low=[r for r in b[j] if hv[r]==0]
 if low and 'R' not in b[j]:b[j].remove(low[-1]);b[j].append('R');return [sorted(s,key=R.index) for s in b]
tr1,tr2=pair([5,3,3,2],[13],lambda h:king(h,1),lambda h:not honors(h,3))
mc1,mc2=pair([3,3,4,3],[14],lambda h:king(h,0),lambda h:not honors(h,0) and all(stop(h,j) for j in (1,3)) and quality(h,2)>=2)
lesson(36,'Arrêts à Sans-Atout','Reconnaître un arrêt utile et choisir une enchère naturelle adaptée.',[
 SNT([4,3,3,3],[11],3,'1♠','1SA','recall'),
 ST([3,3,3,4],[11],0,'guided',h=st1,g='ST36-zone'),ST([3,3,3,4],[13],0,'guided',h=st2,g='ST36-zone'),
 ST([3,3,3,4],[11],1),ST([3,3,3,4],[14],1),ST([2,3,3,5],[13],0,nostop=True),ST([3,2,3,5],[14],1,nostop=True),
 ST([3,3,3,4],[13],0),ST([3,3,3,4],[11],1),ST([2,3,3,5],[13],0,nostop=True),ST([3,3,3,4],[14],0)])
lesson(37,'Soutien limite et 2SA fitté','Distinguer le nombre d’atouts, la force et la proposition de manche.',[
 DF([4,4,3,2],[8],2,'1♥','1♠','recall'),
 LF([3,3,3,4],[9],0,'guided',h=lf1,g='LF37-force'),LF([3,3,3,4],[11],0,'guided',h=lf2,g='LF37-force'),
 LF([3,3,4,3],[11],1),LF([4,3,3,3],[9],0),LF([3,4,3,3],[10],1),LF([3,3,4,3],[8],1),
 LF([3,3,3,4],[12],1),LF([4,3,3,3],[10],0),LF([3,4,3,3],[9],1),LF([3,3,4,3],[10],0)])
lesson(38,'Enchères d’essai','Après un soutien simple, proposer la manche ou conclure en fonction des valeurs.',[
 LF([3,3,3,4],[8],1,'recall'),
 TR([5,3,3,2],[13],0,'guided',h=tr1,g='TR38-force'),TR([5,3,3,2],[16],0,'guided',h=tr2,g='TR38-force'),
 TR([3,5,3,2],[16],1),TR([3,5,2,3],[19],1),TR([3,3,3,4],[6],0,responder=True),TR([3,3,4,3],[10],1,responder=True),
 TR([5,3,2,3],[19],0),TR([3,5,3,2],[12],1),TR([3,3,4,3],[9],0,responder=True),TR([3,3,3,4],[7],1,responder=True)])
lesson(39,'Fit mineur ou 3SA','Préférer la manche à Sans-Atout quand les tenues le permettent.',[
 ST([3,3,3,4],[13],1,'recall'),
 MC([3,3,4,3],[14],2,0,'guided',h=mc1,g='MC39-stop',nostop=True),MC([3,3,4,3],[17],2,0,'guided',h=mc2,g='MC39-stop'),
 MC([3,3,3,4],[15],3,1),MC([3,2,3,5],[15],3,0,nostop=True),MC([2,3,5,3],[16],2,1),MC([3,3,4,3],[15],2,0,nostop=True),
 MC([3,3,3,4],[14],3,0),MC([2,3,3,5],[16],3,1,nostop=True),MC([3,3,4,3],[15],2,1),MC([3,3,3,4],[14],3,1,nostop=True)])
lesson(40,'Révision cumulative 8','Mélanger arrêts, soutiens, invitations, contrats de manche et fit compétitif.',[
 ST([3,3,3,4],[11],0,'review'),LF([3,3,4,3],[12],0,'review'),TR([3,5,3,2],[16],1,'review'),
 MC([3,3,4,3],[15],2,1,'review',nostop=True),CF([3,4,3,3],[8],3,0,'review'),DF([4,4,3,2],[12],2,'1♥','1♠','review'),
 ST([3,2,3,5],[13],1,'review',nostop=True),LF([4,3,3,3],[9],0,'review'),TR([3,3,3,4],[10],1,'review',responder=True),
 MC([3,3,3,4],[15],3,0,'review'),SNT([4,3,3,3],[13],2,'1♠','1SA','review'),TR([5,3,3,2],[12],0,'review')])
rem=[
 ST([3,3,3,4],[11],0,'remediation',g='ST36-zone'),ST([3,3,3,4],[13],0,'remediation',g='ST36-zone'),ST([3,3,3,4],[11],1,'remediation'),ST([2,3,3,5],[13],0,'remediation',nostop=True),ST([3,3,3,4],[14],1,'remediation'),
 LF([3,3,3,4],[9],0,'remediation',g='LF37-force'),LF([3,3,3,4],[11],0,'remediation',g='LF37-force'),LF([4,3,3,3],[9],0,'remediation'),LF([3,4,3,3],[10],1,'remediation'),LF([3,3,4,3],[12],1,'remediation'),
 TR([5,3,3,2],[12],0,'remediation',g='TR38-force'),TR([5,3,3,2],[16],0,'remediation',g='TR38-force'),TR([3,5,3,2],[19],1,'remediation'),TR([3,3,4,3],[6],1,'remediation',responder=True),TR([3,3,3,4],[10],0,'remediation',responder=True),
 MC([3,3,4,3],[14],2,0,'remediation',g='MC39-stop',nostop=True),MC([3,3,4,3],[17],2,0,'remediation',g='MC39-stop'),MC([3,3,3,4],[15],3,1,'remediation'),MC([3,2,3,5],[15],3,0,'remediation',nostop=True),MC([2,3,5,3],[16],2,1,'remediation')]
for i,b in enumerate(rem,1):D['remediation'].append(b(f'ORIG-CALL-V38-E99-{i:02d}'))
rng=random.Random(2912263641)
def viable_pass(x,o):return hp(x)<=11 and max(shape(x))<=5 and (hp(x)<10 or max(shape(x))<=4) and (hp(x)<11 or len(x[o])>=2)
for q in [q for s in D['sessions'][35:] for q in s['questions']]+D['remediation'][136:]:
 k=q['proof']['rule'];h=q['hand'];H=hp(h);W=proofs[q['id']]['witness']
 if k=='competitive-fit':
    enemy=suits.index(q['auction'][0][-1]);m=suits.index(q['auction'][1][-1])
    def strict(e):return hp(e)<=5 or hp(e)<=7 and max(shape(e))<=4 and len(e[1-m])<=3 and len(e[enemy])<=3
    if strict(W['Est']):continue
    avail=deck-cards(h)
    for _ in range(1500):
      n=deal(rng.choice(major(m)),range(10,15),avail,lambda x:quality(x,m)>=2 and any(c in x[m] for c in ('A','R')),350)
      if n:
        try:proofs[q['id']]['witness']=complete3(h,n,'Ouest',enemy,range(18,20),strict);break
        except RuntimeError:pass
    else:raise RuntimeError(('strict witness',q['id']))
 if not k.startswith('redemand-'):continue
 o=suits.index(q['proof']['opening'][1:]);reply=q['proof']['response']
 if all(viable_pass(W[x],o) for x in ('Ouest','Est')):continue
 avail=deck-cards(h);nsh=partner_shapes(o,reply);got=False
 for _ in range(500):
   n=deal(rng.choice(nsh),[8,9] if H<=14 else range(6,10),avail,attempts=200)
   if not n:continue
   rem=sorted(avail-cards(n),key=lambda c:(c[0],R.index(c[1])))
   for _ in range(300):
     east=set(rng.sample(rem,13));west=set(rem)-east
     E=[[r for r in R if (j,r) in east] for j in range(4)];O=[[r for r in R if (j,r) in west] for j in range(4)]
     if viable_pass(E,o) and viable_pass(O,o):proofs[q['id']]['witness']=dict(Sud=h,Nord=n,Est=E,Ouest=O);got=True;break
   if got:break
 if not got:raise RuntimeError(('redemand witness',q['id']))
D['schema']='QPJB2-ENCHERES-V3.8'
pathlib.Path(sys.argv[2]).write_text('window.QPJB2_ORIGINAL_B1='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
(P/'v38-witnesses.json').write_text(json.dumps({'seed':2912263640,'source_baseline_sha256':hashlib.sha256(raw.encode()).hexdigest(),'witnesses':proofs},ensure_ascii=False,indent=2))
print('New situations',len(proofs))
