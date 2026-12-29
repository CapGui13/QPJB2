"""Original new exercises S21–25, append-only. Witness deals never shown to pupils."""
import collections,itertools,random,json,hashlib,sys,pathlib
P=pathlib.Path(__file__).parent
raw=pathlib.Path(sys.argv[1]).read_text()
D=json.loads(raw.split('=',1)[1].strip().rstrip(';'))
assert len(D['sessions'])==20 and sum(len(s['questions']) for s in D['sessions'])==216 and len(D['remediation'])==76
R=['A','R','D','V','10','9','8','7','6','5','4','3','2']; suits=['♠','♥','♦','♣']; hv=dict(zip(R,[4,3,2,1]+[0]*9))
deck={(i,r) for i in range(4) for r in R}; rng=random.Random(2912262125)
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
    q=dict(id=id,kind=kind,prompt='Quelle enchère en Sud ?',choices=opts,answer=answer,explain=explain,hand=h,auction=auction,proof={'rule':rule,'H':hp(h),'shape':shape(h),'contrast':group},origin={'method':'construction indépendante de zéro, tirage sous contraintes; aucun exercice externe','seed':2912262125,'ordinal':len(proofs)+1},teaching=teaching)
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
# Explicit, four-item corrigendum, without overwriting V3.4 or changing
# prior hands/IDs. Three changes use the verified Heart codes of QPJB #164;
# no assertion about the unverified Spade invitation code.
olditems=[q for s in D['sessions'] for q in s['questions']]+D['remediation']
fixes={}
for q in olditems:
 if q.get('proof',{}).get('rule')!='stayman-suite' or 'Nord : 2SA' not in q['auction']:continue
 before=json.loads(json.dumps(q));ans=q['answer']
 if ans=='3♠':
    q['auction']=[x.replace('Nord : 2SA','Nord : 2♠') for x in q['auction']]
    q['choices']=['3SA','2SA','3♥','3♠','4♥','4♠']
    q['explain']='Nord a quatre Piques, sans quatre Cœurs. Le fit est établi. Avec 8 H réguliers, propose la manche à 3♠.'
    W=witness(q['hand'],[z for z in reg if sresponse(z)=='2♠'],range(15,18))
 else:
    assert ans in ('3♥','4♥')
    q['answer']='3♣' if ans=='3♥' else '4♣'
    q['choices']=['3♣','3♠','3SA','4♣','4♥']
    q['explain']=f"Nord a montré les deux majeures quatrièmes ; le fit Cœur est établi. Avec {hp(q['hand'])} H, "+('3♣ est le relais conventionnel qui invite à la manche à Cœur.' if ans=='3♥' else '4♣ est le transfert conventionnel pour que l’ouvreur joue 4♥.')
    W=json.loads((P.parent.parent/'candidat-v34'/'qa'/'v34-witnesses.json').read_text())['witnesses'][q['id']]['witness']
 q['proof']['rule']='stayman-suite-corrige'
 fixes[q['id']]={'before':before,'after':q,'witness':W,'authority':'CapGui13/QPJB PR #164, LOT18 (3♣ invitation Cœur ; 4♣ transfert manche Cœur). Cas Pique replacé dans le contexte attesté 2♠.'}
assert len(fixes)==4

def txsuite(i,sh,pts,t='practice',h=None,g=''):
 h=h or unique(sh,pts); m=0 if sh[0]>=5 else 1;L=sh[m];H=hp(h);assert L in (5,6) and sh[1-m]<4
 a='2♥' if m==0 else '2♦';b='2'+suits[m]
 if H<=4:ans='Passe';why='Main faible. La rectification permet de jouer la partielle.'
 elif L==5:
    ans='2SA' if H==8 else '3SA';assert H in (8,11,12) and sorted(sh)==[2,3,3,5]
    why=f'Cinq cartes seulement, main régulière. La rectification sur 1SA est obligatoire et ne garantit pas trois atouts : '+('propose la manche à 2SA.' if H==8 else 'annonce 3SA ; l’ouvreur choisira avec ou sans fit.')
 else:
    assert H>=11 or H==7
    ans=('3' if H==7 else '4')+suits[m]
    why=f'Six cartes face à une main régulière garantissent au moins huit atouts. '+('Avec 7 H et deux doubletons utiles hors atout, propose la manche à '+ans+'.' if H==7 else 'Force nette de manche : '+ans+'.')
 return form(i,'texasSuite',h,seq('1SA',a,b),ans,['Passe','2SA','3SA','3'+suits[m],'4'+suits[m]],f'{H} H, {L} cartes à {suits[m]}. '+why,t,'texas-suite',reg,range(15,17),group=g)

