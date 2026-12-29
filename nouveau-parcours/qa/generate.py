"""Append-only original lessons 11–15. No external exercise banks read.
   Baseline is only the positively attested original V3.2 curriculum."""
import json, random, re, itertools, collections, pathlib, hashlib, sys
HERE=pathlib.Path(__file__).resolve().parent
BASE=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent/'data.js'
OUT=pathlib.Path(sys.argv[2]) if len(sys.argv)>2 else HERE.parent/'data.js'
raw=BASE.read_text()
base=json.loads(raw.removeprefix('window.QPJB2_ORIGINAL_B1=').rstrip().removesuffix(';'))
assert len(base['sessions'])==10, 'start from exact V3.2 baseline'
seed=2912261135
rng=random.Random(seed)
RANKS=['A','R','D','V','10','9','8','7','6','5','4','3','2'];H={'A':4,'R':3,'D':2,'V':1}
SUITS=['♠','♥','♦','♣']
deck={(s,r) for s in range(4) for r in RANKS}
def hcp(h):return sum(H.get(r,0) for ss in h for r in ss)
def shape(h):return [len(s) for s in h]
def fp(h):return '|'.join(' '.join(sorted(s,key=RANKS.index)) for s in h)
existing={fp(q['hand']) for q in itertools.chain(*(s['questions'] for s in base['sessions']),base['remediation'])}
used=set(existing); proofs={}
def draw(lengths,points,available=deck,extra=lambda h:True):
    buckets=[[r for r in RANKS if (s,r) in available] for s in range(4)]
    if isinstance(points,int):points=[points]
    if any(n>len(a) for n,a in zip(lengths,buckets)):return None
    for _ in range(10000):
        x=[sorted(rng.sample(a,n),key=RANKS.index) for a,n in zip(buckets,lengths)]
        if hcp(x) in points and extra(x):return x
    return None
def unique(lengths,points,extra=lambda h:True):
    for _ in range(300):
        h=draw(lengths,points,extra=extra)
        if h and fp(h) not in used:used.add(fp(h));return h
    raise RuntimeError(('unique',lengths,points))
def hld_known(h,m):
    # All scored responder HLD hands have no 5+ card suit, exactly 3/4 trumps.
    # No HL length points in these hands, ninth trump is counted once by the
    # responder in the direct invitation.
    assert len(h[m]) in (3,4) and max(shape(h))<=4
    return hcp(h)+sum(max(0,3-len(s)) for j,s in enumerate(h) if j!=m)+(2 if len(h[m])==4 else 0)
def context(opening,role='response'):
    if role=='open':return ['Sud : à toi d’ouvrir']
    if role=='invite':
        return [f'Sud : {opening}','Ouest : Passe','Nord : 3'+opening[1:],'Est : Passe']
    return [f'Nord : {opening}','Est : Passe']
def allcards(h):return {(s,r) for s,ss in enumerate(h) for r in ss}
def draw_witness(h,opening,role):
    # Independent constructive witness of a plausible full deal, not visible
    # during the question. No claim that a real opposing pair must pass.
    avail=deck-allcards(h)
    if role=='open':return None
    if role=='invite':
        m=SUITS.index(opening[1:])
        cand=[z for z in itertools.product(range(1,5),repeat=4) if sum(z)==13 and z[m]==4 and max(z)<=4]
        points=range(7,11)
        fit=lambda n:hld_known(n,m) in (11,12)
        bothpass=True
    elif opening in ('1SA','2SA'):
        cand=[z for z in set(itertools.permutations([4,3,3,3]))|set(itertools.permutations([4,4,3,2]))]
        cand.sort(); points=range(15,18) if opening=='1SA' else range(20,22); fit=lambda n:True;bothpass=False
    elif opening[1:] in SUITS[:2]:
        m=SUITS.index(opening[1:]);cand=[z for z in set(itertools.permutations([5,3,3,2])) if z[m]==5];cand.sort()
        points=range(12,15);fit=lambda n:True;bothpass=False
    else:
        m=SUITS.index(opening[1:]);cand=[z for z in set(itertools.permutations([4,3,3,3])) if z[m]==4];cand.sort()
        points=range(12,15);fit=lambda n:True;bothpass=False
    for _ in range(500):
        n=draw(rng.choice(cand),points,avail,fit)
        if not n:continue
        remainder=sorted(avail-allcards(n),key=lambda c:(c[0],RANKS.index(c[1])))
        for _ in range(200):
            cards=rng.sample(remainder,13)
            e=[[r for s,r in cards if s==i] for i in range(4)]
            w=[[r for s,r in remainder if s==i and (s,r) not in cards] for i in range(4)]
            # Est a passé; Ouest a aussi passé après 1M-3M, or not yet played.
            if hcp(e)<=10 and max(shape(e))<=5 and (not bothpass or hcp(w)<=11 and max(shape(w))<=5):
                return {'Sud':h,'Nord':n,'Est':e,'Ouest':w}
    raise RuntimeError(('witness missing',opening,role,fp(h)))
