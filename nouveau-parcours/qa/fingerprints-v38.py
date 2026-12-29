"""Read-only dedup after generation; never copies old exercises or identities.
   Only aggregate numbers and candidate collision IDs are emitted."""
import json,re,subprocess,hashlib,pathlib,sys
repo=pathlib.Path(sys.argv[1])
def git(p):return subprocess.check_output(['git','-C',str(repo),'show','HEAD:'+p],text=True)
def fp(h):
 if not isinstance(h,list) or len(h)!=4 or any(not isinstance(s,list) for s in h):return None
 if sum(map(len,h))!=13 or any(len(set(s))!=len(s) for s in h):return None
 return hashlib.sha256(json.dumps([sorted(s) for s in h],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
prior={}
def add(name,items):
 total=0;valid=0
 if isinstance(items,dict):items=items.values()
 for x in items:
  if not isinstance(x,dict):continue
  total+=1
  g=fp(x.get('hand'))
  if g:valid+=1;prior[g]=1
 return {'records':total,'valid_13_card_hands':valid}
s=json.loads(git('quiz-libre-catalogue.json'))
sources={'quiz-libre':add('quiz-libre',s['cards'])}
f=json.loads(git('fundamentals-data.js').split('=',1)[1].strip().rstrip(';'))
sources['fundamentals']=add('fundamentals',f['items'])
h=git('quizz-parcours-fixe-preview-v17.html')
for m in re.finditer(r'<script[^>]+(?:training-data|fixed-data)[^>]*>(.*?)</script>',h,re.S):
 x=json.loads(m.group(1))
 for name in ('exercises','cards'):
  if name in x:sources['monolith-'+name]=add(name,x[name])
d=json.loads((pathlib.Path(__file__).parent.parent/'data.js').read_text().split('=',1)[1].strip().rstrip(';'))
items=[q for s in d['sessions'][35:] for q in s['questions']]+d['remediation'][136:]
assert len(items)==76
collisions=[q['id'] for q in items if fp(q['hand']) in prior]
print(json.dumps({'sources':sources,'unique_historical_fingerprints':len(prior),'new_decisions':len(items),'exact_collisions':collisions,'published_main':subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()},ensure_ascii=False,indent=2))
assert not collisions