def stay2(i,sh,pts,t='practice'):
 h=unique(sh,pts);H=hp(h);assert max(sh[:2])<=4
 if max(sh[:2])==4:
    ans='3♣';why='Une majeure quatrième et la force suffisante pour la manche : 3♣ Stayman sur 2SA.'
 else:
    ans='3SA' if H>=5 else 'Passe';why='Pas de majeure à explorer. '+('La force de manche est acquise, 3SA.' if H>=5 else 'Force très faible, Passe.')
 return form(i,'nt2Conventions',h,resp('2SA'),ans,['Passe','3♣','3SA'],f'{H} H. '+why,t,'stayman2-response',reg,[20,21])

def stay2open(i,sh,pts,t='practice'):
 h=unique(sh,pts);a=sresponse(sh);ans='3'+a[1:];assert a!='2SA' or ans=='3SA'
 meaning={'3♦':'pas de majeure quatrième','3♥':'quatre Cœurs, pas quatre Piques','3♠':'quatre Piques, pas quatre Cœurs','3SA':'deux majeures quatrièmes'}
 return form(i,'nt2Conventions',h,op('2SA','3♣'),ans,['Passe','3♦','3♥','3♠','3SA'],f'Le Stayman est au palier 3 : réponds {ans}, {meaning[ans]}.',t,'stayman2-opener',[z for z in reg if max(z[:2])==4],range(5,9))

def tx2(i,sh,pts,m,t='practice'):
 h=unique(sh,pts);assert sh[m]>=5 and sh[1-m]<4;ans='3♥' if m==0 else '3♦'
 return form(i,'nt2Conventions',h,resp('2SA'),ans,['Passe','3♣','3♦','3♥','3♠','3SA'],f'{hp(h)} H avec {sh[m]} cartes à {suits[m]}. Sur 2SA, le Texas majeur se fait au palier 3 : {ans}.',t,'texas2-response',reg,[20,21])

def tx2open(i,sh,pts,m,t='practice',h=None,g=''):
 h=h or unique(sh,pts);assert sh[m] in (2,3,4);a='3♥' if m==0 else '3♦'
 ans='3'+suits[m] if sh[m]>=3 else '3SA'
 meaning=f'{sh[m]} cartes dans la majeure demandée. '+('Rectification fittée au palier 3.' if sh[m]>=3 else 'Seulement deux cartes : dans l’accord QPJB, annonce 3SA, pas la rectification.')
 return form(i,'nt2Conventions',h,op('2SA',a),ans,['Passe','3'+suits[m],'3SA','4'+suits[m]],meaning,t,'texas2-opener',[z for z in itertools.permutations([5,3,3,2]) if z[m]==5],range(5,9),group=g)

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
 origin=dict(method='construction indépendante de zéro, tirage sous contraintes; aucun exercice externe',seed=2912262125,ordinal=len(proofs)+1)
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
def lesson(n,title,goal,bs):
 D['sessions'].append(dict(number=n,title=title,goal=goal,questions=[b(f'ORIG-CALL-V35-E{n:02d}-{i:02d}') for i,b in enumerate(bs,1)]))
TS=lambda *a,**k:build(txsuite,*a,**k)
S2=lambda *a,**k:build(stay2,*a,**k)
O2=lambda *a,**k:build(stay2open,*a,**k)
T2=lambda *a,**k:build(tx2,*a,**k)
X2=lambda *a,**k:build(tx2open,*a,**k)
INT=lambda *a,**k:build(inter,*a,**k)
CF=lambda *a,**k:build(compfit,*a,**k)
OR=lambda *a,**k:build(opening,*a,**k)
# Guided paired hands on same force: 5 to 6 cards (both clear game zone),
# opening 2SA with 2 or 3 actual trump cards, same point count.
def pair(sh,pts,change,test=lambda h:True):
 for _ in range(1000):
  a=unique(sh,pts,test);b=change(a)
  if b and fp(b) not in used:used.add(fp(b));return a,b
 raise RuntimeError('contrast')