def call_value(a):return -1 if a=='Passe' else int(a[0])*5+['♣','♦','♥','♠','SA'].index(a[1:])
def shuffled_options(answer,opening,role):
    if role=='open':options=['Passe','1♠','1♥','1♦','1♣','1SA','2SA']
    elif role=='invite':options=['Passe','4'+opening[1:],'3SA']
    elif opening in ('1SA','2SA'):options=['Passe','3SA']+(['2SA'] if opening=='1SA' else [])
    else:
        options=['Passe','1SA','1♥','1♠','1♦','2♥','2♠','3♥','3♠','2SA']
        options=[a for a in options if a=='Passe' or call_value(a)>call_value(opening)]
        # Keep relevant distractors rather than three rows of unrelated calls.
        preferred=['Passe','1SA',('2'+opening[1:] if opening[1:] in SUITS[:2] else None),('3'+opening[1:] if opening[1:] in SUITS[:2] else None),'1♥','1♠','1♦','2SA','2♥','2♠']
        options=[a for a in preferred if a in options]
        options=list(dict.fromkeys([answer]+options))[:6]
    if answer not in options:options.append(answer)
    rng.shuffle(options);return options
def make(id,kind,h,opening,role,answer,explain,teaching,contrast,rule):
    proof={'type':role,'H':hcp(h),'shape':shape(h),'opening':opening,'rule':rule,'contrast':contrast}
    if kind in ('fitBasic','supportRaise') and opening[1:] in SUITS[:2] and len(h[SUITS.index(opening[1:])]) in (3,4):
        proof['HLD']=hld_known(h,SUITS.index(opening[1:]))
    origin={'method':'construction indépendante de zéro, tirage sous contraintes; aucun exercice externe','seed':seed,'ordinal':len(proofs)+1}
    q={'id':id,'kind':kind,'prompt': 'Quelle est ta réponse à '+opening+' ?' if role=='response' else 'Sud a ouvert de '+opening+'. Nord propose la manche. Quelle est la redemande ?' if role=='invite' else 'Sud doit-il ouvrir ? Quelle est son enchère ?',
       'choices':shuffled_options(answer,opening,role),'answer':answer,'explain':explain,'hand':h,'auction':context(opening,role),'proof':proof,'origin':origin,'teaching':teaching}
    proofs[id]={'hand_fingerprint':fp(h),'witness':draw_witness(h,opening,role)}
    return q
def support(id,kind,m,lengths,points,teaching,contrast,h=None):
    if h is None:h=unique(lengths,points)
    tr=len(h[m]);opening='1'+SUITS[m];HLD=hld_known(h,m) if tr in (3,4) else None
    bonus=(f' : +{HLD-hcp(h)} de distribution' if HLD is not None and HLD>hcp(h) else ' : aucun bonus de distribution')
    if tr<=2:answer='1SA';explain=f'{hcp(h)} H, seulement {tr} atouts dans la majeure nommée par Nord. Un fit de huit cartes n’est pas garanti. Pas de nouvelle majeure annonçable au palier de 1 : 1SA de recours.'
    elif HLD<=5:answer='Passe';explain=f'{tr} atouts : le fit est trouvé. {hcp(h)} H, {HLD} HLD{bonus} ; force trop faible pour soutenir dans les cas francs étudiés : Passe.'
    elif HLD<=10:answer='2'+SUITS[m];explain=f'{tr} atouts : Nord en promet au moins cinq. {hcp(h)} H et {HLD} HLD{bonus} ; soutien simple à {answer}, non forcing.'
    else:
        assert tr==4 and HLD in (11,12);answer='3'+SUITS[m];explain=f'Quatre atouts, au moins neuf dans le camp. {hcp(h)} H, {HLD} HLD (dont 2 pour le neuvième atout) : dans notre accord de travail, soutien à saut propositionnel à {answer}.'
    return make(id,kind,h,opening,'response',answer,explain,teaching,contrast,'fit-direct-v1')
