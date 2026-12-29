"""Original new exercises S91–95, append-only. Witness deals never shown to pupils."""
import collections,itertools,random,json,hashlib,sys,pathlib
P=pathlib.Path(__file__).parent
raw=pathlib.Path(sys.argv[1]).read_text()
D=json.loads(raw.split('=',1)[1].strip().rstrip(';'))
assert len(D['sessions'])==90 and sum(len(s['questions']) for s in D['sessions'])==1013 and len(D['remediation'])==361
R=['A','R','D','V','10','9','8','7','6','5','4','3','2']; suits=['♠','♥','♦','♣']; hv=dict(zip(R,[4,3,2,1]+[0]*9))
deck={(i,r) for i in range(4) for r in R}; rng=random.Random(2912269195)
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
    q=dict(id=id,kind=kind,prompt='Quelle enchère en Sud ?',choices=opts,answer=answer,explain=explain,hand=h,auction=auction,proof={'rule':rule,'H':hp(h),'shape':shape(h),'contrast':group},origin={'method':'construction indépendante de zéro, tirage sous contraintes; aucun exercice externe','seed':2912269195,'ordinal':len(proofs)+1},teaching=teaching)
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
 origin=dict(method='construction indépendante de zéro, tirage sous contraintes; aucun exercice externe',seed=2912269195,ordinal=len(proofs)+1)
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
 D['sessions'].append(dict(number=n,title=title,goal=goal,questions=[b(f'ORIG-CALL-V49-E{n:02d}-{i:02d}') for i,b in enumerate(bs,1)]))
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
def support(i,sh,pts,m,t='practice',h=None,g=''):
 h=h or unique(sh,pts);H=hp(h);L=shape(h);assert L[m] in (3,4) and max(L)<=4
 HLD=H+sum(max(0,3-L[j]) for j in range(4) if j!=m)+2*(L[m]-3)
 assert HLD in (8,9,10,11,12) and (L[m]==3 or HLD>=11)
 ans='2'+suits[m] if HLD<=10 else '2SA' if L[m]==3 else '3'+suits[m]
 why=f'{H} H, {L[m]} atouts, {HLD} HLD. '+('Le soutien simple suffit : ' if HLD<=10 else 'Trois atouts seulement, proposition conventionnelle : ' if L[m]==3 else 'Quatre atouts et force de proposition : ')+ans+'.'
 q=form(i,'limitFit',h,resp('1'+suits[m]),ans,['Passe','2'+suits[m],'2SA','3'+suits[m],'4'+suits[m]],why,t,'limit-fit',major(m),range(12,15),group=g)
 q['proof']['HLD']=HLD;return q

LF=lambda *a,**k:build(support,*a,**k)
# The status-only activity deliberately asks the rules of the auction instead
# of scoring an arbitrary best continuation where several bids may be legal.
STATUS=['Non forcing','Forcing un tour','Auto-forcing','Forcing de manche']
def status(i,sh,pts,case,t='practice',h=None,g=''):
 h=h or unique(sh,pts,lambda x:case!='one' or quality(x,3)<=1);H=hp(h);L=shape(h)
 if case=='nf':
    assert L[0]==5 and H in (12,13,14)
    auction=op('1♠','1SA');ans='Non forcing';why='1SA est une réponse de recours non forcing dans QPJB. L’ouvreur peut passer ; il n’est pas obligé de redemander.'
    W=witness(h,[z for z in reg if z[0]==2],range(6,10))
 elif case=='auto':
    assert L[0]==5 and H in (12,13,14)
    auction=op('1♠','2♦');ans='Auto-forcing';why='Sans intervention, le changement de couleur naturel au palier 2 est auto-forcing : l’ouvreur doit reparler et le répondant s’engage également à reparler si le partenaire reste sous la manche.'
    W=witness(h,[z for z in itertools.permutations([6,3,2,2]) if z[2]==6 and z[0]==2],range(12,14))
 elif case=='one':
    assert L[0]==5 and H in (12,13,14)
    auction=auc(('Sud','1♠'),('Ouest','2♣'),('Nord','2♦'),('Est','Passe'));ans='Forcing un tour';why='Après l’intervention adverse, le changement de couleur libre de Nord est forcing un tour, mais non auto-forcing dans QPJB : Sud doit reparler ; Nord pourra parfois passer ensuite.'
    avail=deck-cards(h)
    for _ in range(1500):
      n=deal([2,3,6,2],range(9,12),avail,lambda x:quality(x,2)>=2,250)
      if not n:continue
      w=deal([2,3,2,6],range(10,14),avail-cards(n),lambda x:quality(x,3)>=2 and any(c in x[3] for c in 'AR'),300)
      if not w:continue
      rem=avail-cards(n)-cards(w);e=[[r for r in R if (j,r) in rem] for j in range(4)]
      if hp(e)<=7 and max(shape(e))<=5:break
    else:raise RuntimeError(('one-round witness',fp(h)))
    W=dict(Sud=h,Nord=n,Ouest=w,Est=e)
 elif case=='game':
    assert L[0]==4 and H in (6,7,8)
    auction=seq('1♥','1♠','3♣');ans='Forcing de manche';why='Le vrai bicolore à saut de Nord après une réponse au palier 1 impose la manche. Même un répondant faible doit poursuivre.'
    W=witness(h,[[1,5,3,4]],range(19,22))
 else:raise ValueError(case)
 q=form_comp(i,'forcingStatus',h,auction,ans,STATUS,why,t,'forcing-status-'+case,W,g)
 q['proof']['statusOnly']=True;q['prompt']='Quel est le statut précis de '+auction[-2].split(' : ')[1]+' ?'
 return q
def strong_major(m,mode):
 # Six top trumps and two side aces, plus a guarded side king: 8 immediate
 # winners, a ninth possible. For the game-forcing variant seven top trumps
 # and two side aces give nine immediate winners and two outside aces.
 sides=[j for j in range(4) if j!=m]
 if mode=='fi':
    for _ in range(1000):
      rng.shuffle(sides);A,B,C=sides;h=[[] for _ in range(4)]
      h[m]=R[:6];h[A]=['A']+rng.sample(R[4:],2);h[B]=['A']+rng.sample(R[4:],1);h[C]=['R']+rng.sample(R[4:],1)
      h=[sorted(x,key=R.index) for x in h]
      if fp(h) not in used:used.add(fp(h));return h
 elif mode=='fm':
    for _ in range(1000):
      rng.shuffle(sides);A,B,C=sides;h=[[] for _ in range(4)]
      h[m]=R[:7];h[A]=['A']+rng.sample(R[4:],1);h[B]=['A']+rng.sample(R[4:],1);h[C]=rng.sample(R[4:],2)
      h=[sorted(x,key=R.index) for x in h]
      if fp(h) not in used:used.add(fp(h));return h
 elif mode=='natural':
    for _ in range(1000):
      rng.shuffle(sides);A,B,C=sides;h=[[] for _ in range(4)]
      h[m]=R[:7];h[A]=['R']+rng.sample(R[4:],1);h[B]=rng.sample(R[4:],2);h[C]=rng.sample(R[4:],2)
      h=[sorted(x,key=R.index) for x in h]
      if fp(h) not in used:used.add(fp(h));return h
 raise RuntimeError(('strong major',m,mode))
def high_regular(sh,pts,pred=lambda h:True,exclude=set()):
 # draw cards independently with high-honor bias to make high H totals efficient;
 # uniformity of hands is not an educational goal, uniqueness is.
 av=deck-exclude
 for _ in range(100000):
    h=[]
    for j,k in enumerate(sh):
      pool=[r for r in R if (j,r) in av]; hand=[]
      if len(pool)<k:break
      for _ in range(k):
         x=rng.choices(pool,weights=[5 if r in 'ARDV' else 1 for r in pool])[0];pool.remove(x);hand.append(x)
      h.append(sorted(hand,key=R.index))
    if len(h)==4 and hp(h) in pts and pred(h):return h
 raise RuntimeError(('high regular',sh,pts))
def high_unique(sh,pts):
 h=high_regular(sh,pts,lambda x:fp(x) not in used);used.add(fp(h));return h
def complete_open(h):
 rem=sorted(deck-cards(h),key=lambda c:(c[0],R.index(c[1])));rng.shuffle(rem);W={'Sud':h}
 for idx,seat in enumerate(['Ouest','Nord','Est']):
  W[seat]=[[r for r in R if (j,r) in rem[idx*13:(idx+1)*13]] for j in range(4)]
 return W
def strong_open(i,sh,pts,t='practice',h=None,g='',m=None,mode=None):
 h=h or (strong_major(m,mode) if mode else high_unique(sh,pts));H=hp(h);L=shape(h)
 if mode:
    assert L[m] in (6,7)
    ans='2♣' if mode=='fi' else '2♦' if mode=='fm' else '1'+suits[m]
    why=f'{H} H, {HL(h)} HL et {L[m]} cartes maîtresses à {suits[m]}. '+('Deux As extérieurs et un Roi gardé : huit levées certaines de couleur et annexes, neuvième possible. 2♣ fort indéterminé.' if mode=='fi' else 'Deux As extérieurs donnent neuf levées immédiates et des levées de défense : 2♦ forcing de manche.' if mode=='fm' else 'La belle longueur ne suffit pas pour une ouverture forte : seulement treize H et aucune levée sûre de défense extérieure. Ouvre naturellement '+ans+'.')
 else:
    assert max(L[:2])<=4 and sorted(L)==[2,3,4,4] or sorted(L)==[3,3,3,4]
    ans='2SA' if H<=21 else '2♣' if H<=23 else '2♦'
    why=f'{H} H, main régulière sans majeure cinquième. '+('20–21 H : ouverture naturelle de 2SA.' if H<=21 else '22–23 H : ouvre 2♣ fort indéterminé, puis décris les SA.' if H<=23 else '24 H ou davantage : ouvre 2♦ forcing de manche.')
 q=form_comp(i,'strongOpen',h,['Sud : à toi d’ouvrir'],ans,['1♠','1♥','2♣','2♦','2SA'],why,t,'strong-opening',complete_open(h),g)
 q['proof'].update({'HL':HL(h),'strongMode':mode or 'regular','major':m});return q
def relay(i,sh,pts,t='practice',h=None,g='',redemand=False,m=None):
 if redemand:
    h=h or (strong_major(m,'fi') if m is not None else high_unique(sh,pts));H=hp(h)
    ans='2SA' if m is None else '2'+suits[m]
    why=(f'{H} H réguliers : décris ta zone 22–23 H par 2SA.' if m is None else f'{H} H, six cartes maîtresses à {suits[m]}, deux As extérieurs : annonce {ans}, redemande naturelle et non forcing.')
    q=form(i,'strongRelay',h,op('2♣','2♦'),ans,['Passe','2♥','2♠','2SA','3SA'],why,t,'relay-rebid',reg,range(0,7),group=g);q['proof']['major']=m;return q
 h=h or unique(sh,pts);H=hp(h);assert max(shape(h))<=4 and H<=7
 n=high_regular([3,3,4,3],range(22,24),exclude=cards(h));W=None
 # Then build feasible opponents without using generation knowledge in answers.
 rem=sorted(deck-cards(h)-cards(n),key=lambda c:(c[0],R.index(c[1])))
 for _ in range(100):
    e=set(rng.sample(rem,13));o=set(rem)-e;E=[[r for r in R if (j,r) in e] for j in range(4)];O=[[r for r in R if (j,r) in o] for j in range(4)]
    if all(hp(x)<=11 and max(shape(x))<=5 for x in (E,O)):W=dict(Sud=h,Nord=n,Est=E,Ouest=O);break
 assert W
 return form_comp(i,'strongRelay',h,resp('2♣'),'2♦',['Passe','2♦','2♥','2♠','2SA'],f'{H} H et aucune couleur exceptionnelle. 2♦ est le relais attendu : Nord doit préciser sa main. Ce n’est pas une annonce naturelle des Carreaux.',t,'relay-response',W,g)
