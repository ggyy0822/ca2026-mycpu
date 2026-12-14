# Run from the repository root; reads raw build artifacts, never edits notes.
import re,json,pathlib,collections,subprocess
R=pathlib.Path.cwd();O=R/'build/reports/20261215'
pat=re.compile(r'pc=(\w+) inst=(\w+) next=(\w+) rd=(\d+) val=(\w+)')
def scan(path, entries=None):
 regs=[0]*32;cycle=0;idx=0;divs=[];calls=[];active=[];idle=collections.Counter();marks=[]
 with path.open() as f:
  for l in f:
   if l.startswith('idle '):cycle+=int(l.split()[1]);idle[int(l.split()[1])]+=1;continue
   if l.startswith('mark '):marks.append(l.strip());continue
   m=pat.match(l)
   if not m:continue
   pc,inst,nxt,rd,val=(int(m[i],10 if i==4 else 16) for i in range(1,6))
   for c in active[:]:
    if pc==c['return_pc']:
     c['instructions']=idx-c['start_index'];c['end_cycle']=cycle;calls.append(c);active.remove(c)
   if entries and pc in entries:
    active.append(dict(name=entries[pc],a=regs[10],b=regs[11],pc=pc,return_pc=regs[1],start_index=idx,start_cycle=cycle))
   if inst&0x7f==0x33 and inst>>25==1 and (inst>>12)&7>=4:
    a=regs[(inst>>15)&31];b=regs[(inst>>20)&31];op=(inst>>12)&7
    special=b==0 or (op in (4,6) and a==0x80000000 and b==0xffffffff)
    divs.append(dict(cycle=cycle,pc=pc,inst=inst,op=op,a=a,b=b,result=val,special=special,rd=rd))
   if rd:regs[rd]=val
   cycle+=1;idx+=1
 return dict(cycles=cycle,records=idx,divisions=divs,calls=calls,idle=dict(idle),marks=marks)
q=scan(O/'t2-qr-34.retire');(O/'t2-qr-divisions.json').write_text(json.dumps(q,indent=2))
normal=[d for d in q['divisions'] if not d['special']];sel=normal[-2];(O/'t2-q3-selected.json').write_text(json.dumps(sel,indent=2))
def summary(name):
 s=(O/name).read_text();pairs=re.findall(r'^cycles=(\d+) instret=(\d+)$',s,re.M);return tuple(map(int,pairs[-1]))
c34,i34=summary('t2-qr-34.log');c66,i66=summary('t2-qr-66.log');nn=(c66-c34)//32;ns=c34-i34-34*nn
entries={int(a,16):n for a,n in re.findall(r'^([0-9a-f]+) <(__[a-z0-9_]*(?:div|mod)[a-z0-9_]*)>:',(O/'t2q2/sw/mycpu/rv32i/dhrystone.dis').read_text(),re.M)}
a=scan(O/'t2-dhr-rv32im.retire');b=scan(O/'t2-dhr-rv32i.retire',entries)
matches=[]
for d in a['divisions']:
 for c in b['calls']:
  if (c['a'],c['b'])==(d['a'],d['b']) and (('mod' in c['name']) == (d['op'] in (6,7))): matches.append(dict(hardware=d,software=c));break
res=dict(q1=dict(c34=c34,i34=i34,c66=c66,i66=i66,normal_from_counts=nn,special_from_counts=ns,normal_from_log=len(normal),special_from_log=len(q['divisions'])-len(normal),total=len(q['divisions']),idle=q['idle']),q3=sel,q2=dict(rv32im_summary=summary('t2-dhr-rv32im.log'),rv32i_summary=summary('t2-dhr-rv32i.log'),divisions=a['divisions'],libgcc_calls=b['calls'],matches=matches))
(O/'t2-analysis.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2)[:18000])
