"""Original new exercises S41–45, append-only. Witness deals never shown to pupils."""
import collections,itertools,random,json,hashlib,sys,pathlib
P=pathlib.Path(__file__).parent
raw=pathlib.Path(sys.argv[1]).read_text()
D=json.loads(raw.split('=',1)[1].strip().rstrip(';'))
assert len(D['sessions'])==40 and sum(len(s['questions']) for s in D['sessions'])==444 and len(D['remediation'])==156
R=['A','R','D','V','10','9','8','7','6','5','4','3','2']; suits=['♠','♥','♦','♣']; hv=dict(zip(R,[4,3,2,1]+[0]*9))
deck={(i,r) for i in range(4) for r in R}; rng=random.Random(2912264145)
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
    q=dict(id=id,kind=kind,prompt='Quelle enchère en Sud ?',choices=opts,answer=answer,explain=explain,hand=h,auction=auction,proof={'rule':rule,'H':hp(h),'shape':shape(h),'contrast':group},origin={'method':'construction indépendante de zéro, tirage sous contraintes; aucun exercice externe','seed':2912264145,'ordinal':len(proofs)+1},teaching=teaching)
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
 origin=dict(method='construction indépendante de zéro, tirage sous contraintes; aucun exercice externe',seed=2912264145,ordinal=len(proofs)+1)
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
 D['sessions'].append(dict(number=n,title=title,goal=goal,questions=[b(f'ORIG-CALL-V39-E{n:02d}-{i:02d}') for i,b in enumerate(bs,1)]))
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
s1,s2=pair([5,3,3,2],[13],lambda h:move(h,2,3),lambda h:quality(h,3)<=1)
o1,o2=pair([3,3,4,3],[20],lambda h:queen(h,3))
# relay contrast: same shape, 2C initial relay vs 2D game response with low H.
r1,r2=pair([3,3,4,3],[4],lambda h:move(h,3,2),lambda h:not any('A' in ss for ss in h) and sum('R' in ss for ss in h)<2)
# two aces contrast, change one card from low to ace (0 A -> 1 A)
a1,a2=pair([3,3,4,3],[3],lambda h:ace(h,0),lambda h:not any('A' in ss for ss in h))
lesson(41,'Forcing un tour, auto-forcing, forcing de manche','Reconnaître le statut de l’enchère et l’engagement de chaque joueur.',[
 J([1,5,4,3],[19],1,'1♠',2,'recall'),
 STAT([5,3,3,2],[13],'auto','guided',h=s1,g='ST41-context'),STAT([5,3,2,3],[13],'one','guided',h=s2,g='ST41-context'),
 STAT([5,3,2,3],[12],'nf'),STAT([5,2,3,3],[12],'one'),STAT([4,3,3,3],[7],'game'),STAT([5,3,3,2],[14],'auto'),
 STAT([4,3,2,4],[8],'game'),STAT([5,3,3,2],[13],'nf'),STAT([5,2,3,3],[14],'auto'),STAT([5,3,2,3],[12],'one')])
lesson(42,'Ouvertures fortes : H, HL et levées de jeu','Distinguer 2SA, 2♣ fort indéterminé et 2♦ forcing de manche.',[
 OR([3,3,4,3],[16],'recall'),
 SO([3,3,4,3],[20],'guided',h=o1,g='SO42-zone'),SO([3,3,4,3],[22],'guided',h=o2,g='SO42-zone'),
 SO([4,3,3,3],[24]),SO([3,4,3,3],[23]),SO([3,3,4,3],[25]),SO([3,3,3,4],[21]),
 SO(None,None,m=0,mode='fi'),SO(None,None,m=1,mode='fm'),SO(None,None,m=0,mode='natural'),SO(None,None,m=1,mode='fi')])