def relay_end(i,sh,pts,m,t='practice',h=None,g=''):
 h=h or unique(sh,pts,lambda x:not any(c in R[:6] for c in x[m]) and all('A' not in ss for ss in x));H=hp(h);L=shape(h)
 assert (H in (0,1,2) and L[m]<=2) or (H in (6,7,8) and L[m]==3)
 # Opposite the strong major pattern, ensure no overlap with forced six
 # top trumps; thus responder has exactly small trumps.
 assert not any(c in R[:6] for c in h[m])
 n=None
 for _ in range(1000):
   candidate=strong_major(m,'fi')
   if not cards(candidate)&cards(h):n=candidate;break
 assert n
 rem=sorted(deck-cards(h)-cards(n),key=lambda c:(c[0],R.index(c[1])));rng.shuffle(rem)
 W={'Sud':h,'Nord':n}
 for idx,seat in enumerate(['Ouest','Est']):W[seat]=[[r for r in R if (j,r) in rem[idx*13:(idx+1)*13]] for j in range(4)]
 ans='Passe' if H<=2 else '4'+suits[m]
 why=f'{H} H, {L[m]} cartes dans la majeure nommée. '+('La redemande de 2M est non forcing : avec une main presque nulle, Passe.' if H<=2 else 'Trois atouts et suffisamment de valeurs en face de la main forte : conclus à la manche.')
 return form_comp(i,'strongRelay',h,seq('2♣','2♦','2'+suits[m]),ans,['Passe','2SA','3'+suits[m],'4'+suits[m]],why,t,'relay-end',W,g)
def ace_answer(i,sh,pts,aces,t='practice',h=None,g='',twoKings=False):
 aset=set(aces)
 h=h or unique(sh,pts,lambda x:{j for j in range(4) if 'A' in x[j]}==aset and (sum('R' in ss for ss in x)==2 if twoKings else len(aset)>0 or hp(x)>=8 or sum('R' in ss for ss in x)<2))
 H=hp(h);K=sum('R' in ss for ss in h);assert {j for j in range(4) if 'A' in h[j]}==aset
 if not aset:
    ans='2SA' if H>=8 or K>=2 else '2♥';why=f'Aucun As, {H} H et {K} Roi'+('s' if K!=1 else '')+'. '+('Le seuil de 8 H ou les deux Rois justifient 2SA.' if ans=='2SA' else 'Moins de 8 H et pas deux Rois : réponse négative 2♥.')
 elif len(aset)==1:
    a=next(iter(aset));ans='2♠' if a<2 else '3'+suits[a];why='Un seul As, '+('dans une majeure : 2♠.' if a<2 else 'à '+suits[a]+' : '+ans+'.')
 else:
    assert len(aset)==2
    ans='3♥' if aset in ({0,3},{1,2}) else '3♠' if aset in ({0,1},{2,3}) else '3SA'
    why='Deux As : '+('même couleur (rouges ou noirs), 3♥.' if ans=='3♥' else 'même rang de couleur (deux majeures ou deux mineures), 3♠.' if ans=='3♠' else 'une majeure et une mineure de couleurs différentes, 3SA.')
 # regular 24+ H opening witness, no overlap
 n=high_regular([3,3,4,3],range(24,28),exclude=cards(h));rem=sorted(deck-cards(h)-cards(n),key=lambda c:(c[0],R.index(c[1])));rng.shuffle(rem)
 W={'Sud':h,'Nord':n}
 for idx,seat in enumerate(['Ouest','Est']):W[seat]=[[r for r in R if (j,r) in rem[idx*13:(idx+1)*13]] for j in range(4)]
 return form_comp(i,'forcingGame',h,resp('2♦'),ans,['Passe','2♥','2♠','2SA','3♣','3♦','3♥','3♠','3SA'],why,t,'fm-response',W,g)
STAT=lambda *a,**k:build(status,*a,**k)
SO=lambda *a,**k:build(strong_open,*a,**k)
RL=lambda *a,**k:build(relay,*a,**k)
RE=lambda *a,**k:build(relay_end,*a,**k)
FA=lambda *a,**k:build(ace_answer,*a,**k)
# keep one-card contrast for status; second hand must have same fall within H
# use moving a low card from diamonds to clubs, so H doesn't change.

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
TR=lambda *a,**k:build(trial,*a,**k)
MC=lambda *a,**k:build(minorcontract,*a,**k)
def strong_nt_suite(i,sh,pts,o,m,t='practice',h=None,g=''):
 h=h or unique(sh,pts);H=hp(h);L=shape(h);s=suits[m];other=5-o
 assert o>=2 and m<2 and L[m] in (4,5,6) and L[1-m]<=3 and H in (7,8,9,10,11,12)
 if L[m]==4:
    assert sorted(L)==[3,3,3,4] and H<=10;ans='3SA';why='Quatre cartes seulement dans la majeure, pas de fit majeur possible ici ; avec la force de manche, conclus à 3SA.'
 elif L[m]==5:
    assert sorted(L)==[2,3,3,5] and H<=10;ans='3'+suits[other];why=f'Cinq cartes à {s} : un fit 5–3 est possible. Le relais dans l’autre mineure, {ans}, demande si Nord possède trois cartes. Il ne promet pas naturellement cette mineure.'
 else:
    assert sorted(L)==[2,2,3,6] and H in (7,8,11,12)
    ans=('4' if H<=8 else '3')+s;why=f'Six cartes à {s}, Nord en garantit au moins deux avec sa main régulière. '+('Le fit est certain et la manche suffit : conclus à '+ans+'.' if H<=8 else 'Avec des valeurs supplémentaires et le fit garanti, la répétition à '+ans+' est forcing et garde la recherche de chelem ouverte.')
 q=second(i,'strongNTSuite',h,o,'1'+s,'2SA',ans,['Passe','3'+suits[o],'3'+suits[other],'3'+s,'3SA','4'+s],f'{H} H. '+why,t,'strong-nt-suite',g);return q
def quantitative(i,sh,pts,level,t='practice',h=None,g='',opener=False):
 h=h or unique(sh,pts);H=hp(h);L=shape(h);assert sorted(L)==[3,3,3,4] and max(L[:2])<=3
 opening=str(level)+'SA'
 if opener:
    assert H in ((15,17) if level==1 else (20,21))
    ans='6SA' if H in (17,21) else 'Passe'
    why=f'{H} H. 4SA est ici une invitation quantitative, pas une demande d’As. '+('Maximum de ta zone : accepte le petit chelem à 6SA.' if ans=='6SA' else 'Minimum de ta zone : refuse en passant.')
    q=form(i,'quantitative',h,op(opening,'4SA'),ans,['Passe','5SA','6SA','7SA'],why,t,'quant-opener',[z for z in reg if sorted(z)==[3,3,3,4] and max(z[:2])<=3],[17] if level==1 else [12],group=g)
 else:
    assert H in ((15,17,18) if level==1 else (11,12,14))
    ans='3SA' if H in (15,11) else '4SA' if H in (17,12) else '6SA'
    why=f'{H} H réguliers sans majeure à rechercher. Nord a {15 if level==1 else 20}–{17 if level==1 else 21} H. '+('La force est suffisante pour la manche, pas pour proposer un chelem : 3SA.' if ans=='3SA' else 'Le petit chelem dépend du maximum de Nord : propose par 4SA quantitatif, sans demander les As.' if ans=='4SA' else 'Le total minimum atteint 33 H : conclus au petit chelem à 6SA dans les cas francs.')
    q=form(i,'quantitative',h,resp(opening),ans,['Passe','3SA','4SA','6SA','7SA'],why,t,'quant-response',[z for z in reg if sorted(z)==[3,3,3,4] and max(z[:2])<=3],range(15,18) if level==1 else range(20,22),group=g)
 return q
def choose_strain(i,sh,pts,m,t='practice',h=None,g='',method='texas'):
 h=h or unique(sh,pts);H=hp(h);L=shape(h);s=suits[m]
 if method=='texas':
    assert sorted(L) in ([2,3,4,4],[3,3,3,4]) and L[m] in (2,3) and max(L[:2])<=4 and H in (15,16,17)
    assert L[1-m]<=3 # No complication of an undiscovered second major.
    transfer='2♥' if m==0 else '2♦'
    auction=op('1SA',transfer)+auc(('Sud','2'+s),('Ouest','Passe'),('Nord','3SA'),('Est','Passe'))
    ans='4'+s if L[m]==3 else 'Passe'
    why=f'{L[m]} cartes à {s}, Nord en garantit cinq et propose la manche à 3SA. '+('Fit de huit : préfère la manche majeure.' if L[m]==3 else 'Seulement sept cartes connues : accepte 3SA.')
    q=form(i,'chooseStrain',h,auction,ans,['Passe','4'+s,'4SA','6SA'],why,t,'strain-texas',[z for z in itertools.permutations([5,3,3,2]) if z[m]==5],range(10,13),group=g)
 elif method=='relay':
    # 1m–1M–2SA–3other minor; no second four-card major, response only 3M or 3SA.
    assert sorted(L) in ([2,3,4,4],[3,3,3,4]) and L[m] in (2,3) and L[1-m]<=3 and H in (18,19)
    o=2 if L[2]>=L[3] else 3;assert L[o]==4
    other=5-o
    auction=op('1'+suits[o],'1'+s)+auc(('Sud','2SA'),('Ouest','Passe'),('Nord','3'+suits[other]),('Est','Passe'))
    ans='3'+s if L[m]==3 else '3SA'
    why=f'Le relais à 3{suits[other]} demande si tu as trois cartes dans la majeure de réponse. '+('Tu en as trois : annonce '+ans+' pour révéler le fit.' if L[m]==3 else 'Tu n’en as que deux et pas quatre dans l’autre majeure : annonce 3SA.')
    q=form(i,'chooseStrain',h,auction,ans,['Passe','3'+s,'3SA','4'+s],why,t,'strain-relay',[z for z in itertools.permutations([5,3,3,2]) if z[m]==5],range(7,11),group=g)
 else:raise ValueError(method)
 q['proof']['major']=m;return q
def linked_pair(family,tag,rolepts=None):
 # One physical deal, two consecutive decisions. For the perspective change
 # rotate the whole deal by 180 degrees, never duplicate a displayed hand.
 if family=='ntopen':
    h=unique([3,3,4,3],[16]);W=witness(h,[[3,3,3,4]],range(8,10));n=W['Nord']
    a1=['Sud : à toi d’ouvrir'];b1='1SA';c1=['Passe','1♣','1♦','1SA','2SA'];e1=f'{hp(h)} H, réguliers sans majeure cinquième : 1SA.'
    a2=resp('1SA');b2='2SA';c2=['Passe','2♣','2SA','3SA'];e2=f'{hp(n)} H réguliers sans majeure quatrième : 2SA propose la manche.'
 elif family=='majorfit':
    h=unique([5,3,3,2],[13]);W=witness(h,[[3,3,4,3]],range(7,10));n=W['Nord']
    a1=['Sud : à toi d’ouvrir'];b1='1♠';c1=['Passe','1♥','1♠','1SA','2♠'];e1=f'{hp(h)} H et cinq Piques : ouverture naturelle de 1♠.'
    a2=resp('1♠');b2='2♠';c2=['Passe','1SA','2♠','2SA','3♠'];e2=f'{hp(n)} H, trois Piques, fit de huit cartes : soutien simple.'
 elif family=='ntrebid':
    h=unique([3,3,4,3],[13]);W=witness(h,[[4,3,3,3]],[11]);n=W['Nord']
    a1=op('1♦','1♠');b1='1SA';c1=['Passe','1SA','2♦','2SA','2♠'];e1=f'{hp(h)} H réguliers, sans quatre Piques ni autre majeure quatrième : redemande de 1SA, 12–14 H.'
    a2=seq('1♦','1♠','1SA');b2='2SA';c2=['Passe','2♠','2SA','3SA'];e2=f'{hp(n)} H réguliers, quatre Piques seulement. 2SA invite à la manche.'
 elif family=='strongrebid':
    h=high_unique([3,3,3,4],[18]);W=witness(h,[[4,3,3,3]],[8]);n=W['Nord']
    a1=op('1♣','1♠');b1='2SA';c1=['Passe','1SA','2♣','2SA','3SA'];e1=f'{hp(h)} H réguliers, pas de fit majeur : 2SA à saut montre 18–19 H.'
    a2=seq('1♣','1♠','2SA');b2='3SA';c2=['Passe','3♠','3SA','4♠'];e2=f'{hp(n)} H et quatre Piques seulement : la force de manche est acquise, 3SA.'
 elif family=='economic':
    h=unique([2,5,2,4],[13]);W=witness(h,[[4,2,4,3]],[7]);n=W['Nord']
    a1=op('1♥','1♠');b1='2♣';c1=['Passe','1SA','2♣','2♥','2♠'];e1='Cinq Cœurs et quatre Trèfles : 2♣ économique, Nord pourra revenir à 2♥ sans monter.'
    a2=seq('1♥','1♠','2♣');b2='2♥';c2=['Passe','2♥','2♠','2SA','3♣'];e2='Deux Cœurs seulement et pas de fit franc à Trèfle : préfère 2♥, sans garantir huit atouts.'
 else:raise ValueError(family)
 assert fp(n) not in used
 used.add(fp(n));W2={'Sud':n,'Nord':h,'Est':W['Ouest'],'Ouest':W['Est']}
 def q(i,second_side,t):
    hand,auction,ans,options,why,world=(n,a2,b2,c2,e2,W2) if second_side else (h,a1,b1,c1,e1,W)
    out=form_comp(i,'sequenceBuild',hand,auction,ans,options,why,t,'linked-'+family,world,'SEQ49-'+family)
    out['proof'].update({'linkedSequence':tag,'step':2 if second_side else 1,'family':family})
    out['prompt']=(f'Donne {tag} · 2/2 : à toi, dans l’autre main.' if second_side else f'Donne {tag} · 1/2 : quelle est ton enchère ?')
    if t=='remediation':out['prompt']='Nouvelle situation : quelle enchère ?';out['proof']['standalone']=True
    return out
 return q