def move(a,src,dst):
 b=[list(s) for s in a];x=[r for r in b[src] if hv[r]==0];y=[r for r in R if hv[r]==0 and r not in b[dst]]
 if not x or not y:return None
 b[src].remove(x[-1]);b[dst].append(y[-1]);return [sorted(s,key=R.index) for s in b]
a,b=pair([5,3,3,2],[11],lambda h:move(h,1,0))
x1,x2=pair([2,3,4,4],[20],lambda h:move(h,2,0))
def ace_in(a,m,src=None):
 b=[list(s) for s in a]; src=m if src is None else src
 low=[r for r in b[src] if hv[r]==0]
 if low and 'A' not in b[m]:
    b[src].remove(low[-1]);b[m].append('A');return [sorted(s,key=R.index) for s in b]
i1,i2=pair([5,3,3,2],[5],lambda h:ace_in(h,0),lambda h:quality(h,0)==1 and 'D' in h[0])
f1,f2=pair([2,4,4,3],[3],lambda h:ace_in(h,0,1))

lesson(21,'Suites simples du Texas majeur','Choisir entre partielle, proposition et manche, à SA ou dans la majeure.',[
 PSS([6,2,3,2],range(2,5),'recall'),TS([5,3,3,2],[11],'guided',h=a,g='TX21-longueur'),TS([6,2,3,2],[11],'guided',h=b,g='TX21-longueur'),
 TS([3,5,3,2],[8]),TS([3,5,3,2],[12]),TS([2,6,3,2],[11]),TS([6,2,3,2],[7]),TS([2,6,3,2],[7]),TS([5,3,3,2],[8]),TS([6,2,3,2],[3]),TS([3,5,2,3],[3])])
# S22 contrasts: same 20 H and suit holdings except a small card changes the
# known fit. A direct 3SA on 2SA Texas with two cards is QPJB #759.
# There is no invented treatment for 2SA maximum or doubleton at 1SA.
lesson(22,'Stayman et Texas sur 2SA','Transposer les codes au palier 3 et reconnaître la rectification fittée.',[
 N([3,3,4,3],[11],'recall'),X2([2,3,4,4],[20],0,'guided',h=x1,g='TX22-fit'),X2([3,3,3,4],[20],0,'guided',h=x2,g='TX22-fit'),
 S2([4,3,3,3],[6]),S2([3,3,4,3],[6]),O2([3,3,4,3],[20]),O2([4,3,3,3],[21]),O2([3,4,3,3],[20]),O2([4,4,3,2],[21]),T2([3,5,3,2],[6],1),T2([5,3,3,2],[6],0)])
lesson(23,'Intervenir naturellement au palier 1','Distinguer une intervention économique utile d’une main qu’il faut passer.',[
 OR([5,3,3,2],[13],'recall'),INT([5,3,3,2],[5],1,0,'guided',h=i1,g='INT23-force'),INT([5,3,3,2],[9],1,0,'guided',h=i2,g='INT23-force'),
 INT([3,5,3,2],range(9,13),2,1),INT([5,3,3,2],range(9,13),2,0),INT([5,3,2,3],range(9,13),3,0),INT([2,5,3,3],range(9,13),3,1),INT([5,3,3,2],range(3,6),1,0),INT([3,5,3,2],range(3,6),2,1),INT([5,3,3,2],range(3,6),2,0),INT([3,5,2,3],range(9,13),3,1)])
lesson(24,'Premier fit compétitif après intervention','Soutenir simplement l’intervention du partenaire quand le fit et les valeurs le justifient.',[
 INT([5,3,3,2],range(10,13),1,0,'recall'),CF([3,3,4,3],[7],2,0,'guided',h=f2,g='CF24-fit'),CF([2,4,4,3],[3],2,0,'guided',h=f1,g='CF24-fit'),
 CF([3,4,3,3],[8],3,0),CF([4,3,3,3],[7],2,1),CF([3,3,4,3],[9],3,1),CF([3,3,4,3],[7],3,0),CF([3,2,4,4],[3],2,1),CF([2,4,3,4],[2],3,0),CF([4,3,3,3],[8],3,1),CF([3,4,3,3],[9],2,0)])