def invite(id,m,points,teaching,contrast):
    lengths=[3,3,3,2];lengths[m]=5;lengths[(m+1)%2]=3;lengths[2]=3;lengths[3]=2
    assert sum(lengths)==13
    h=unique(lengths,points,lambda h:points>=17 or (sum(r in ('A','R') for s in h for r in s)<=2 and sum('A' in suit for suit in h)<=1 and sum(r in ('A','R','D') for r in h[m])<=1))
    answer='4'+SUITS[m] if hcp(h)>=17 else 'Passe'
    explain=f'Nord a proposé la manche avec quatre atouts et 11–12 HLD (accord travaillé). Sud a {hcp(h)} H, cinq atouts et une main régulière. '+('Force nettement supérieure au minimum : accepte à '+answer+'.' if answer!='Passe' else 'Minimum régulier sans plus-value marquée : refuse la proposition dans l’accord de travail.')
    return make(id,'supportGame',h,'1'+SUITS[m],'invite',answer,explain,teaching,contrast,'raise-invitation-v1')
def major(id,m,lengths,points,teaching,contrast,h=None):
    if h is None:h=unique(lengths,points)
    hc=hcp(h);tr=len(h[m]);assert tr<=2
    if hc<=4:answer='Passe';reason='Force trop faible pour répondre ; aucune valeur de soutien.'
    elif m==1 and len(h[0])>=4:answer='1♠';reason='Quatre Piques ou plus, accessibles au palier de 1 : annonce-les naturellement.'
    else:
        answer='1SA';reason='Pas de fit et pas de majeure annonçable au palier de 1 ; 1SA naturel de recours, non forcing dans le profil QPJB.'
    return make(id,'responseMajor',h,'1'+SUITS[m],'response',answer,f'{hc} H et {tr} atouts dans la majeure du partenaire. {reason}',teaching,contrast,'reply-major-v1')
def minor(id,m,lengths,points,teaching,contrast,h=None):
    if h is None:h=unique(lengths,points)
    hc=hcp(h);assert m in (2,3) and hc in (3,4,6,7,8,9)
    if hc<=4:answer='Passe';reason='Force trop faible pour répondre à cette ouverture.'
    elif max(len(h[0]),len(h[1]))>=4:
        # only clear fours, or equal 4–4: order of economical major replies.
        assert len(h[0])<=4 and len(h[1])<=4
        answer='1♥' if len(h[1])>=4 else '1♠'
        reason=('Deux majeures quatrièmes : nomme d’abord les Cœurs, puis les Piques seront encore accessibles.' if len(h[0])==len(h[1])==4 else f'Une majeure quatrième : {answer} recherche le fit majeur au palier de 1.')
    else:
        assert hc in (8,9) and (m!=3 or len(h[2])<=3) and len(h[m])<=4 and sorted(shape(h))==[3,3,3,4]
        answer='1SA';reason='Main régulière sans majeure quatrième ni couleur à annoncer au palier de 1 : réponse naturelle de 1SA.'
    return make(id,'responseMinor',h,'1'+SUITS[m],'response',answer,f'{hc} H, {len(h[0])} Piques et {len(h[1])} Cœurs. {reason}',teaching,contrast,'reply-minor-v1')