SN=lambda *a,**k:build(strong_nt_suite,*a,**k)
QT=lambda *a,**k:build(quantitative,*a,**k)
CS=lambda *a,**k:build(choose_strain,*a,**k)
VUL={'favorable':'NS non vulnérables, EO vulnérables','defavorable':'NS vulnérables, EO non vulnérables','equal-nv':'Personne vulnérable','equal-v':'Tous vulnérables'}
def top(h,m):return sum(c in 'ARD' for c in h[m])
def long_good(h,m):return quality(h,m)>=2 and any(c in h[m] for c in 'AR') and any(c in h[m] for c in ('10','9','8'))
def enemy_open(h,m,pts=range(12,15),ncheck=lambda n:True):
 # 1M major five; a 1m has actually four or five with no major fifth.
 avail=deck-cards(h);nsh=major(m) if m<2 else [z for z in reg if z[m]==4 and max(z[:2])<=3 and (z[m]>z[5-m] or m==2 and z[m]==z[5-m])]
 for _ in range(500):
    e=deal(rng.choice(nsh),pts,avail,ncheck,350)
    if not e:continue
    rem=sorted(avail-cards(e),key=lambda c:(c[0],R.index(c[1])));rng.shuffle(rem)
    W={'Sud':h,'Est':e}
    for idx,seat in enumerate(['Ouest','Nord']):W[seat]=[[r for r in R if (j,r) in rem[idx*13:(idx+1)*13]] for j in range(4)]
    return W
 raise RuntimeError(('opponent opener',fp(h),m))
def competition_question(i,kind,h,auction,ans,options,why,t,rule,W,vul,g='',extra=''):
 q=form_comp(i,kind,h,auction,ans,options,why,t,rule,W,g)
 q['proof'].update({'competitiveContext':True,'vulnerability':vul})
 q['prompt']=(extra+' ' if extra else '')+'Quelle enchère ?'
 return q
def overcall(i,sh,pts,enemy,m,vul,t='practice',h=None,g='',level=1,good=True):
 h=h or unique(sh,pts,lambda x: long_good(x,m) and (len(x[m])==6 or level==1 or all(c in x[m] for c in 'ARDV')) if good else quality(x,m)<=1 and not any(c in x[m] for c in 'AR'));H=hp(h);L=shape(h)
 assert enemy!=m and (m<enemy if level==1 else m>enemy) and L[m] in (5,6)
 assert sorted(L)==([2,3,3,5] if L[m]==5 else [2,2,3,6])
 if good:
    assert long_good(h,m)
    if level==1:assert H in (8,9,10,11,12,13) and (H>=10 or vul in ('favorable','equal-nv'))
    else:assert H in (11,12,13,14) and (L[m]==6 or all(c in h[m] for c in 'ARDV'))
    ans=str(level)+suits[m];why=f'{H} H, {HL(h)} HL et {L[m]} belles cartes à {suits[m]}. '+('La qualité de la couleur et le contexte '+('favorable' if vul=='favorable' else 'de vulnérabilité')+' permettent de parler au palier 1.' if level==1 else 'Au palier 2, la couleur est suffisamment solide et la force suffisante pour assumer la hauteur du contrat.')
 else:
    assert H<=9 and quality(h,m)<=1 and not any(c in h[m] for c in 'AR')
    ans='Passe';why=f'{H} H et {L[m]} cartes peu solides à {suits[m]}. '+('Même au palier 1, la force et la qualité ne suffisent pas, surtout vulnérable.' if level==1 else 'Au palier 2, une longue pauvre et une force insuffisante ne justifient pas de s’exposer, particulièrement vulnérable.')
 W=enemy_open(h,enemy);options=['Passe',str(level)+suits[m],'1SA','X']
 q=competition_question(i,'naturalOvercall1' if level==1 else 'naturalOvercall2',h,auc(('Est','1'+suits[enemy])),ans,options,why,t,'overcall-'+str(level),W,vul,g);q['proof'].update({'enemy':enemy,'suit':m,'good':good,'HL':HL(h)});return q
def over_nt(i,sh,pts,enemy,vul,t='practice',h=None,g='',good=True,hasStop=False):
 def fit(x):
    L=shape(x)
    if good or hasStop:
      # Extra caution over fifth major: A-D or A-R in the named suit.
      return ('A' in x[enemy] and (enemy>=2 or any(c in x[enemy] for c in 'RD')))
    return not any(c in x[enemy] for c in 'ARDV')
 h=h or unique(sh,pts,fit);H=hp(h);L=shape(h)
 assert L[enemy]==4 and sorted(L)==[3,3,3,4] and max(L)<=4
 if good:
    assert H in (16,17,18) and fit(h);ans='1SA';why=f'{H} H, jeu régulier, arrêt net à {suits[enemy]}. L’intervention naturelle de 1SA est plus forte que son ouverture : zone 16–18 H.'
 elif hasStop:
    assert H in (14,15) and fit(h);ans='Passe';why=f'{H} H malgré une bonne tenue à {suits[enemy]}. L’intervention de 1SA exige 16–18 H, pas la zone d’ouverture de 1SA. Pas de courte ni de longue à annoncer : Passe.'
 else:
    assert H in (14,15,16,17) and not any(c in h[enemy] for c in 'ARDV');ans='Passe';why=f'{H} H, jeu régulier mais quatre petites cartes dans la couleur d’ouverture adverse. Pas d’arrêt pour intervenir à 1SA, ni de courte pour un contre d’appel, ni de longue à annoncer : Passe.'
 W=enemy_open(h,enemy)
 other=next(j for j in range(4) if j!=enemy and j<2)
 # enumerate only bids that outrank the opponent's opening
 b=('1' if other<enemy else '2')+suits[other]
 q=competition_question(i,'naturalOvercallNT',h,auc(('Est','1'+suits[enemy])),ans,['Passe','1SA','X',b],why,t,'overcall-nt',W,vul,g);q['proof'].update({'enemy':enemy,'good':good,'hasStop':hasStop});return q
def takeout(i,sh,pts,enemy,vul,t='practice',h=None,g='',good=True,strong=False):
 h=h or unique(sh,pts);H=hp(h);L=shape(h)
 assert enemy<2
 if strong:
    assert H==19 and L[enemy]==4 and sorted(L)==[3,3,3,4];ans='X';why=f'{H} H. La zone de 1SA en intervention s’arrête à 18 H. Avec cette force, un Contre d’abord est possible même sans courte adverse ; tu décriras ta main ensuite. Ce Contre est d’appel/fort, pas punitif.'
 elif good:
    assert L[enemy]==1 and L[1-enemy]==4 and sorted(L)==[1,4,4,4] and 12<=H<=15
    ans='X';why=f'{H} H, singleton à {suits[enemy]}, quatre cartes dans chaque couleur restante, dont l’autre majeure. Contre d’appel : demande à Nord de choisir sa couleur.'
 else:
    assert L[enemy]==4 and sorted(L)==[3,3,3,4] and 11<=H<=13
    ans='Passe';why=f'{H} H et quatre cartes dans la couleur adverse. Ni courte à {suits[enemy]}, ni majeure quatrième annexe, ni force suffisante pour 1SA : Passe. Ne contre pas pour punir l’ouverture à la couleur.'
 W=enemy_open(h,enemy);b=('1' if 1-enemy<enemy else '2')+suits[1-enemy]
 q=competition_question(i,'counterIntent',h,auc(('Est','1'+suits[enemy])),ans,['Passe','X','1SA',b],why,t,'takeout-select',W,vul,g);q['proof'].update({'enemy':enemy,'good':good,'strong':strong});return q
def landy_world(h,opener=False):
 # Our side 1SA regular and 11–12 H responder; opponents' Landy 5/4 is
 # explicitly stated, not imported as default defense on adverse 1SA.
 H=hp(h);L=shape(h);avail=deck-cards(h)
 if opener:
    assert H in (15,16,17) and sorted(L)==[3,3,3,4]
    nsh=[[4,3,3,3],[3,4,3,3]];npts=range(11,13)
    cond=lambda n:quality(n,0)>=2 and quality(n,1)>=1 and sum(hv[c] for c in n[0]+n[1])>=7
 else:
    assert H in (11,12) and sorted(L)==[3,3,3,4] and max(L[:2])==4
    nsh=[[3,3,4,3],[3,3,3,4]];npts=range(15,18);cond=lambda n:True
 for _ in range(1800):
    n=deal(rng.choice(nsh),npts,avail,cond,250)
    if not n:continue
    e=deal(rng.choice([[5,4,2,2],[4,5,2,2],[5,4,3,1],[4,5,1,3]]),range(8,12),avail-cards(n),lambda x:quality(x,0)>=1 and quality(x,1)>=1,250)
    if not e:continue
    rem=avail-cards(n)-cards(e);o=[[r for r in R if (j,r) in rem] for j in range(4)]
    if opener:
       # Opponents swap on perspective: Ouest made Landy; Est passes.
       if hp(o)<=6:return dict(Sud=h,Nord=n,Ouest=e,Est=o)
    else:return dict(Sud=h,Nord=n,Est=e,Ouest=o)
 raise RuntimeError(('landy witness',fp(h),opener))
def penalty(i,sh,pts,vul,t='practice',h=None,g=''):
 h=h or unique(sh,pts,lambda x:quality(x,0)>=2 and quality(x,1)>=1 and sum(hv[c] for c in x[0]+x[1])>=7);H=hp(h)
 assert H in (11,12) and vul=='favorable'
 W=landy_world(h)
 why=f'{H} H avec des honneurs dans les deux majeures annoncées par le Landy adverse. Dans l’accord QPJB, le Contre exprime une volonté punitive, les adversaires sont vulnérables. Il annonce du jeu et prépare la sanction de leur refuge, pas forcément de jouer exactement 2♣ contré.'
 q=competition_question(i,'counterIntent',h,auc(('Nord','1SA'),('Est','2♣')),'X',['Passe','X','2SA','3SA'],why,t,'penalty-select',W,vul,g,extra='2♣ adverse : Landy (deux majeures).')
 return q
