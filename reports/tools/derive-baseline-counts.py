# Run from the repository root; records baseline counts without editing predictions.
from pathlib import Path
import re,json
R=Path.cwd();O=R/'build/reports/20261215';pat=re.compile(r'pc=(\w+) inst=(\w+) next=(\w+) rd=(\d+) val=(\w+) mem=(\S+) csr=(\S+) trap=(\S+)')
def regions(path):
 active=False;result=[];cur=None;cycle=0
 for l in path.open():
  if l.startswith('idle '):cycle+=int(l.split()[1]);continue
  m=pat.match(l)
  if not m:continue
  pc,inst,nxt=[int(m[i],16) for i in [1,2,3]];csr=m[7]
  if active:
   cur['instret']+=1
   if m[6]!='-':
    kind,addr,n,v=m[6].split(':');addr=int(addr,16)
    if 0x80000000<=addr<0x80400000:cur['loads' if kind=='r' else 'stores']+=1
   if inst&127 in [0x6f,0x67] or inst&127==0x63 and nxt!=pc+4:cur['redirects']+=1
  if csr.startswith('320:'):
   x=int(csr.split(':')[1],16)
   if x==0:
    active=True;cur=dict(start=cycle+1,loads=0,stores=0,instret=0,redirects=0)
   elif active and x&1:
    cur['end']=cycle+1;cur['cycles']=cur['end']-cur['start'];cur['Ndata']=cur['loads']+cur['stores'];result.append(cur);active=False
  cycle+=1
 return result
out={n:regions(O/(n+'.retire')) for n in ['t4-default-dhr','t5-q1-Forward','t5-q1-EarlyBranch']}
(O/'baseline-counts.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
d=out['t4-default-dhr'][0];assert d['instret']==243041 and d['redirects']==43509
q=out['t5-q1-Forward'][2];assert q['instret']==825502