def recall(id,kind,variant,teaching='recall'):
    if kind=='oneNT':
        h=unique([3,3,4,3],variant);opening='';answer='1SA';e=f'{hcp(h)} H réguliers sans majeure cinquième, dans la zone de 1SA.'
        return make(id,kind,h,opening,'open',answer,e,teaching,'ancien-1SA','opening-nt-v32')
    elif kind=='openNT':
        h=unique([4,3,3,3],variant);return make(id,kind,h,'','open','2SA',f'{hcp(h)} H, réguliers sans majeure cinquième : ouverture de 2SA.',teaching,'ancien-2SA','opening-nt-v32')
    elif kind=='major':
        h=unique([5,3,4,1],variant);return make(id,kind,h,'','open','1♠',f'{hcp(h)} H, cinq Piques : ouverture naturelle de 1♠.',teaching,'ancien-majeure','opening-major-v32')
    elif kind=='response1SA':
        h=unique([3,3,3,4],variant);a='Passe' if hcp(h)<=7 else '2SA' if hcp(h)<=9 else '3SA'
        e=f'{hcp(h)} H, main régulière sans majeure à explorer : '+('pas de force de manche, Passe.' if a=='Passe' else 'proposition 2SA.' if a=='2SA' else 'la manche est acquise, 3SA.')
        return make(id,kind,h,'1SA','response',a,e,teaching,'ancien-reponse-SA','response-nt-v32')
    raise ValueError(kind)
def contrast_pair(kind,opening,base_shape,points,from_suit,to_suit):
    # one small card iff a rank absent in target suit is transferable; no
    # card identity reused across hands as a duplicate complete holding.
    for _ in range(100):
        a=unique(base_shape,points)
        for r in a[from_suit]:
            if r in H or r in a[to_suit]:continue
            b=[s[:] for s in a];b[from_suit].remove(r);b[to_suit].append(r);b[to_suit].sort(key=RANKS.index)
            if fp(b) not in used:
                used.add(fp(b));return a,b
    raise RuntimeError('contrast')
def sess(n,title,goal,builders):
    qs=[]
    for i,b in enumerate(builders,1):qs.append(b(f'ORIG-CALL-V33-E{n:02d}-{i:02d}'))
    base['sessions'].append({'number':n,'title':title,'goal':goal,'questions':qs})
def S(kind,m,l,p,t='practice',c='',h=None):return lambda id:support(id,kind,m,l,p,t,c,h)
def M(m,l,p,t='practice',c='',h=None):return lambda id:major(id,m,l,p,t,c,h)
def I(m,p,t='practice',c=''):return lambda id:invite(id,m,p,t,c)
def N(m,l,p,t='practice',c='',h=None):return lambda id:minor(id,m,l,p,t,c,h)
def R(k,p,t='recall'):return lambda id:recall(id,k,p,t)
# S11: one small-card change creates the eight-card fit; same points, new
# distribution. First two guided, then independent production.
a,b=contrast_pair('fitBasic','1♠',[2,3,4,4],7,2,0)
sess(11,'Premières enchères fittées et réévaluation HLD','Choisir une enchère de soutien ou une alternative selon le fit établi et les valeurs.',[
 R('oneNT',16),S('fitBasic',0,None,None,'guided','FIT11-8',a),S('fitBasic',0,None,None,'guided','FIT11-8',b),
 S('fitBasic',0,[3,4,3,3],6),S('fitBasic',1,[3,3,4,3],7),S('fitBasic',0,[3,4,4,2],6,'practice','HLD-D'),
 S('fitBasic',1,[3,3,3,4],3,'practice','fit-faible'),S('fitBasic',0,[3,3,4,3],8),
 S('fitBasic',1,[3,3,4,3],9),S('fitBasic',0,[2,3,4,4],8),S('fitBasic',0,[3,3,3,4],4,'practice','fit-faible')])
# S12: natural direct raises with 3/4 trumps; game conclusion as opener
# responding to the explicitly defined four-trump limit raise.
a,b=contrast_pair('supportRaise','1♠',[3,3,4,3],9,2,0)
sess(12,'Soutiens naturels sur ouverture majeure','Distinguer soutien simple, proposition et manche.',[
 R('response1SA',9),S('supportRaise',0,None,None,'guided','FIT12-9',a),S('supportRaise',0,None,None,'guided','FIT12-9',b),
 S('supportRaise',1,[3,4,3,3],9),S('supportRaise',0,[4,3,4,2],8),
 I(0,17),I(1,12),S('supportRaise',1,[3,3,4,3],8),I(1,18),I(0,12),S('supportRaise',1,[3,4,4,2],9)])