def counter_status(i,sh,pts,case,vul,t='practice',h=None,g=''):
 h=h or unique(sh,pts,lambda x:case=='takeout' or all(quality(x,j)<=1 for j in (0,1)));H=hp(h);L=shape(h);assert H in (15,16)
 if case=='takeout':
    # Opponent Ouest opens 1H, our partner doubles directly. H15 only allows
    # a real 12+12 witness (40 H total); no hidden alternative defense.
    assert H==15
    avail=deck-cards(h)
    for _ in range(2000):
      n=deal([4,1,4,4],range(12,14),avail,attempts=150)
      if not n:continue
      w=deal([3,5,3,2],range(12,14),avail-cards(n),attempts=150)
      if not w:continue
      rem=avail-cards(n)-cards(w);e=[[r for r in R if (j,r) in rem] for j in range(4)]
      if hp(e)<=1:break
    else:raise RuntimeError(('counter status witness',fp(h)))
    W=dict(Sud=h,Nord=n,Ouest=w,Est=e)
    auction=auc(('Ouest','1♥'),('Nord','X'),('Est','Passe'));ans='Contre d’appel';why='Le Contre direct de l’ouverture naturelle à 1♥ est d’appel dans ce contexte. Nord demande une couleur, il ne souhaite pas sanctionner 1♥.'
    extra=''
 else:
    assert case=='penalty'
    W=landy_world(h,True)
    auction=auc(('Sud','1SA'),('Ouest','2♣'),('Nord','X'),('Est','Passe'));ans='Contre punitif';why='Après le Landy sur notre 1SA, QPJB emploie le Contre à volonté punitive : Nord montre du jeu pour sanctionner la couleur où les adversaires chercheront refuge. Il ne demande pas une nouvelle couleur.'
    extra='2♣ adverse = Landy (deux majeures). '
 q=form_comp(i,'counterIntent',h,auction,ans,['Contre d’appel','Contre punitif'],why,t,'counter-status-'+case,W,g)
 q['proof'].update({'competitiveContext':True,'vulnerability':vul,'statusOnly':True,'counterStatus':True})
 q['prompt']=extra+'Quelle est l’intention du Contre de Nord ?'
 return q
OV=lambda *a,**k:build(overcall,*a,**k)
ON=lambda *a,**k:build(over_nt,*a,**k)
TO=lambda *a,**k:build(takeout,*a,**k)
PE=lambda *a,**k:build(penalty,*a,**k)
CT=lambda *a,**k:build(counter_status,*a,**k)
# Three true one-card contrasts (quality, height, stopper); double intention
# contrast has similar shape/force and different context, no copied hand.
# New material uses explicit auctions and independent four-seat witness worlds.
def pool_hand(a):
 return [[r for r in R if (j,r) in a] for j in range(4)]
def wc(h,ns,np,es,ep,ws,wp,nc=lambda x:True,ec=lambda x:True,wc=lambda x:True):
 avail=deck-cards(h);hsh=shape(h);wh=set(tuple(x) for x in ws);comb=[]
 for nshape in set(ns):
  for eshape in set(es):
   wr=tuple(13-hsh[j]-nshape[j]-eshape[j] for j in range(4))
   if wr in wh:comb.append((nshape,eshape))
 assert comb,(hsh,ns,es,ws)
 for _ in range(3000):
  nshape,eshape=rng.choice(comb)
  n=deal(nshape,np,avail,nc,60)
  if not n:continue
  ar=avail-cards(n)
  ep2=[x for x in ep if 40-hp(h)-hp(n)-x in wp]
  if not ep2:continue
  for _ in range(12):
   e=deal(eshape,ep2,ar,ec,30)
   if not e:continue
   w=pool_hand(ar-cards(e))
   if wc(w):return dict(Sud=h,Nord=n,Est=e,Ouest=w)
 raise RuntimeError(('world',fp(h),len(comb),np,ep,wp))

allsh=[s for s in itertools.product(range(8),repeat=4) if sum(s)==13]
passsh=[s for s in allsh if max(s)<=5]
def shp(m,n,maximum=7):return [s for s in allsh if s[m]==n and max(s)<=maximum]
def fitval(h,m):return hp(h)+sum(max(0,3-len(h[j])) for j in range(4) if j!=m)+max(0,len(h[m])-3)*2
def stopper(h,j):return 'A' in h[j] or ('R' in h[j] and len(h[j])>=2) or ('D' in h[j] and len(h[j])>=3)
def good(h,m):return quality(h,m)>=2 and any(c in h[m] for c in ('A','R'))
def standard(i,kind,h,a,ans,opts,why,t,k,W,g='',extra={}):
 q=form_comp(i,kind,h,a,ans,opts,why,t,k,W,g)
 q['proof'].update(dict(competitiveContext=True,vulnerability='equal-nv',**extra))
 return q
# We fix the unambiguous (1m)-1M-(Passe) structure; no specific
# narrow SEF/QPJB zone beyond the cases shown is asserted.
def answerover(i,mode,m,sh,pts,t='practice',h=None,g=''):
 e=3 if m==1 else 2
 other=1-m
 pred=lambda h:(len(h[m])==3 and 7<=hp(h)<=9) if mode=='fit' else (len(h[m])<=2 and hp(h)<=4 and max(shape(h))<=4) if mode=='pass' else (len(h[m])<=2 and len(h[other])>=5 and good(h,other) and hp(h)>=12)
 h=h or unique(sh,pts,lambda h:pred(h) and not ('A' in h[m] and 'R' in h[m]) and quality(h,m)<=2);assert pred(h)
 W=wc(h,major(m),range(10,16),passsh,range(0,8),[z for z in shp(e,4,5) if z[5-e] <= (4 if e==2 else 3)],range(12,21),lambda n:good(n,m),lambda east:(len(east[e])<=2 or hp(east)<=4) and (hp(east)<=4 or max(shape(east)[:2])<=4),lambda w:max(shape(w)[:2])<=4 and (hp(w) not in range(15,18) or sorted(shape(w))==[1,4,4,4]))
 a=auc(('Ouest','1'+suits[e]),('Nord','1'+suits[m]),('Est','Passe'))
 ans='2'+suits[m] if mode=='fit' else 'Passe' if mode=='pass' else ('1♠' if other==0 else '2♥')
 if mode=='fit':why=f'{hp(h)} H et trois atouts : Nord a au moins cinq cartes. Le soutien simple à {ans} montre ce fit sans ambition de manche certaine.'
 elif mode=='pass':why=f'{hp(h)} H, deux atouts au plus et pas de longue couleur à proposer : Passe sur l’intervention du partenaire.'
 else:why=f'{hp(h)} H, {sh[other]} belles cartes à {suits[other]} et pas de fit. Nomme naturellement cette couleur par {ans} pour rechercher le meilleur contrat.'
 opts=['Passe','2'+suits[m],('1♠' if other==0 else '2♥'),'1SA','3'+suits[m]]
 return standard(i,'overcallResponse',h,a,ans,opts,why,t,'overcall-answer-'+mode,W,g,dict(intervened=m,enemy=e))
# On replies to a takeout double, natural forced vs voluntary.
def answerx(i,mode,m,sh,pts,t='practice',h=None,g=''):
 e=2;assert m in (0,1)
 pred=lambda h:len(h[m])>=4 and len(h[1-m])<=3 and (hp(h)<=6 if mode=='weak' else 8<=hp(h)<=9 if mode=='jump' else hp(h)<=3 and len(h[m])==4 if mode=='freepass' else 8<=hp(h)<=10 and len(h[m])==5)
 h=h or unique(sh,pts,pred);assert pred(h)
 free=mode in ('freepass','freecall')
 W=wc(h,[(4,4,1,4)],range(12,18),[(3,2,4,4),(2,3,4,4),(3,3,4,3),(2,2,5,4)] if free else passsh,range(6,10) if free else range(0,7),shp(e,5,5),range(12,21),lambda n:True,lambda east:len(east[e])>=3 if free else hp(east)<=4 or (len(east[2])<=2 and max(shape(east)[:2])<=4),lambda w:max(shape(w)[:2])<=4)
 a=auc(('Ouest','1♦'),('Nord','X'),('Est','2♦' if free else 'Passe'))
 l='1' if not free else '2'
 ans='Passe' if mode=='freepass' else '2'+suits[m] if mode in ('jump','freecall') else '1'+suits[m]
 why=(f'{hp(h)} H : sans enchère d’Est, il faut dégager le Contre. Avec quatre cartes ou plus à {suits[m]}, réponds au plus bas.' if mode=='weak' else f'{hp(h)} H avec quatre {suits[m]} : réponds à saut : cette réponse est propositionnelle, non forcing.' if mode=='jump' else f'{hp(h)} H : Est a reparlé à 2♦. Tu n’as plus à dégager un contrat contré, et tes valeurs sont insuffisantes pour surenchérir.' if mode=='freepass' else f'{hp(h)} H et cinq cartes à {suits[m]} : après 2♦ adverse, parler est libre. Tes valeurs justifient {ans}, contrairement à une main presque nulle.')
 opts=['Passe','2♥','2♠','3♣']+([] if free else ['1♥','1♠'])
 return standard(i,'doubleResponse',h,a,ans,opts,why,t,'double-answer-'+mode,W,g,dict(major=m,freeAnswer=free))
# Redemand of the original doubler after a minimum forced response.
def rebidx(i,mode,m,sh,pts,t='practice',h=None,g=''):
 e=2;other=1-m
 pred=lambda h:(len(h[m])==4 and hp(h)<=14 and len(h[e])==1) if mode=='min' else (len(h[m])==4 and hp(h)>=18 and fitval(h,m)>=18 and len(h[e])==1) if mode=='raise' else (len(h[other])>=6 and len(h[m])<=2 and good(h,other) and hp(h)>=18)
 h=h or unique(sh,pts,pred);assert pred(h)
 W=wc(h,[s for s in shp(m,4,5) if s[other]<=3],range(1,7),passsh,range(0,9),shp(e,5,5),range(12,21),lambda n:True,lambda e:hp(e)<=5 or (len(e[2])<=2 and max(shape(e)[:2])<=4),lambda w:max(shape(w)[:2])<=4)
 # Est is opening seat, Nord responds, Ouest passes. Rotate the two witnesses.
 W['Ouest'],W['Est']=W['Est'],W['Ouest']
 a=auc(('Est','1♦'),('Sud','X'),('Ouest','Passe'),('Nord','1'+suits[m]),('Est','Passe'))
 ans='Passe' if mode=='min' else '2'+suits[m] if mode=='raise' else ('1♠' if other==0 else '2♥')
 why=(f'{hp(h)} H : Nord a donné une réponse faible, éventuellement nulle. L’appel et le soutien ont déjà été promis ; Passe.' if mode=='min' else f'{hp(h)} H et quatre atouts : ton surplus justifie le soutien à {ans}, sans imposer la manche à un partenaire potentiellement nul.' if mode=='raise' else f'{hp(h)} H et {sh[other]} belles cartes à {suits[other]} : nomme {ans}. Après ton Contre, la nouvelle couleur montre un jeu plus fort qu’une simple intervention.')
 opts=['Passe','1SA','2'+suits[m],'3'+suits[m],('1♠' if other==0 else '2♥')]
 return standard(i,'doublerRebid',h,a,ans,opts,why,t,'double-rebid-'+mode,W,g,dict(major=m))
# Cue-bid directly in response to a double (11+ H) or after the exact
# QPJB #51 competitive intervention sequence. Avoid unresolved variants.
def cue(i,mode,sh,pts,t='practice',h=None,g=''):
 pred=lambda h:(hp(h)>=12 and max(shape(h)[:2])<=3 and not stopper(h,2)) if mode=='ask' else (len(h[0])==4 and hp(h)>=10 and hp(h)<=12 and max(shape(h))==4) if mode=='fitcue' else (len(h[0])==4 and 7<=hp(h)<=9 and max(shape(h))==4)
 h=h or unique(sh,pts,lambda h:pred(h) and (mode=='ask' or not ('A' in h[0] and 'R' in h[0]) and quality(h,0)<=2));assert pred(h)
 if mode=='ask':
  W=wc(h,[(4,4,1,4)],range(12,16),passsh,range(0,7),shp(2,5,5),range(12,19),lambda n:True,lambda e:True,lambda w:max(shape(w)[:2])<=4)
  a=auc(('Ouest','1♦'),('Nord','X'),('Est','Passe'))
  ans='2♦';opts=['Passe','1SA','2♦','2SA','3SA','2♠']
  why=f'{hp(h)} H, recherche de manche sans arrêt Carreau. Le cue-bid à 2♦ force le dialogue ; il ne promet pas des Carreaux.'
 else:
  W=wc(h,major(0),range(10,13),[s for s in allsh if 3<=s[2]<=5 and max(s)<=5],range(6,10),shp(2,5,5),range(12,19),lambda n:good(n,0),lambda e:True,lambda w:max(shape(w)[:2])<=4)
  a=auc(('Ouest','1♦'),('Nord','1♠'),('Est','2♦'));ans='3♦' if mode=='fitcue' else '2SA'
  opts=['Passe','2♠','2SA','3♦','3♠','4♠']
  why=(f'{hp(h)} H et quatre atouts. Sans annoncer les Carreaux naturellement, 3♦ est ici le cue-bid fitté constructif (QPJB) ; il montre la force de soutien.' if mode=='fitcue' else f'{hp(h)} H et quatre atouts : dans cet accord précis après 2♦ adverse, 2SA montre un soutien mixte, pas des Sans-Atout naturels (QPJB).')
 return standard(i,'competitiveCue',h,a,ans,opts,why,t,'competitive-cue-'+mode,W,g)
