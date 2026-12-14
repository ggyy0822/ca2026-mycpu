# Run from the repository root; reads raw build artifacts, never edits notes.
from pathlib import Path
import re,json,collections,csv
R=Path.cwd();O=R/'build/reports/20261215';pat=re.compile(r'pc=(\w+) inst=(\w+) next=(\w+) rd=(\d+) val=(\w+) mem=(\S+) csr=(\S+) trap=(\S+)')
def scan(name):
 cycle=0;idle=0;records=[];totals=collections.Counter();reg=[0]*32;markers=[]
 for l in (O/(name+'.retire')).open():
  if l.startswith('idle '):n=int(l.split()[1]);cycle+=n;idle+=n;continue
  m=pat.match(l)
  if not m:continue
  pc,inst,nxt=[int(m[i],16) for i in [1,2,3]];rd=int(m[4]);val=int(m[5],16)
  d=dict(cycle=cycle,pc=pc,inst=inst,next=nxt,rd=rd,val=val,mem=m[6],csr=m[7],trap=m[8],idle=idle)
  if inst&127==51 and inst>>25==1 and (inst>>12)&7>=4:d['kind']='division'
  elif inst==0x10500073:d['kind']='wfi'
  elif m[8]!='-':d['kind']='trap'
  else:d['kind']='other'
  totals[d['kind']]+=idle
  if d['kind']=='trap':totals['trap_cycles']+=1
  if m[6].startswith(('r:0200bff','w:0200400')):markers.append(d)
  if inst&127==0x23:
   imm=((inst>>25)<<5)|((inst>>7)&31);imm=imm-4096 if imm&2048 else imm;d['effective_address']=(reg[(inst>>15)&31]+imm)&0xffffffff
  records.append(d)
  if rd:reg[rd]=val
  cycle+=1;idle=0
 return dict(records=records,idle_totals=dict(totals),timer_accesses=markers)
summary={}
for n in ['t3-irqtrap','t3-tick52-irqtrap']:
 a=scan(n);summary[n]={k:v for k,v in a.items() if k!='records'}
 summary[n]['wfi']=[d for d in a['records'] if d['kind']=='wfi'];summary[n]['traps']=[d for d in a['records'] if d['kind']=='trap']
for v in ['Stall','Forward','EarlyBranch']:
 for prog in ['hazard','serial']:
  n=f't4-{v}-report-{prog}';a=scan(n);dis=(O/f'sw/mycpu/rv32im_zicsr/report-{prog}.dis').read_text();pc=int(re.search(r'^([0-9a-f]+) <report_loop>:',dis,re.M)[1],16)
  hits=[d['cycle'] for d in a['records'] if d['pc']==pc];deltas=[b-a for a,b in zip(hits,hits[1:])]
  summary[n]=dict(loop_pc=pc,cycles=hits,iteration_deltas=dict(collections.Counter(deltas)),steady_cycles=deltas[5])
for n in ['t1-q3-loops400','t1-q3-loops1100']:
 a=scan(n);summary[n]=[d for d in a['records'] if d['mem'].startswith(('r:10001008','r:10001010'))]
a=scan('t1-q2-small-ram');summary['t1-q2-halt']=a['records'][-1]
(O/'timing-analysis.json').write_text(json.dumps(summary,indent=2)+'\n')
for n,d in summary.items():print(n,({k:v for k,v in d.items() if k in ['idle_totals','wfi','iteration_deltas','steady_cycles']} if isinstance(d,dict) else d))