lesson(43,'2♣ fort, relais et redemandes','Répondre au relais puis identifier les suites naturelles.',[
 SO([3,3,3,4],[22],'recall'),
 RL([3,3,4,3],[4],'guided',h=r1,g='RL43-context'),FA([3,3,5,2],[4],[],'guided',h=r2,g='RL43-context'),
 RL([3,3,3,4],[0]),RL([3,4,3,3],[6]),RL([4,3,3,3],[22],redemand=True),RL(None,None,redemand=True,m=0),
 RL(None,None,redemand=True,m=1),RL([3,3,4,3],[23],redemand=True),RE([2,3,4,4],[1],0),RE([3,3,4,3],[7],1)])
lesson(44,'Ouverture forcing de manche et réponses initiales','Répondre au 2♦ forcing de manche en décrivant les As.',[
 SO([3,3,4,3],[25],'recall'),
 FA([3,3,4,3],[3],[],'guided',h=a1,g='FA44-aces'),FA([3,3,4,3],[7],[0],'guided',h=a2,g='FA44-aces'),
 FA([3,3,3,4],[6],[],twoKings=True),FA([3,4,3,3],[8],[]),FA([4,3,3,3],[5],[1]),FA([3,3,4,3],[5],[3]),
 FA([3,3,3,4],[6],[2]),FA([3,4,3,3],[9],[0,3]),FA([4,3,3,3],[8],[0,1]),FA([3,3,4,3],[9],[0,2])])
lesson(45,'Révision cumulative 9','Contraster les ouvertures fortes, relais, réponses aux As et forcing.',[
 STAT([5,3,3,2],[13],'auto','review'),SO([3,4,3,3],[21],'review'),RL([3,3,4,3],[2],'review'),FA([3,3,3,4],[9],[1,2],'review'),
 SO(None,None,'review',m=0,mode='fm'),STAT([5,3,2,3],[12],'one','review'),RL([3,3,3,4],[23],'review',redemand=True),FA([3,4,3,3],[8],[2,3],'review'),
 LF([3,3,3,4],[11],1,'review'),SO(None,None,'review',m=1,mode='natural'),FA([3,3,3,4],[9],[1,3],'review'),STAT([4,3,3,3],[7],'game','review')])
rem=[
 STAT([5,3,3,2],[13],'auto','remediation',g='ST41-context'),STAT([5,3,2,3],[13],'one','remediation',g='ST41-context'),STAT([5,3,3,2],[12],'nf','remediation'),STAT([4,3,2,4],[8],'game','remediation'),STAT([5,2,3,3],[14],'auto','remediation'),
 SO([3,3,4,3],[20],'remediation',g='SO42-zone'),SO([3,3,4,3],[22],'remediation',g='SO42-zone'),SO([3,4,3,3],[24],'remediation'),SO(None,None,'remediation',m=0,mode='natural'),SO(None,None,'remediation',m=1,mode='fi'),
 RL([3,3,4,3],[4],'remediation',g='RL43-context'),RL([3,3,3,4],[3],'remediation'),RL([3,4,3,3],[23],'remediation',redemand=True),RL(None,None,'remediation',redemand=True,m=0),RE([3,3,4,3],[7],0,'remediation'),
 FA([3,3,4,3],[3],[],'remediation',g='FA44-aces'),FA([3,3,4,3],[7],[0],'remediation',g='FA44-aces'),FA([3,3,3,4],[6],[], 'remediation',twoKings=True),FA([3,4,3,3],[9],[1,2],'remediation'),FA([3,3,4,3],[9],[1,3],'remediation')]
for i,b in enumerate(rem,1):D['remediation'].append(b(f'ORIG-CALL-V39-E99-{i:02d}'))
D['schema']='QPJB2-ENCHERES-V3.9'
pathlib.Path(sys.argv[2]).write_text('window.QPJB2_ORIGINAL_B1='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
(P/'v39-witnesses.json').write_text(json.dumps({'seed':2912264145,'source_baseline_sha256':hashlib.sha256(raw.encode()).hexdigest(),'witnesses':proofs},ensure_ascii=False,indent=2))
print('New situations',len(proofs))