AO=lambda *a,**k:build(answerover,*a,**k)
AX=lambda *a,**k:build(answerx,*a,**k)
RX=lambda *a,**k:build(rebidx,*a,**k)
CQ=lambda *a,**k:build(cue,*a,**k)
# Whole-deal proof and narrower explicit situations, not universal thresholds.
def weak_quality(h,m):
 return len(h[m])>=6 and quality(h,m)>=2 and any(c in h[m] for c in ('A','R')) and any(c in h[m] for c in ('10','9','8')) and sum(hv[c] for c in h[m])>=5
def weak_shape(m,n=6):
 return [z for z in shp(m,n,7) if max(z[j] for j in range(4) if j!=m)<=3]
def weak_ok(h,m):
 return 6<=hp(h)<=10 and weak_quality(h,m) and sum(hv[c] for j,ss in enumerate(h) if j!=m for c in ss)<=4
def passes(h):
 return hp(h)<=11 and max(shape(h))<=4
def openworld(h,position):
 a=deck-cards(h);ar=sorted(a,key=lambda c:(c[0],R.index(c[1])))
 for _ in range(100000):
  r=rng.sample(ar,26);N=pool_hand(set(r[:13]));E=pool_hand(set(r[13:]));W=pool_hand(a-set(r))
  if (position==1 or (position==3 and passes(N) and passes(E)) or (position==4 and all(passes(x) for x in (N,E,W)))):return dict(Sud=h,Nord=N,Est=E,Ouest=W)
 raise RuntimeError('open witness')
def weak_open(i,mode,m,sh,pts,pos,vul,t='practice',h=None,g=''):
 pred=lambda h:(weak_ok(h,m) if mode in ('weak','fourth') else weak_quality(h,m) and 6<=hp(h)<=9 if mode=='three' else weak_quality(h,m) and hp(h)>=12 if mode=='one' else not weak_quality(h,m) and hp(h)<=5)
 h=h or unique(sh,pts,pred);assert pred(h)
 W=openworld(h,pos)
 a=auc(('Sud','à toi d’ouvrir')) if pos==1 else auc(('Nord','Passe'),('Est','Passe')) if pos==3 else auc(('Ouest','Passe'),('Nord','Passe'),('Est','Passe'))
 ans='2'+suits[m] if mode=='weak' else '3'+suits[m] if mode=='three' else '1'+suits[m] if mode=='one' else 'Passe'
 why=(f'{hp(h)} H, six belles cartes à {suits[m]}, force inférieure à l’ouverture normale. Le barrage {ans} gêne les adversaires ; les enchères sont naturelles, pas un 2 fort.' if mode=='weak' else f'{hp(h)} H et sept belles cartes à {suits[m]}, sans force d’ouverture : le barrage naturel au palier 3 correspond à cette longueur.' if mode=='three' else f'{hp(h)} H et une majeure sixième : tu as une ouverture normale. N’ouvre pas d’un barrage qui minimiserait ta force.' if mode=='one' else f'{hp(h)} H et une belle couleur, mais trois Passes avant toi : un barrage n’a plus la même fonction. En quatrième position, cette main trop faible ne justifie pas de rouvrir.' if mode=='fourth' else f'{hp(h)} H et une couleur pauvre, vulnérabilité défavorable : ne prends pas le risque de barrer.')
 opts=['Passe','1'+suits[m],'2'+suits[m],'3'+suits[m]]
 if m>=2:opts=['Passe','1'+suits[m],'3'+suits[m],'2SA']
 q=standard(i,'weakOpening',h,a,ans,opts,why,t,'weak-open-'+mode,W,g,dict(suit=m,position=pos));q['proof']['vulnerability']=vul;return q
def weak_reply(i,mode,m,sh,pts,t='practice',h=None,g=''):
 pred=lambda h:len(h[m])==(3 if mode=='raise' else 4 if mode=='game' else 3 if mode=='relay' else 1) and (hp(h)<=7 if mode in ('raise','game','pass') else hp(h)==15)
 h=h or unique(sh,pts,lambda h:pred(h) and not ('A' in h[m] and 'R' in h[m]) and quality(h,m)<=2);assert pred(h)
 W=wc(h,weak_shape(m),range(6,11),passsh,range(0,12),allsh,range(0,25),lambda n:weak_ok(n,m),lambda e:hp(e)<=6 or max(shape(e))<=4)
 a=resp('2'+suits[m]);ans='3'+suits[m] if mode=='raise' else '4'+suits[m] if mode=='game' else '2SA' if mode=='relay' else 'Passe'
 why=(f'{len(h[m])} atouts face à une majeure sixième. {hp(h)} H : prolonge le barrage à {ans} à vulnérabilité favorable, sans inviter le partenaire à reparler.' if mode in ('raise','game') else f'{hp(h)} H et trois atouts : la manche est possible mais dépend de la qualité du barrage. 2SA est une demande conventionnelle de renseignements, pas une proposition naturelle à SA.' if mode=='relay' else f'{hp(h)} H et un seul atout, sans longue couleur forte : Passe.')
 q=standard(i,'weakResponse',h,a,ans,['Passe','2SA','3'+suits[m],'4'+suits[m],'3SA'],why,t,'weak-reply-'+mode,W,g,dict(suit=m));q['proof']['vulnerability']='favorable';return q
def weak_rebid(i,mode,m,sh,pts,t='practice',h=None,g=''):
 # Only simple minimum and one unmistakable maximum honour-annex case.
 k=3 if m==0 else 2
 pred=lambda h:weak_ok(h,m) and (hp(h)<=7 if mode=='min' else hp(h)>=9 and 'R' in h[k] and len(h[k])>=2 and sum(c in ('A','R') for j,ss in enumerate(h) if j!=m for c in ss)==1)
 h=h or unique(sh,pts,pred);assert pred(h)
 W=wc(h,shp(m,3,4),[15],passsh,range(0,11),passsh,range(0,11),lambda n:True,lambda e:max(shape(e))<=4 or hp(e)<=5,lambda o:max(shape(o))<=4 or hp(o)<=5)
 ans='3'+suits[m] if mode=='min' else '3'+suits[k]
 q=standard(i,'weakResponse',h,op('2'+suits[m],'2SA'),ans,['3♣','3♦','3♥','3♠','3SA','4'+suits[m]],f'{hp(h)} H. '+('Le 2SA du partenaire est interrogatif : répète ta majeure au palier 3 pour indiquer le minimum.' if mode=='min' else f'Après 2SA, tu es maximum et possèdes le Roi annexe à {suits[k]} : nomme {ans} pour montrer cette force.'),t,'weak-rebid-'+mode,W,g,dict(suit=m,sideHonor=k));q['proof']['vulnerability']='favorable';return q
def weak_def(i,mode,m,sh,pts,t='practice',h=None,g=''):
 # Direct defensive X or 2SA vs a natural weak-major opening, no disputed margins.
 pred=lambda h:(len(h[m])==1 and sorted(shape(h))==[1,4,4,4] and hp(h)>=15) if mode=='x' else (sorted(shape(h))==[3,3,3,4] and len(h[m])==4 and hp(h)==17 and 'A' in h[m] and 'R' not in h[m] and sum(hv[c] for c in h[m])<=5) if mode=='nt' else hp(h)<=7 and max(shape(h))<=4
 h=h or unique(sh,pts,pred);assert pred(h)
 W=wc(h,allsh,range(0,25),weak_shape(m),range(6,11),allsh,range(0,25),lambda n:True,lambda e:weak_ok(e,m))
 ans='X' if mode=='x' else '2SA' if mode=='nt' else 'Passe'
 q=standard(i,'weakDefense',h,auc(('Est','2'+suits[m])),ans,['Passe','X','2SA','3♣','3'+suits[1-m]],f'{hp(h)} H. '+('Singleton dans la majeure adverse, quatre cartes dans les trois autres : Contre d’appel.' if mode=='x' else 'Main régulière et arrêt dans le barrage adverse : 2SA naturel en intervention directe.' if mode=='nt' else 'Force insuffisante et aucune couleur d’intervention adaptée : Passe.'),t,'weak-defense-'+mode,W,g,dict(suit=m));return q
def after_counter(i,mode,sh,pts,t='practice',h=None,g=''):
 pred=lambda h:(hp(h)>=12 and max(shape(h)[:2])<=3 and len(h[3])<=3) if mode=='xx' else hp(h) in (7,8,9) and len(h[0])==4 and len(h[1])<=3 and len(h[3])<=3
 h=h or unique(sh,pts,pred);assert pred(h)
 W=wc(h,[(3,3,3,4),(3,2,4,4),(2,3,4,4)],range(12,15),[(4,4,4,1)],range(12,15),passsh,range(0,14),lambda n:len(n[3])>=len(n[2]) and (len(n[3])>len(n[2]) or len(n[3])==3),lambda e:True)
 ans='XX' if mode=='xx' else '1♠'
 q=standard(i,'afterOppAction',h,auc(('Nord','1♣'),('Est','X')),ans,['Passe','XX','1♦','1♥','1♠','1SA','2♣'],f'{hp(h)} H. '+('Sans majeure quatrième ni soutien long adapté, Surcontre montre le jeu du camp : ce n’est ni un soutien ni un Contre d’appel.' if mode=='xx' else 'Quatre Piques et force suffisante : annonce 1♠ naturellement malgré le Contre adverse. Le Surcontre sert à exprimer un jeu plus fort dans les cas étudiés.'),t,'after-counter-'+mode,W,g,dict(redoubleScope=True));return q
def after_color(i,mode,m,sh,pts,t='practice',h=None,g=''):
 # Natural free 2/1 or a QPJB three-trump limit fit after precise (1♠)-(2♥).
 enemy=0 if m==1 else 1
 pred=lambda h:(hp(h)>=12 and len(h[3])>=5 and good(h,3) and len(h[m])<=2 and len(h[enemy])<=3) if mode=='color' else (len(h[m])==3 and 11<=fitval(h,m)<=15 and hp(h)>=10 and max(shape(h))<=4)
 h=h or unique(sh,pts,lambda h:pred(h) and not ('A' in h[enemy] and 'R' in h[enemy]) and quality(h,enemy)<=2);assert pred(h)
 W=wc(h,major(m),range(12,15),major(enemy),range(9,13),passsh,range(0,12),lambda n:True,lambda e:good(e,enemy))
 enemybid=('1♠' if m==1 else '2♥')
 a=auc(('Nord','1'+suits[m]),('Est',enemybid))
 ans='2♣' if mode=='color' else '2SA'
 opts=['Passe','X','2♣','2♦','2'+suits[m],'2SA','3'+suits[m]] if m==1 else ['Passe','X','2♠','2SA','3♠','3♥','3♣']
 if mode=='color':assert m==1
 q=standard(i,'afterOppAction',h,a,ans,opts,f'{hp(h)} H. '+('Belle couleur Trèfle au moins cinquième, pas de fit Cœur : 2♣ libre, naturel, forcing pour un tour et non auto-forcing dans QPJB.' if mode=='color' else f'Trois atouts et {fitval(h,m)} HLD : dans cette séquence précise, 2SA est fitté (11–15 HLD), pas naturel.'),t,'after-color-'+mode,W,g,dict(major=m));return q
