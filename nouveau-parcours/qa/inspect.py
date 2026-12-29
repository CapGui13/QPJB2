"""Independent second pass: no imports from generate.py. No network."""
import json,re,sys,collections,pathlib,hashlib
DIR=pathlib.Path(__file__).resolve().parent
def read(p):
 s=pathlib.Path(p).read_text()
 return json.loads(s.split('=',1)[1].strip().rstrip(';'))
old=read(sys.argv[1]);new=read(DIR.parent/'data.js')
witness=json.loads((DIR/'new-witnesses.json').read_text())
assert old['sessions']==new['sessions'][:10]
assert old['remediation']==new['remediation'][:len(old['remediation'])]
assert [s['number'] for s in new['sessions']]==list(range(1,16))
assert [s['number'] for s in new['sessions'][10:] if 'Révision' in s['title']]==[15]
assert all([q.get('teaching') for q in s['questions'][:3]]==['recall','guided','guided'] for s in new['sessions'][10:14])
assert all(q['teaching']=='review' for q in new['sessions'][14]['questions'])
D='♠♥♦♣';values={'A':4,'R':3,'D':2,'V':1,'10':0,'9':0,'8':0,'7':0,'6':0,'5':0,'4':0,'3':0,'2':0};rank_order=list(values)
def cards(h):
 return set((s,x) for s,c in enumerate(h) for x in c)
def hand(h):
 assert len(h)==4 and sum(map(len,h))==13 and len(cards(h))==13
 assert all(x in values for c in h for x in c)
 assert all([rank_order.index(x) for x in c]==sorted(rank_order.index(x) for x in c) for c in h)
 return sum(values[x] for c in h for x in c),tuple(len(c) for c in h)
def hld(h,tr):
 p,l=hand(h);return p+sum({0:3,1:2,2:1}.get(c,0) for i,c in enumerate(l) if i!=tr)+int(l[tr]==4)*2
def legalval(s):
 assert re.fullmatch(r'[1-7](?:♣|♦|♥|♠|SA)',s) or s=='Passe',s
 return -1 if s=='Passe' else int(s[0])*5+['♣','♦','♥','♠','SA'].index(s[1:])
def from_public(q):
 p,l=hand(q['hand']);a=q['auction'];kind=q['kind'];calls=[x.split(' : ') for x in a];seq=[c for _,c in calls]
 if seq==['à toi d’ouvrir']:
  if kind=='oneNT':assert p in range(15,18) and sorted(l) in ([2,3,4,4],[3,3,3,4]);return '1SA','opening'
  if kind=='openNT':assert p in (20,21) and sorted(l)==[3,3,3,4];return '2SA','opening'
  if kind=='major':assert p in (12,13,14) and l[0]>=5 and l[0]>l[1];return '1♠','opening'
  raise AssertionError(kind)
 if len(seq)==4:
  assert kind=='supportGame' and calls[0][0]=='Sud' and calls[2][0]=='Nord' and seq[0]=='1'+seq[2][1:] and seq[2].startswith('3')
  t=D.index(seq[0][1:]);assert t<2 and l[t]==5 and sorted(l)==[2,3,3,5]
  if p in (17,18):return '4'+D[t],'invite'
  assert p==12 and sum(x in ('A','R') for c in q['hand'] for x in c)<=2 and sum('A' in c for c in q['hand'])<=1
  assert sum(x in ('A','R','D') for x in q['hand'][t])<=1
  return 'Passe','invite'
 assert len(seq)==2 and calls[0][0]=='Nord' and calls[1]==['Est','Passe']
 if seq[0]=='1SA':
  assert kind=='response1SA' and max(l[:2])<=3 and sorted(l)==[3,3,3,4] and p in (6,9)
  return ('Passe' if p<8 else '2SA'),'response'
 assert seq[0] in ('1♠','1♥','1♦','1♣')
 t=D.index(seq[0][1:])
 if kind in ('fitBasic','supportRaise'):
  assert t<2 and max(l)<=4
  if l[t]<3:
   assert t==0 and 6<=p<=9 and l[t]==2
   return '1SA','response'
  d=hld(q['hand'],t)
  assert d==q['proof']['HLD']
  if d<=5:assert l[t]==3 and kind=='fitBasic';return 'Passe','response'
  if d<=10:return '2'+D[t],'response'
  assert d in (11,12) and l[t]==4 and kind=='supportRaise'
  return '3'+D[t],'response'
 if kind=='responseMajor':
  assert t<2 and l[t]<=2 and p in range(3,10) and max(l)<=4
  if p<=4:return 'Passe','response'
  assert p>=6
  return ('1♠' if t==1 and l[0]>=4 else '1SA'),'response'
 if kind=='responseMinor':
  assert t>=2 and p in range(3,10) and max(l)<=4
  if p<=4:return 'Passe','response'
  assert p>=6
  if l[1]>=4:return '1♥','response'
  if l[0]>=4:return '1♠','response'
  assert p in (8,9) and sorted(l)==[3,3,3,4] and (t!=3 or l[2]<=3)
  return '1SA','response'
 raise AssertionError((kind,seq))
