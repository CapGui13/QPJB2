"""Original new exercises S16–20, append-only. Witness deals never shown to pupils."""
import collections,itertools,random,json,hashlib,sys,pathlib
P=pathlib.Path(__file__).parent
raw=pathlib.Path(sys.argv[1]).read_text()
D=json.loads(raw.split('=',1)[1].strip().rstrip(';'))
assert len(D['sessions'])==15 and sum(len(s['questions']) for s in D['sessions'])==160 and len(D['remediation'])==56
R=['A','R','D','V','10','9','8','7','6','5','4','3','2']; suits=['♠','♥','♦','♣']; hv=dict(zip(R,[4,3,2,1]+[0]*9))
deck={(i,r) for i in range(4) for r in R}; rng=random.Random(2912261620)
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
    q=dict(id=id,kind=kind,prompt='Quelle enchère choisis-tu en Sud ?',choices=opts,answer=answer,explain=explain,hand=h,auction=auction,proof={'rule':rule,'H':hp(h),'shape':shape(h),'contrast':group},origin={'method':'construction indépendante de zéro, tirage sous contraintes; aucun exercice externe','seed':2912261620,'ordinal':len(proofs)+1},teaching=teaching)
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
def lesson(n,title,goal,bs):
    D['sessions'].append(dict(number=n,title=title,goal=goal,questions=[b(f'ORIG-CALL-V34-E{n:02d}-{i:02d}') for i,b in enumerate(bs,1)]))
def pair(sh,pts,change):
    for _ in range(500):
        a=unique(sh,pts)
        b=change(a)
        if b and fp(b) not in used:
            used.add(fp(b));return a,b
    raise RuntimeError('contrast pair')
def swap_card(a,src,dst,howmany=1):
    b=[list(s) for s in a]
    small=[r for r in b[src] if hv[r]==0]
    avail=[r for r in R if hv[r]==0 and r not in b[dst]]
    if len(small)<howmany or len(avail)<howmany:return None
    for _ in range(howmany):b[src].remove(small.pop());b[dst].append(avail.pop())
    return [sorted(s,key=R.index) for s in b]
def increase(a):
    b=[list(s) for s in a]
    for j in (2,3,1):
        choices=[r for r in b[j] if hv[r]==0]
        if choices and 'A' not in b[j]:
            b[j].remove(choices[-1]);b[j].append('A');return [sorted(s,key=R.index) for s in b]
def small_exchange(a):
    b=[list(s) for s in a];j=2
    low=[r for r in b[j] if hv[r]==0];out=[r for r in R if hv[r]==0 and r not in b[j]]
    if low and out:
        b[j].remove(low[-1]);b[j].append(out[-1]);return [sorted(s,key=R.index) for s in b]
f1,f2=pair([2,5,3,3],[8],increase)
s1,s2=pair([3,3,4,3],[8],lambda a:swap_card(a,2,0))
c1,c2=pair([4,3,3,3],[8],small_exchange)
t1,t2=pair([5,3,3,2],[4],lambda a:swap_card(a,0,1,2))
# Guided contrasts: same length with weak vs clearly sufficient values; same
# strength, change just one small card to lengthen a major; fit vs no fit
# changes only the partner's disclosed response; Texas changes major at
# constant length. All physical hands are different, never re-used.
lesson(16,'Changement de couleur au palier 2 et forcing un tour','Reconnaître le changement naturel au palier 2 et l’obligation de répondre.',[
 F(0,[2,3,5,3],range(6,9),2,'recall'),F(0,[2,5,3,3],range(6,9),1,'guided',h=f1,g='F16-force'),F(0,[2,5,3,3],range(12,14),1,'guided',h=f2,g='F16-force'),
 F(0,[2,3,3,5],range(12,14),3),F(1,[3,2,5,3],range(12,14),2),F(0,[2,3,5,3],range(12,14),2),F(1,[3,2,3,5],range(6,9),3),
 B([6,3,2,2],range(12,14)),B([6,2,3,2],range(12,14)),F(0,[2,5,3,3],range(13,15),1),F(1,[2,2,4,5],range(13,15),3)])
lesson(17,'Stayman sur 1SA','Chercher une majeure quatrième et reconnaître les quatre réponses.',[
 N([3,3,4,3],range(8,10)),S([3,3,4,3],range(8,10),'guided',h=s1,g='ST17-majeure'),S([4,3,3,3],range(8,10),'guided',h=s2,g='ST17-majeure'),
 S([3,4,3,3],range(10,12)),S([4,4,3,2],range(8,10)),O([3,3,4,3],range(15,18)),O([4,3,3,3],range(15,18)),O([3,4,3,3],range(15,18)),O([4,4,3,2],range(15,18)),S([3,3,4,3],range(10,14)),S([4,3,4,2],range(11,14))])