def spout(i,mode,sh,pts,t='practice',h=None,g=''):
 # 1♣ – (1♥), 1♠ when four spades, X with values but no natural answer.
 # Generalized major-opening sequence 1♥ – (1♠), with stoppers (QPJB #165).
 pred=lambda h:(len(h[0])==4 and 8<=hp(h)<=10) if mode=='free' else (max(shape(h)[:2])<=3 and hp(h) in (9,10) and not stopper(h,1) and len(h[3])<=3) if mode=='x' else (len(h[1])==2 and len(h[0])==3 and hp(h)==11 and stopper(h,0) and sorted(shape(h)[2:])==[4,4])
 h=h or unique(sh,pts,pred);assert pred(h)
 if mode in ('free','x'):
  W=wc(h,[(3,3,3,4),(3,2,3,5),(2,3,3,5)],range(12,15),major(1),range(10,14),passsh,range(0,12),lambda n:True,lambda e:good(e,1))
  a=auc(('Nord','1♣'),('Est','1♥'));ans='1♠' if mode=='free' else 'X';opts=['Passe','X','1♠','1SA','2♣','2♦']
  why=f'{hp(h)} H. '+('Quatre Piques : 1♠ est disponible naturellement, sans avoir recours au Spoutnik.' if mode=='free' else 'Pas de quatre Piques, pas d’arrêt Cœur, pas de couleur cinquième ni de soutien clair : Contre Spoutnik, appel à chercher un contrat.')
 else:
  W=wc(h,major(1),range(12,15),major(0),range(9,13),passsh,range(0,12),lambda n:True,lambda e:good(e,0))
  a=auc(('Nord','1♥'),('Est','1♠'));ans='X';opts=['Passe','X','1SA','2♣','2♦','2♥','2SA']
  why=f'{hp(h)} H, deux Cœurs, quatre cartes dans chaque mineure et arrêt Pique. 2SA est réservé au soutien fitté : le Contre Spoutnik généralisé permet de poursuivre sans fit.'
 return standard(i,'sputnik',h,a,ans,opts,why,t,'sputnik-'+mode,W,g)
WO=lambda *a,**k:build(weak_open,*a,**k)
WR=lambda *a,**k:build(weak_reply,*a,**k)
WB=lambda *a,**k:build(weak_rebid,*a,**k)
WD=lambda *a,**k:build(weak_def,*a,**k)
AC=lambda *a,**k:build(after_counter,*a,**k)
AF=lambda *a,**k:build(after_color,*a,**k)
SP=lambda *a,**k:build(spout,*a,**k)
# Réveil: actual sequence and opponent seat. Narrow uncontested point zones.
def wake(i,mode,m,sh,pts,t='practice',h=None,g='',direct=False,weakbid=False):
 pred=lambda h:(sorted(shape(h))==[3,3,3,4] and len(h[m])==4 and stopper(h,m) and hp(h) in (11,12,15,18,19)) if mode=='nt' else (len(h[m])==1 and sorted(shape(h))==[1,4,4,4] and hp(h) in (10,11)) if mode=='x' else (len(h[0])==5 and m!=0 and good(h,0) and hp(h) in (7,8)) if mode=='suit' else hp(h)<=6 and max(shape(h))<=4
 h=h or unique(sh,pts,lambda h:pred(h) and (not weakbid or not ('A' in h[m] and 'R' in h[m]) and sum(hv[c] for c in h[m])<=5));assert pred(h)
 if weakbid:
  assert m<2
  W=wc(h,passsh,range(0,13),passsh,range(0,9),weak_shape(m),range(6,11),lambda n:max(shape(n))<=4 or hp(n)<=6,lambda e:(hp(e)<=4 or max(shape(e))<=4) and (len(e[m])<=2 or hp(e)<=2),lambda w:weak_ok(w,m))
 else:
  W=wc(h,passsh,range(0,18),passsh,range(0,6),[z for z in shp(m,5,5) if max(z[:2])<=4] if m>=2 else major(m),range(12,21),lambda n:hp(n)<=7 or (max(shape(n))<=4 and (hp(n)<=11 or len(n[m])>=3 and not stopper(n,m))),lambda e:len(e[m])<=2 or hp(e)<=2 or len(e[m])==3 and hp(e)<=4,lambda w:hp(w) not in range(15,18) or m<2 or sorted(shape(w)) not in ([2,3,3,5],[2,2,4,5]))
 if direct:
  assert mode=='nt' and hp(h) in (11,12) and not weakbid
  # Rotate only E/W because the opening immediately preceding Sud is Est.
  W['Est'],W['Ouest']=W['Ouest'],W['Est'];a=auc(('Est','1'+suits[m]))
 else:a=auc(('Ouest',('2' if weakbid else '1')+suits[m]),('Nord','Passe'),('Est','Passe'))
 H=hp(h)
 if mode=='nt':
  ans='Passe' if direct else '2SA' if H>=15 else '1SA'
  why=f'{H} H réguliers et un arrêt dans la couleur adverse. '+('En intervention directe, la zone de 1SA est 16–18 H ; faute d’autre action, Passe.' if direct else 'En réveil sur deux faible, 2SA montre une force régulière de 14–17 HL avec arrêt.' if weakbid else 'En réveil sur une ouverture au palier 1, 2SA naturel montre 17–19 HL.' if H>=17 else 'En réveil, 1SA peut se faire avec 10–13 H réguliers. Les deux Passes changent le contexte.')
 elif mode=='x':ans='X';why=f'{H} H, singleton adverse et quatre cartes dans les autres couleurs : le Contre de réveil est possible avec moins de force qu’un Contre direct.'
 elif mode=='suit':ans='1♠';why=f'{H} H et cinq Piques de qualité, après deux Passes à vulnérabilité favorable : le réveil naturel à 1♠ évite de laisser jouer une partielle adverse à bas palier.'
 else:ans='Passe';why=f'{H} H, pas de longueur ni de distribution d’appel : même en réveil, ne parle pas automatiquement.'
 opts=['Passe','X','1SA','2SA','1♠','2♣'] if not weakbid else ['Passe','X','2SA','3♣','3'+suits[1-m]]
 if m==0 and not weakbid:opts.remove('1♠')
 if m==3 and not weakbid:opts.append('1♥')
 q=standard(i,'balancing',h,a,ans,opts,why,t,'balancing-'+mode,W,g,dict(enemy=m,direct=direct,weakBid=weakbid));q['proof']['vulnerability']='favorable' if mode=='suit' else 'equal-nv';return q
# Fit supported competition. Restrict exact QPJB convention to the exact sequence.
def compete(i,mode,sh,pts,t='practice',h=None,g=''):
 if mode in ('mixed','cue'):
  q=cue(i,'mixed' if mode=='mixed' else 'fitcue',sh,pts,t,h,g);q['kind']='fitCompetition';q['proof']['vulnerability']='favorable';return q
 pred=lambda h:(len(h[0])==4 and 3<=hp(h)<=5 and max(shape(h))<=4) if mode=='three' else len(h[0])==5 and hp(h)<=6 and len(h[1])<=1
 h=h or unique(sh,pts,pred);assert pred(h)
 if mode=='three':
  W=wc(h,major(0),range(11,15),[z for z in shp(2,4,5) if max(z[:2])<=4],range(6,10),shp(2,4,5),range(12,21),lambda n:good(n,0),lambda e:True,lambda o:max(shape(o)[:2])<=4 and len(o[2])>=len(o[3]) and (hp(o) not in range(15,18) or sorted(shape(o))==[1,4,4,4]))
  a=auc(('Ouest','1♦'),('Nord','1♠'),('Est','2♦'));ans='3♠';why='Quatre atouts face à cinq : neuf atouts. Peu de points, vulnérabilité favorable : le soutien à 3♠ est un barrage dans cette séquence, pas une proposition de manche.'
  opts=['Passe','2♠','2SA','3♦','3♠','4♠']
 else:
  W=wc(h,major(0),range(12,15),major(1),range(9,13),passsh,range(0,14),lambda n:True,lambda e:good(e,1))
  a=auc(('Nord','1♠'),('Est','2♥'));ans='4♠';why='Cinq atouts face à une majeure cinquième, courte Cœur et faible force en H. À vulnérabilité favorable, le saut à 4♠ est un barrage offensif. Dix atouts sont un repère compétitif, pas une garantie de dix levées.'
  opts=['Passe','X','2♠','2SA','3♠','4♠']
 q=standard(i,'fitCompetition',h,a,ans,opts,why,t,'fit-comp-'+mode,W,g);q['proof']['vulnerability']='favorable';return q
# Law 77: conditional score decisions, not an oracle of the actual deal.
def penalty_score(vul,n):
 if n==0:return 790 if vul else 590
 if vul:return -(200+300*(n-1))
 return -(100+200*min(n-1,2)+300*max(0,n-3))
def scorecase(i,sh,pts,vul,enemy_down,sac_down,t='practice',h=None,g=''):
 pred=lambda h:len(h[2])==4 and len(h[0])<=2 and hp(h) in range(5,9) and sum(hv[c] for c in h[2])<=5 and not ('A' in h[2] and 'R' in h[2])
 h=h or unique(sh,pts,pred);assert pred(h)
 W=wc(h,weak_shape(2),range(11,15),[z for z in shp(0,4,5) if z[2]<=2],range(7,12),major(0),range(12,17),lambda n:weak_quality(n,2),lambda e:True)
 ns=vul in ('defavorable','equal-v');eo=vul in ('favorable','equal-v')
 scores={'Passe':(50 if not eo else 100)*enemy_down if enemy_down else -(620 if eo else 420),'X':-penalty_score(eo,enemy_down),'5♦':penalty_score(ns,sac_down)}
 ans=max(scores,key=scores.get);assert sorted(scores.values())[-1]>sorted(scores.values())[-2]
 a=auc(('Ouest','1♠'),('Nord','2♦'),('Est','4♠'))
 fmt=lambda n:('+' if n>0 else '')+str(n)
 why='Marque NS : Passe '+fmt(scores['Passe'])+' ; Contre '+fmt(scores['X'])+' ; 5♦ contré '+fmt(scores['5♦'])+'. '+('Contre' if ans=='X' else ans)+' est préférable dans cette hypothèse.'
 q=standard(i,'scoreDecision',h,a,ans,['Passe','X','5♦'],why,t,'score-choice',W,g,dict(enemyDown=enemy_down,sacrificeDown=sac_down,scores=scores))
 q['proof']['vulnerability']=vul;q['prompt']=f'Hypothèse : 4♠ '+('gagne' if not enemy_down else f'chute de {enemy_down}')+f' ; 5♦ contré chute de {sac_down}. Passe, Contre punitif ou 5♦ ?';return q
WA=lambda *a,**k:build(wake,*a,**k)
FC=lambda *a,**k:build(compete,*a,**k)
SC=lambda *a,**k:build(scorecase,*a,**k)
# S86: exact Rubensohl agreement established by QPJB #60/#163/#179.
tx={3:'2SA',2:'3♣',1:'3♦',0:'3♥'}
def natint(e):return [z for z in shp(e,6,6) if max(z[j] for j in range(4) if j!=e)<=3 and min(z)==1]
def rubworld(h,e,opener=False,nshape=None,npts=range(10,14),ncheck=lambda n:True):
 if opener:
  return wc(h,nshape,npts,passsh,range(0,8),natint(e),range(8,12),ncheck,lambda ehand:True,lambda w:good(w,e))
 return wc(h,reg,range(15,18),natint(e),range(8,12),passsh,range(0,10),lambda n:True,lambda ehand:good(ehand,e))