lesson(25,'Bilan du niveau 1','Choisir une enchère sur des situations nouvelles mêlant ouvertures, réponses, conventions et compétition.',[
 OR([5,3,3,2],[14]),N([3,3,4,3],[8],'review'),F(0,[2,3,5,3],range(12,14),2,'review'),S([4,3,3,3],[9],'review'),
 TS([3,5,3,2],[11],'review'),INT([5,3,3,2],range(10,13),1,0,'review'),CF([3,4,3,3],[8],3,0,'review'),O2([4,4,3,2],[20],'review'),
 OR([3,3,4,3],[16]),C([3,4,3,3],[11],'2♥','review'),T2([2,6,3,2],[6],1,'review'),X2([3,3,4,3],[21],0,'review'),
 OR([3,3,4,3],[3]),CF([3,2,4,4],[3],3,1,'review'),F(1,[3,2,5,3],range(6,9),2,'review'),TS([6,2,3,2],[11],'review')])
rem=[TS([5,3,3,2],[8],'remediation'),TS([5,3,3,2],[11],'remediation',g='TX21-longueur'),TS([6,2,3,2],[11],'remediation',g='TX21-longueur'),TS([2,6,3,2],[7],'remediation'),TS([3,5,3,2],[3],'remediation'),
 S2([4,3,3,3],[7],'remediation'),O2([4,3,3,3],[20],'remediation'),O2([4,4,3,2],[21],'remediation'),T2([3,5,3,2],[6],1,'remediation'),X2([2,3,4,4],[20],0,'remediation'),
 INT([5,3,3,2],[5],1,0,'remediation',g='INT23-force'),INT([5,3,3,2],[10],1,0,'remediation',g='INT23-force'),INT([3,5,3,2],range(9,13),2,1,'remediation'),INT([3,5,2,3],range(3,6),3,1,'remediation'),INT([5,3,3,2],range(9,13),2,0,'remediation'),
 CF([3,4,3,3],[8],3,0,'remediation'),CF([3,3,4,3],[8],2,0,'remediation',g='CF24-fit'),CF([2,4,4,3],[3],2,0,'remediation',g='CF24-fit'),CF([4,3,3,3],[8],3,1,'remediation'),CF([3,2,4,4],[2],2,1,'remediation')]
for i,b in enumerate(rem,1):D['remediation'].append(b(f'ORIG-CALL-V35-E99-{i:02d}'))
# Inspector refinement: a constructive competing-pass witness should not
# suggest an obvious response with 6–7 H, another four-card major or minor
# fit. Regenerate only witness cards and use a distinct RNG after all the
# exercises have been determined, preserving all pupil data and answers.
rng=random.Random(2912262126)
for q in [q for s in D['sessions'][20:] for q in s['questions']]+D['remediation'][76:]:
 if q['proof']['rule']!='competitive-fit':continue
 h=q['hand'];H=hp(h);enemy=suits.index(q['auction'][0][-1]);m=suits.index(q['auction'][1][-1])
 def strict(e):return hp(e)<=5 or hp(e)<=7 and max(shape(e))<=4 and len(e[1-m])<=3 and len(e[enemy])<=3
 oldw=proofs[q['id']]['witness']
 if strict(oldw['Est']):continue
 avail=deck-cards(h)
 for _ in range(1500):
    n=deal(rng.choice(major(m)),range(10,15),avail,lambda x:quality(x,m)>=2 and any(c in x[m] for c in ('A','R')),350)
    if n:
      try:
        W=complete3(h,n,'Ouest',enemy,range(18,20),strict)
        proofs[q['id']]['witness']=W;break
      except RuntimeError:pass
 else:raise RuntimeError(('strict witness',q['id']))
D['schema']='QPJB2-ENCHERES-V3.5'
pathlib.Path(sys.argv[2]).write_text('window.QPJB2_ORIGINAL_B1='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
(P/'v35-witnesses.json').write_text(json.dumps({'seed':2912262125,'source_baseline_sha256':hashlib.sha256(raw.encode()).hexdigest(),'witnesses':proofs},ensure_ascii=False,indent=2))
(P/'v35-corrigendum.json').write_text(json.dumps(fixes,ensure_ascii=False,indent=2))
print('New situations',len(proofs),'corrected',len(fixes))