lesson(18,'Suites simples du Stayman','Choisir contrat de fit ou Sans-Atout, proposition ou manche.',[
 O([3,4,3,3],range(15,18),'recall'),C([4,3,3,3],[8],'2♠','guided',h=c1,g='ST18-fit'),C([4,3,3,3],[8],'2♥','guided',h=c2,g='ST18-fit'),
 C([3,4,3,3],[9],'2♥'),C([4,3,3,3],[11],'2♠'),C([3,4,3,3],[11],'2♦'),C([4,3,3,3],[9],'2♦'),C([3,4,3,3],[12],'2SA'),C([4,3,3,3],[8],'2SA'),C([4,4,3,2],[11],'2♠'),C([3,4,3,3],[11],'2♠')])
lesson(19,'Texas majeur sur 1SA','Transférer vers sa majeure, rectifier avec un fit, s’arrêter avec une main faible.',[
 S([4,3,3,3],range(8,10),'recall'),T([5,3,3,2],range(3,6),'guided',h=t1,g='TX19-majeure'),T([3,5,3,2],range(3,6),'guided',h=t2,g='TX19-majeure'),
 T([6,2,3,2],range(1,5)),T([2,6,3,2],range(2,6)),T([5,3,3,2],range(11,14)),T([3,5,3,2],range(10,13)),X([3,3,4,3],range(15,17),0),X([3,3,3,4],range(15,17),1),PSS([6,2,3,2],range(1,5)),PSS([2,6,2,3],range(1,5))])
lesson(20,'Révision cumulative 4','Distinguer réponses naturelles, forcing, Stayman, Texas et choix de contrat.',[
 F(1,[3,2,5,3],range(13,15),2,'review'),S([3,4,3,3],[8],'review'),T([6,3,2,2],range(2,6),'review'),N([3,3,4,3],[10],'review'),O([4,4,3,2],[16],'review'),C([4,3,3,3],[12],'2♥','review'),F(0,[2,3,3,5],range(6,9),3,'review'),PSS([2,6,2,3],range(2,5),'review'),C([3,4,3,3],[9],'2SA','review'),X([3,3,4,3],[16],0,'review'),C([4,3,3,3],[10],'2♠','review'),B([6,3,2,2],range(12,14),'review')])
rem=[F(0,[2,5,3,3],range(6,9),1,'remediation',g='F16-force'),F(0,[2,5,3,3],range(12,14),1,'remediation',g='F16-force'),B([6,3,2,2],range(12,14),'remediation'),F(1,[3,2,5,3],range(12,14),2,'remediation'),
 S([3,3,4,3],range(8,10),'remediation',g='ST17-majeure'),S([4,3,3,3],range(8,10),'remediation',g='ST17-majeure'),O([3,3,4,3],range(15,18),'remediation'),O([4,4,3,2],range(15,18),'remediation'),O([4,3,3,3],range(15,18),'remediation'),
 C([4,3,3,3],[8],'2♠','remediation',g='ST18-fit'),C([4,3,3,3],[8],'2♥','remediation',g='ST18-fit'),C([3,4,3,3],[12],'2♥','remediation'),C([4,3,3,3],[11],'2♦','remediation'),C([3,4,3,3],[11],'2SA','remediation'),
 T([5,3,3,2],range(3,6),'remediation',g='TX19-majeure'),T([3,5,3,2],range(3,6),'remediation',g='TX19-majeure'),X([3,3,4,3],range(15,17),0,'remediation'),X([3,3,3,4],range(15,17),1,'remediation'),PSS([6,2,3,2],range(1,5),'remediation'),PSS([2,6,2,3],range(1,5),'remediation')]
for i,b in enumerate(rem,1): D['remediation'].append(b(f'ORIG-CALL-V34-E99-{i:02d}'))
D['schema']='QPJB2-ENCHERES-V3.4'
pathlib.Path(sys.argv[2]).write_text('window.QPJB2_ORIGINAL_B1='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
(P/'v34-witnesses.json').write_text(json.dumps({'seed':2912261620,'source_baseline_sha256':hashlib.sha256(raw.encode()).hexdigest(),'witnesses':proofs},ensure_ascii=False,indent=2))
print('76 new situations, 20 sessions',len(proofs))