def ra(i,e,mode,sh,pts,t='practice',m=None,h=None,g=''):
 if mode=='impossible':
  h=h or unique(sh,pts,lambda h:len(h[e])==1 and not stopper(h,e));ans=tx[e]
  why=f'{hp(h)} H, singleton {suits[e]} et quatre cartes dans une majeure non annoncée. {ans} est le Texas impossible : ici Stayman conventionnel, pas une demande de jouer la couleur adverse.'
 elif mode=='stopask':
  assert e==1
  h=h or unique(sh,pts,lambda h:not stopper(h,e) and max(shape(h)[:2])<=3);ans='3♠'
  why=f'{hp(h)} H, force de manche, pas de majeure quatrième à rechercher ni arrêt Cœur. Sur 1SA–(2♥), 3♠ demande un arrêt Cœur pour 3SA dans l’accord QPJB.'
 elif mode=='direct':
  h=h or unique(sh,pts,lambda h:stopper(h,e) and max(shape(h)[:2])<=3);ans='3SA'
  why=f'{hp(h)} H réguliers et un arrêt à {suits[e]} : force de manche et pas de majeure à rechercher. 3SA naturel, sans demande d’arrêt.'
 elif mode=='strongtx':
  assert m==0 and e==1
  h=h or unique(sh,pts);ans='3♥'
  why=f'{hp(h)} H, cinq ou six Piques et force de manche. 2♠ naturel serait non forcing. 3♥ Texas Pique permet de poursuivre en situation forte.'
 else:
  assert mode=='answer';h=h or unique(sh,pts,lambda h:quality(h,e)<=2 and not all(c in h[e] for c in 'AR') and (m is not None or stopper(h,e)))
  ans='3'+suits[m] if m is not None else '3SA'
  why=f'{hp(h)} H. Le Texas impossible cherche une majeure quatrième. '+(f'Tu as quatre cartes à {suits[m]} : réponds {ans}.' if m is not None else f'Aucune majeure accessible quatrième et arrêt à {suits[e]} : annonce 3SA.')
 if mode=='answer':
  a=auc(('Sud','1SA'),('Ouest','2'+suits[e]),('Nord',tx[e]),('Est','Passe'))
  # 2D natural: partner four of one major, singleton diamonds. 2H: four spades, singleton heart.
  ns=[z for z in allsh if z[e]==1 and ((z[0]==4 or z[1]==4) if e==2 else z[0]==4) and max(z)<=5]
  W=rubworld(h,e,True,ns,range(10,13),lambda n:not stopper(n,e))
  opts=['3SA','4♥','4♠','3♠']+(['3♥'] if e==2 else [])
 else:
  a=auc(('Nord','1SA'),('Est','2'+suits[e]));W=rubworld(h,e)
  opts=['Passe','X','2SA','3♣','3♦','3♥','3♠','3SA']
 q=competition_question(i,'rubensohlStrong',h,a,ans,opts,why,t,'ra-'+mode,W,'equal-nv',g,'Accord Rubensohl.')
 q['proof'].update(enemy=e,major=m,mode=mode);return q
RA=lambda *a,**k:build(ra,*a,**k)
# Controls: first/second round incl A, K, singleton, void. Known major
# fit before acting, no control in trump suit. Full auction only.
def ctl(h,j):return len(h[j])<=1 or bool(set(h[j])&set('AR'))
def ct(i,mode,m,sh,pts,t='practice',h=None,g='',kind='controls'):
 s=suits[m];other=[j for j in (3,2,1,0) if j!=m]
 if mode in ('start-low','start-next'):
  j=other[0 if mode=='start-low' else 1]
  h=h or unique(sh,pts,lambda h:ctl(h,j) and all(not ctl(h,k) for k in other[:other.index(j)]) and (mode!='start-low' or any(not ctl(h,k) for k in other[1:])))
  ans='4'+suits[j];a=op('1'+s,'3'+s)
  why=f'{hp(h)} H et un fit majeur agréé. '+(f'Avant le Blackwood, nomme ton premier contrôle à {suits[j]}.' if mode=='start-low' else f'Pas de contrôle Trèfle : nomme le contrôle {suits[j]}. Le saut de Trèfle signale son absence, Nord doit pouvoir le couvrir.')
  # responder 4-card fit with exactly 11–12 HLD, no short
  W=witness(h,[z for z in reg if z[m]==4 and min(z)>=2],range(9,12),lambda n:11<=fitval(n,m)<=12)
 elif mode=='reply-low':
  assert m==0
  j=2;h=h or unique(sh,pts,lambda h:ctl(h,j) and not ctl(h,1));ans='4♦'
  a=seq('1♠','3♠','4♣')
  why=f'{fitval(h,m)} HLD. Nord a montré le contrôle Trèfle. Tu contrôles les Carreaux : nomme 4♦, avant le contrôle plus cher ou le Blackwood.'
  W=witness(h,major(m),range(17,20),lambda n:ctl(n,3))
 elif mode=='reply-next':
  assert m==0
  h=h or unique(sh,pts,lambda h:not ctl(h,2) and ctl(h,1));ans='4♥'
  a=seq('1♠','3♠','4♣')
  why='Nord a montré le contrôle Trèfle. Tu ne contrôles pas les Carreaux mais contrôles les Cœurs : 4♥. Nord comprend qu’il doit assurer le contrôle Carreau.'
  W=witness(h,major(m),range(17,20),lambda n:ctl(n,3))
 else:
  assert mode=='stop' and m==0
  h=h or unique(sh,pts,lambda h:not ctl(h,3));ans='4♠'
  a=seq('1♠','3♠','4♦')
  why='Nord a sauté le contrôle Trèfle et tu ne le possèdes pas non plus. Le chelem ne doit pas être exploré sans ce contrôle : freine à 4♠.'
  W=witness(h,major(m),range(17,20),lambda n:not ctl(n,3) and ctl(n,2))
 opts=['4'+suits[j] for j in other if j!=0]+['4'+s,'4SA']
 last=max((int(x[1].split(' : ')[1][0])*5+['♣','♦','♥','♠','SA'].index(x[1].split(' : ')[1][1:]) for x in enumerate(a) if x[1].split(' : ')[1]!='Passe'))
 opts=list(dict.fromkeys(x for x in opts if int(x[0])*5+['♣','♦','♥','♠','SA'].index(x[1:])>last))
 if ans not in opts:opts.append(ans)
 if kind=='splinter':why+=' Le fit étant déjà agréé, c’est un contrôle, pas un Splinter.'
 q=form_comp(i,kind,h,a,ans,opts,why,t,'ctl-'+mode,W,g)
 q['proof'].update(major=m,mode=mode);return q
CT=lambda *a,**k:build(ct,*a,**k)
# Splinter: double jump under game showing 4 trump, 13–15 HLD, short low card.
def spl(i,m,short,mode,sh,pts,t='practice',h=None,g=''):
 s=suits[m]
 if mode=='natural':
  h=h or unique(sh,pts,lambda h:good(h,3))
  ans='2♣';why=f'{hp(h)} H, cinq beaux Trèfles et pas de fit {s}. 2♣ naturel et forcing. Un Splinter exige un fit et une courte, pas une longue.'
 else:
  h=h or unique(sh,pts,lambda h:len(h[short])==1 and h[short][0] not in 'ARDV')
  assert len(h[m])==4 and 13<=fitval(h,m)<=15 and len(h[short])==1
  ans=('3♠' if m==1 and short==0 else '4'+suits[short])
  why=f'Quatre atouts, {fitval(h,m)} HLD et singleton {suits[short]}. {ans} est un Splinter : fit, force de manche et courte ; ce n’est pas une couleur naturelle.'
 opts=['Passe','2♣','2'+s,'3'+s,'4'+s,'4♣','4♦']+(['3♠'] if m==1 else ['4♥'])
 q=form(i,'splinter',h,resp('1'+s),ans,list(dict.fromkeys(opts)),why,t,'spl-'+mode,major(m),range(12,15),group=g)
 q['proof'].update(major=m,short=short,mode=mode);return q
SP=lambda *a,**k:build(spl,*a,**k)
# Blackwood 30–41, known agreed trump and previous checks explicitly stated.
def keys(h,m):return sum('A' in s for s in h)+('R' in h[m])
def bwcode(h,m):
 k=keys(h,m)
 return '5♣' if k in (0,3) else '5♦' if k in (1,4) else '5♠' if 'D' in h[m] else '5♥'
def bw(i,m,k,qd,sh,pts,t='practice',h=None,g=''):
 h=h or unique(sh,pts,lambda h:keys(h,m)==k and ('D' in h[m])==qd)
 nshape=major(m) if sh[m]==4 else [z for z in allsh if z[m]==4 and min(z)>=2 and max(z)<=4]
 W=witness(h,nshape,range(12,21),lambda n:hp(n)+hp(h)>=27 and all(ctl(h,j) or ctl(n,j) for j in range(4) if j!=m))
 ans=bwcode(h,m)
 why=f'Tu détiens {k} clé'+('s' if k!=1 else '')+' (As et Roi d’atout). '+(f'En 30–41, {ans} code '+('0 ou 3 clés.' if ans=='5♣' else '1 ou 4 clés.') if k!=2 else 'Deux clés '+('avec' if qd else 'sans')+f' la Dame d’atout : {ans}.')
 q=form_comp(i,'blackwood',h,resp('4SA'),ans,['5♣','5♦','5♥','5♠'],why,t,'bw-response',W,g)
 q['prompt']='Blackwood 30–41 : réponse ?'
 q['proof'].update(major=m,contractContext=True);return q
BW=lambda *a,**k:build(bw,*a,**k)
def bf(i,own,other,queenOwn,queenOther,sh,pts,t='practice',h=None,g=''):
 m=0
 h=h or unique(sh,pts,lambda h:keys(h,m)==own and ('D' in h[m])==queenOwn)
 W=witness(h,[z for z in allsh if z[m]==4 and min(z)>=2 and max(z)<=4],range(8,18),lambda n:keys(n,m)==other and ('D' in n[m])==queenOther and hp(n)+hp(h)>=27 and all(ctl(h,j) or ctl(n,j) for j in range(1,4)))
 code=bwcode(W['Nord'],m)
 possible=([0,3] if code=='5♣' else [1,4] if code=='5♦' else [2])
 assert [k for k in possible if k+own<=5]==[other] or len(possible)==1
 total=own+other;assert total<=3 or total>=4 and (queenOwn or code=='5♠')
 ans='5♠' if total<=3 else '6♠'
 why=f'Tu as {own} clés et Nord en a {other} (code {code}). '+(f'{total} clés en tout : il en manque au moins deux, arrête à 5♠.' if total<=3 else f'{total} clés en tout, Dame d’atout connue, contrôles et ambition de chelem déjà établis : conclus à 6♠.')
 q=form_comp(i,'blackwood',h,op('4SA',code),ans,['5♠','5SA','6♠','7♠'] if code!='5♠' else ['Passe','5SA','6♠','7♠'],why,t,'bw-finish',W,g)
 q['prompt']='Petit chelem visé : quel palier ?'
 q['proof'].update(major=m,contractContext=True);return q
BF=lambda *a,**k:build(bf,*a,**k)
# Final follow-ups: exactly one known trump, controls, 30–41 prior context.
# Only queen inquiry at spades after 5D; 5S remains a safe stopping bid.
def follow(i,mode,sh,pts,t='practice',h=None,g=''):
 m=0
 if mode=='ask':
  h=h or unique(sh,pts,lambda x:keys(x,m)==3 and 'D' not in x[m])
  W=witness(h,[[4,3,3,3]],range(9,17),lambda n:keys(n,m)==1 and hp(n)+hp(h)>=27 and all(ctl(h,j) or ctl(n,j) for j in range(1,4)))
  a=op('4SA','5♦');ans='5♥';opts=['5♥','5♠','5SA','6♠']
  why='Nord indique une clé, et tu en as trois. Quatre clés sont établies, mais pas la Dame d’atout. 5♥ demande cette Dame ; 5♠ serait un arrêt.'
 elif mode in ('noqueen','queen','queen-king'):
  qd=mode!='noqueen';k=2 if mode=='queen-king' else None
  h=h or unique(sh,pts,lambda x:keys(x,m)==1 and ('D' in x[m])==qd and (not qd or (set(j for j in range(1,4) if 'R' in x[j])==({k} if k else set()))))
  W=witness(h,major(m),range(15,22),lambda n:keys(n,m)==3 and 'D' not in n[m] and hp(n)+hp(h)>=27 and all(ctl(h,j) or ctl(n,j) for j in range(1,4)))
  a=seq('4SA','5♦','5♥');ans='5♠' if not qd else '6♦' if k else '6♠';opts=['5♠','6♣','6♦','6♥','6♠']
  why='5♥ demande la Dame de Pique. '+('Tu ne la possèdes pas : reviens au plus bas à 5♠.' if not qd else 'Tu possèdes la Dame de Pique '+('et le Roi de Carreau : annonce 6♦.' if k else 'sans Roi annexe : annonce 6♠.'))
 else:
  assert mode in ('kings','kingless','king-diamond','king-club')
  if mode=='kings':
   h=h or unique(sh,pts,lambda x:keys(x,m)==3 and 'D' in x[m])
   W=witness(h,[[4,3,3,3]],range(12,20),lambda n:keys(n,m)==2 and 'D' not in n[m] and hp(n)+hp(h)>=30 and all(ctl(h,j) or ctl(n,j) for j in range(1,4)))
   a=op('4SA','5♥');ans='5SA';opts=['5SA','6♠','7♠']
   why='Les cinq clés et la Dame d’atout sont connues. Dans cette recherche explicite de grand chelem, 5SA demande les Rois annexes.'
  else:
   wanted={'kingless':set(),'king-diamond':{2},'king-club':{3}}[mode]
   h=h or unique(sh,pts,lambda x:keys(x,m)==2 and 'D' in x[m] and {j for j in range(1,4) if 'R' in x[j]}==wanted)
   W=witness(h,major(m),range(17,23),lambda n:keys(n,m)==3 and hp(n)+hp(h)>=30)
   a=seq('4SA','5♠','5SA');ans='6'+suits[next(iter(wanted))] if wanted else '6♠';opts=['6♣','6♦','6♥','6♠']
   why='5SA confirme les cinq clés et la Dame d’atout puis demande les Rois annexes. '+('Aucun Roi annexe : 6♠.' if not wanted else f'Ton seul Roi annexe est à {suits[next(iter(wanted))]} : {ans}.')
 q=form_comp(i,'blackwoodSuite',h,a,ans,opts,why,t,'bw-follow-'+mode,W,g)
 q['proof'].update(major=m,contractContext=True);q['prompt']='Grand chelem envisagé : quelle interrogation ?' if mode=='kings' else 'Dame d’atout et Rois : quelle réponse ?' if mode!='ask' else 'Petit chelem envisagé : quelle interrogation ?'
 return q
