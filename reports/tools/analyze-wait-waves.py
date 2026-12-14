# Run from the repository root; reads raw build artifacts, never edits notes.
from pathlib import Path
import sys,json,re,collections,bisect,csv
R=Path.cwd();O=R/'build/reports/20261215';sys.path.insert(0,str(O/'python-tools'));sys.path.insert(0,str(R/'scripts'));import pywellen
from obslib import Trace
# Find the exact counted region and the preceding control-flow instruction of each I-wait burst.
cycle=0;redirects=[];beg=end=None;records=[]
for l in (O/'t4-q1-wave.retire').open():
 if l.startswith('idle '):cycle+=int(l.split()[1]);continue
 if not l.startswith('pc='):continue
 pc=int(l[3:11],16);inst=int(l[17:25],16);nxt=int(re.search(r'next=(\w+)',l)[1],16)
 if 'csr=320:00000000' in l:beg=cycle+1
 elif beg is not None and 'csr=320:000007fd' in l and end is None:end=cycle+1
 if inst&127 in (0x6f,0x67) or inst&127==0x63 and nxt!=pc+4:redirects.append(dict(cycle=cycle,pc=pc,inst=inst))
 records.append((cycle,pc,inst));cycle+=1
f=pywellen.Waveform(str(O/'t4-q1-wave.fst'));wanted=['TOP.clock','TOP.SimTop.cpu.classifier.io_events_5'];sig={v.full_name:v.signal for v in f.all_vars() if v.full_name in wanted};tr=Trace(O/'t4-q1-wave.obs');first=tr.header['first'];t0=sig['TOP.clock'][0][0];evt=sig[wanted[1]]
bursts=[];active=None
for c in range(beg,end):
 on=evt.value_at(t0+2*(c-first))
 if on and active is None:active=c
 if not on and active is not None:bursts.append(dict(start=active,end=c,length=c-active));active=None
if active is not None:bursts.append(dict(start=active,end=end,length=end-active))
cs=[x['cycle'] for x in redirects]
for x in bursts:
 i=bisect.bisect_right(cs,x['start'])-1;x['redirect']=redirects[i] if i>=0 else None
bylen=collections.Counter(x['length'] for x in bursts);byextra=collections.Counter(f"{x['redirect']['pc']:08x}" for x in bursts if x['length']!=3 and x['redirect'])
res=dict(start=beg,end=end,cycles=end-beg,burst_lengths=dict(bylen),total_event6=sum(x['length'] for x in bursts),non3_redirect_pcs=dict(byextra),bursts=bursts)
(O/'t4-iwait-bursts.json').write_text(json.dumps(res,indent=2)+'\n');print('T4',beg,end,dict(bylen),'non3',dict(byextra))
# Find a long sequence of consecutive retire cycles to check depth4 is enough in straight-line code.
run=[];best=[]
for x in records:
 if run and x[0]!=run[-1][0]+1:run=[]
 run.append(x)
 if len(run)>len(best):best=run[:]
res['longest_consecutive_retire']=dict(start=best[0][0],count=len(best),pcs=[f'{x[1]:08x}' for x in best]);print('consecutive retire',res['longest_consecutive_retire'])
(O/'t4-iwait-summary.json').write_text(json.dumps({k:v for k,v in res.items() if k!='bursts'},indent=2)+'\n')