all_items=[q for s in new['sessions'] for q in s['questions']]+new['remediation']
# New complete hands cannot be repeats of legacy or new original positions.
assert len({q['id'] for q in all_items})==len(all_items)
assert len({frozenset(cards(q['hand'])) for q in all_items})==len(all_items)
newitems=[q for q in all_items if q['id'] in witness['witnesses']]
assert len(newitems)==76
counts=collections.Counter()
for q in newitems:
 p,l=hand(q['hand'])
 assert q['proof']['H']==p and q['proof']['shape']==list(l),q['id']
 assert q['origin']['method'].startswith('construction indépendante de zéro')
 assert q['origin']['seed']==witness['seed']
 expected,role=from_public(q)
 assert q['answer']==expected,(q['id'],q['answer'],expected)
 counts[q['kind']]+=1
 assert q['answer'] in q['choices'] and len(q['choices'])==len(set(q['choices']))
 last=max([-1]+[legalval(x.split(' : ')[1]) for x in q['auction'] if 'à toi' not in x])
 assert all(c=='Passe' or legalval(c)>last for c in q['choices'])
 # Validate public auction's chronology and legality, excluding initial
 # placeholder for the opening decision.
 names=['Sud','Ouest','Nord','Est'];seq=[a.split(' : ') for a in q['auction'] if 'à toi' not in a];bid=-1
 for i,(seat,call) in enumerate(seq):
  if i:assert seat==names[(names.index(seq[i-1][0])+1)%4]
  if call!='Passe':assert legalval(call)>bid;bid=legalval(call)
 if seq:assert names[(names.index(seq[-1][0])+1)%4]=='Sud'
 proof=witness['witnesses'][q['id']]
 assert proof['hand_fingerprint']=='|'.join(' '.join(c) for c in q['hand'])
 if role=='opening':assert proof['witness'] is None;continue
 deal=proof['witness'];assert set(deal)==set(names) and deal['Sud']==q['hand']
 assert len(set.union(*(cards(h) for h in deal.values())))==52
 for n,h in deal.items():assert len(cards(h))==13 and sum(map(len,h))==13 and all(x in values for s in h for x in s)
 north=deal['Nord'];np=sum(values[x] for s in north for x in s);nl=[len(s) for s in north]
 ep=sum(values[x] for s in deal['Est'] for x in s)
 assert ep<=10 and max(map(len,deal['Est']))<=5
 a=q['auction'][0].split(' : ')[1];t=D.index(a[1:]) if a[1:] in D else -1
 if role=='invite':
  assert nl[t]==4 and np+sum({0:3,1:2,2:1}.get(v,0) for i,v in enumerate(nl) if i!=t)+2 in (11,12)
  wp=sum(values[x] for s in deal['Ouest'] for x in s)
  assert wp<=11 and max(map(len,deal['Ouest']))<=5
 elif a=='1SA':assert np in (15,16,17) and max(nl[:2])<=4 and sorted(nl) in ([2,3,4,4],[3,3,3,4])
 elif t in (0,1):assert np in (12,13,14) and nl[t]==5 and nl[t]>nl[(t+1)%2]
 else:assert np in (12,13,14) and max(nl[:2])<=3 and nl[t]==4 and nl[(5-t)]==3
# Each deliberately paired contrast changed exactly one card, preserving
# honor points but changing the action. No old hands used as seed.
for n in (11,12,13,14):
 q1,q2=new['sessions'][n-1]['questions'][1:3]
 assert len(cards(q1['hand'])-cards(q2['hand']))==len(cards(q2['hand'])-cards(q1['hand']))==1
 assert q1['proof']['H']==q2['proof']['H'] and q1['answer']!=q2['answer']
 assert q1['proof']['contrast']==q2['proof']['contrast']
print(json.dumps({'new_decisions':len(newitems),'valid_answers':len(newitems),'witnesses':sum(witness['witnesses'][q['id']]['witness'] is not None for q in newitems),'contrasts_single_card':4,'curriculum_sessions':len(new['sessions']),'old_identical':140,'fingerprints_unique':len(all_items),'new_by_kind':dict(counts)},ensure_ascii=False,indent=2))