FW=lambda *a,**k:build(follow,*a,**k)
def grandquant(i,mode,level,sh,pts,t='practice',h=None,g=''):
 h=h or high_unique(sh,pts);H=hp(h);o=f'{level}SA'
 if mode=='invite':
  assert H==(21 if level==1 else 16)
  a=resp(o);ans='5SA';opts=['4SA','5SA','6SA','7SA']
  W=witness(h,[z for z in reg if max(z[:2])<=3],range(15,18) if level==1 else range(20,22))
  why=f'{H} H réguliers sans recherche de fit. Le petit chelem est acquis en force, le grand dépend du maximum de Nord : 5SA quantitatif, forcing de petit chelem, pas une demande de Rois.'
 else:
  assert H in ((15,17) if level==1 else (20,21))
  a=op(o,'5SA');ans='7SA' if H in (17,21) else '6SA';opts=['Passe','6SA','7SA']
  W=witness(h,[[3,3,4,3],[3,3,3,4]],[21] if level==1 else [16])
  why=f'{H} H : '+('maximum' if ans=='7SA' else 'minimum')+' de ta zone. 5SA est quantitatif et forcing : '+('accepte le grand chelem à 7SA.' if ans=='7SA' else 'limite-toi à 6SA, ne passe pas.')
 return form_comp(i,'quantitative',h,a,ans,opts,why,t,'grand-quant-'+mode,W,g)
GQ=lambda *a,**k:build(grandquant,*a,**k)
# Explicit partnership agreement only; never infer forcing pass from a mere game bid.
def passjudgment(i,mode,sh,pts,t='practice',h=None,g=''):
 h=h or unique(sh,pts,lambda x:quality(x,1)<=2 and quality(x,0)<=1)
 ns=[z for z in allsh if z[1]==5 and max(z)<=5 and z[0]<=2]
 W=wc(h,ns,range(12,15),shp(0,4,5)+shp(0,5,5),range(0,10),shp(0,5,6)+shp(0,6,6),range(8,13),lambda n:good(n,1),lambda e:True,lambda w:good(w,0))
 a=auc(('Sud','1♦'),('Ouest','1♠'),('Nord','2♥'),('Est','3♠'),('Sud','4♥'),('Ouest','Passe'),('Nord','Passe'),('Est','4♠'))
 opts=['Passe forcing','Passe non forcing','Accord à préciser']
 ans={'yes':'Passe forcing','no':'Passe non forcing','unknown':'Accord à préciser'}[mode]
 desc={'yes':'Accord annoncé : en attaque, Passe oblige Nord à agir sur 4♠.','no':'Accord annoncé : Passe est naturel, non forcing dans cette séquence.','unknown':'Aucun accord sur ce Passe n’est donné.'}[mode]
 why={'yes':'D’après l’accord explicite, Nord devra contrer ou surenchérir. Cela permet de lui transférer le choix sans laisser jouer 4♠ non contré.','no':'Avec cet accord, Nord peut passer et laisser jouer 4♠ non contré. Une manche demandée ne suffit pas à rendre le Passe forcing.','unknown':'Sans accord explicite, on ne peut pas attribuer automatiquement un sens forcing à Passe. Compare la défense et la surenchère, puis précise cet accord avec ton partenaire.'}[mode]
 q=standard(i,'forcingPass',h,a,ans,opts,why,t,'pass-judgment-'+mode,W,g,dict(statusOnly=True,passStatus=True))
 q['proof']['vulnerability']='defavorable';q['prompt']=desc+' Quel statut pour Passe ?';return q
PJ=lambda *a,**k:build(passjudgment,*a,**k)
lesson(91,'Dame d’atout, Rois et arrêt au palier de 5','Distinguer arrêt, interrogation de la Dame d’atout et recherche des Rois annexes après Blackwood.',[
 FW('ask',[5,3,3,2],[18],'guided'),FW('noqueen',[4,3,3,3],[10],'guided'),FW('queen',[4,3,3,3],[12],'guided'),
 FW('queen-king',[4,3,3,3],[12]),FW('ask',[5,2,3,3],[18]),FW('noqueen',[4,3,3,3],[11]),FW('kings',[5,3,3,2],[19]),FW('kingless',[4,3,3,3],[12]),FW('king-diamond',[4,3,3,3],[14]),FW('king-club',[4,3,3,3],[14]),BF(1,2,False,False,[5,3,3,2],[16])])
lesson(92,'4SA et 5SA : distinctions contextuelles','Séparer les invitations quantitatives des interrogations conventionnelles, selon l’atout et la séquence.',[
 QT([3,3,4,3],[17],1,'guided'),GQ('invite',2,[3,3,3,4],[16],'guided'),FW('kings',[5,3,3,2],[18],'guided'),
 QT([3,3,4,3],[15],1,opener=True),QT([3,3,3,4],[21],2,opener=True),GQ('invite',1,[3,3,4,3],[21]),GQ('answer',1,[3,3,4,3],[15]),GQ('answer',1,[3,3,3,4],[17]),GQ('answer',2,[3,3,4,3],[20]),GQ('answer',2,[3,3,3,4],[21]),FW('king-diamond',[4,3,3,3],[14])])
lesson(93,'Passe forcing et jugement','Comprendre le rôle de l’accord de paire et distinguer le choix de contrat du calcul d’une pénalité.',[
 PJ('yes',[1,4,5,3],[14],'guided'),PJ('no',[2,4,5,2],[13],'guided'),PJ('unknown',[2,4,5,2],[15],'guided'),
 PJ('yes',[2,4,5,2],[13]),PJ('no',[1,4,5,3],[14]),PJ('unknown',[2,4,5,2],[14]),PJ('yes',[1,4,5,3],[15]),PJ('no',[2,4,5,2],[14]),PJ('unknown',[1,4,5,3],[13]),
 SC([2,4,4,3],[7],'favorable',0,2),SC([2,4,4,3],[7],'defavorable',1,3)])
# Actual successive hands from five original complete deals, plus a one-card change of strength.
bs=[]
for idx,fam in enumerate(('ntopen','majorfit','ntrebid','strongrebid','economic'),1):
 f=linked_pair(fam,str(idx));bs += [lambda id,f=f,idx=idx:f(id,False,'guided' if idx<=2 else 'practice'),lambda id,f=f,idx=idx:f(id,True,'guided' if idx<=2 else 'practice')]
h=unique([3,3,4,3],[15],lambda x:'A' not in x[2] and 'D' not in x[2] and any(c not in 'ARDV' for c in x[2]))
h2=[list(x) for x in h];lo=next(c for c in h2[2] if c not in 'ARDV');h2[2]=sorted(['D' if c==lo else c for c in h2[2]],key=R.index);assert fp(h2) not in used;used.add(fp(h2))
bs +=[QT([3,3,4,3],[15],1,h=h,g='FIN94'),QT([3,3,4,3],[17],1,h=h2,g='FIN94')]
lesson(94,'Séquence complète et transfert','Lier les décisions successives sur une donne et adapter le palier quand une seule carte change.',bs)
def area(b,name):
 def f(i):
  q=b(i);q['proof']['finalArea']=name;return q
 return f
lesson(95,'Bilan cumulatif final','Évaluer plusieurs familles d’enchères inédites et orienter les reprises sans assimiler un score à une maîtrise.',[
 area(OR([3,3,4,3],[16],'review'),'base'),area(OR([5,3,3,2],[13],'review'),'base'),area(QT([3,3,4,3],[17],1,'review'),'base'),
 area(STAT([5,3,3,2],[13],'nf','review'),'natural'),area(STAT([5,3,3,2],[13],'auto','review'),'natural'),area(CS([3,2,4,4],[16],0,'review'),'natural'),
 area(SC([2,4,4,3],[7],'favorable',0,2,'review'),'competitive'),area(PJ('unknown',[2,4,5,2],[14],'review'),'competitive'),area(STAT([5,3,3,2],[13],'one','review'),'competitive'),
 area(RA(1,'stopask',[3,3,4,3],[12],'review'),'conventions'),area(RA(2,'impossible',[4,4,1,4],[12],'review'),'conventions'),area(RA(1,'strongtx',[5,2,3,3],[11],'review',m=0),'conventions'),
 area(CT('stop',0,[4,3,3,3],[10],'review'),'slam'),area(SP(0,2,'short',[4,4,1,4],[10],'review'),'slam'),area(BW(0,2,False,[4,3,3,3],[13],'review'),'slam'),area(FW('noqueen',[4,3,3,3],[11],'review'),'slam'),area(GQ('answer',2,[3,3,3,4],[20],'review'),'slam'),area(FW('king-club',[4,3,3,3],[14],'review'),'slam')])
rem=[FW('ask',[5,3,3,2],[18],'remediation'),FW('noqueen',[4,3,3,3],[11],'remediation'),FW('queen',[4,3,3,3],[12],'remediation'),FW('queen-king',[4,3,3,3],[12],'remediation'),FW('king-diamond',[4,3,3,3],[14],'remediation'),
 GQ('invite',2,[3,3,3,4],[16],'remediation'),GQ('answer',1,[3,3,4,3],[15],'remediation'),GQ('answer',2,[3,3,4,3],[21],'remediation'),QT([3,3,3,4],[17],1,'remediation'),QT([3,3,4,3],[15],1,'remediation',opener=True),
 PJ('yes',[2,4,5,2],[13],'remediation'),PJ('no',[1,4,5,3],[14],'remediation'),PJ('unknown',[2,4,5,2],[15],'remediation'),PJ('yes',[1,4,5,3],[14],'remediation'),PJ('unknown',[2,4,5,2],[14],'remediation')]
for idx,fam in enumerate(('ntopen','majorfit','ntrebid','strongrebid','economic'),1):
 f=linked_pair(fam,'R'+str(idx));rem.append(lambda id,f=f:f(id,True,'remediation'))
for i,b in enumerate(rem,1):D['remediation'].append(b(f'ORIG-CALL-V49-E99-{i:02d}'))
D['schema']='QPJB2-ENCHERES-V4.9'
pathlib.Path(sys.argv[2]).write_text('window.QPJB2_ORIGINAL_B1='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
(P/'v49-witnesses.json').write_text(json.dumps({'seed':2912269195,'source_baseline_sha256':hashlib.sha256(raw.encode()).hexdigest(),'witnesses':proofs},ensure_ascii=False,indent=2))
print('New situations',len(proofs))