a,b=contrast_pair('responseMajor','1♥',[3,2,4,4],8,2,0)
sess(13,'Répondre sans fit à une majeure','Chercher une couleur naturelle ou 1SA de recours.',[
 R('major',13),M(1,None,None,'guided','RM13-1',b),M(1,None,None,'guided','RM13-1',a),
 M(0,[2,4,4,3],7),M(1,[4,2,3,4],6),M(0,[2,4,3,4],9),M(1,[3,2,4,4],6),
 M(0,[2,3,4,4],4),M(1,[4,2,4,3],3),M(1,[4,2,4,3],9),M(0,[2,4,3,4],6)])
a,b=contrast_pair('responseMinor','1♣',[4,4,2,3],8,1,2)
sess(14,'Réponses à une mineure : majeure et SA','Privilégier la recherche du fit majeur puis choisir SA ou couleur.',[
 R('openNT',21),N(3,None,None,'guided','RM14-44',a),N(3,None,None,'guided','RM14-44',b),N(2,[3,4,3,3],6),N(3,[4,3,3,3],7),N(3,[3,3,3,4],8),N(2,[3,3,4,3],9),N(2,[4,4,2,3],8),N(3,[4,3,3,3],3),N(2,[3,4,3,3],4),N(3,[3,3,3,4],9)])
sess(15,'Révision cumulative 3','Lire les promesses des ouvertures et déterminer une réponse adaptée.',[
 S('supportRaise',1,[3,4,3,3],10,'review'),R('oneNT',17,'review'),M(0,[2,4,4,3],8,'review'),
 N(3,[3,3,3,4],8,'review'),I(1,17,'review'),S('fitBasic',0,[3,4,3,3],7,'review'),R('response1SA',6,'review'),
 M(1,[4,2,3,4],8,'review'),N(2,[4,4,2,3],7,'review'),I(0,12,'review'),S('fitBasic',1,[3,3,4,3],3,'review'),R('major',14,'review')])
remedy=[
 S('fitBasic',0,[2,3,4,4],7,'remediation','FIT11-8'),S('fitBasic',0,[3,3,4,3],7,'remediation','FIT11-8'),
 S('fitBasic',0,[3,4,4,2],7,'remediation','HLD-D'),S('fitBasic',1,[3,3,4,3],4,'remediation','fit-faible'),
 S('supportRaise',0,[3,3,4,3],9,'remediation','FIT12-9'),S('supportRaise',0,[4,3,3,3],9,'remediation','FIT12-9'),
 S('supportRaise',1,[3,4,4,2],8,'remediation'),S('supportRaise',1,[3,3,4,3],7,'remediation'),
 I(0,12,'remediation'),I(1,12,'remediation'),I(1,17,'remediation'),I(0,18,'remediation'),
 M(1,[4,2,3,4],8,'remediation','RM13-1'),M(1,[3,2,4,4],8,'remediation','RM13-1'),M(0,[2,4,3,4],9,'remediation'),M(0,[2,4,4,3],4,'remediation'),
 N(3,[4,4,2,3],8,'remediation','RM14-44'),N(3,[4,3,3,3],8,'remediation','RM14-44'),N(2,[3,3,4,3],9,'remediation'),N(2,[3,4,3,3],4,'remediation')]
for i,b in enumerate(remedy,1):base['remediation'].append(b(f'ORIG-CALL-V33-E98-{i:02d}'))
base['schema']='QPJB2-ENCHERES-V3.3'
OUT.write_text('window.QPJB2_ORIGINAL_B1='+json.dumps(base,ensure_ascii=False,separators=(',',':'))+';\n')
(HERE/'new-witnesses.json').write_text(json.dumps({'seed':seed,'source_baseline_sha256':hashlib.sha256(raw.encode()).hexdigest(),'witnesses':proofs},ensure_ascii=False,indent=2))
print(f'new {len(proofs)} situations, {len(base["sessions"])} sessions, {sum(len(s["questions"]) for s in base["sessions"])} main, {len(base["remediation"])} remediation')
