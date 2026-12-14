# Run from the repository root; reads raw build artifacts, never edits notes.
from pathlib import Path
import sys,json,re,collections,csv
R=Path.cwd();O=R/'build/reports/20261215';sys.path.insert(0,str(R/'scripts'));sys.path.insert(0,str(O/'python-tools'))
from obslib import Trace
import pywellen
# Event-by-event accounting from a completed, stamped observation trace.
t=Trace(O/'t3-report-irq.obs');f=pywellen.Waveform(str(O/'t3-report-irq.fst'));prefix='TOP.SimTop.cpu.execute.divider.';names=['TOP.clock','TOP.SimTop.clint.mtime','TOP.SimTop.clint.mtimecmp']+[prefix+x for x in ['io_req_valid','io_resp_valid','io_kill','state','io_req_bits_dividend','io_req_bits_divisor']];s={v.full_name:v.signal for v in f.all_vars() if v.full_name in names};zero=s['TOP.clock'][0][0];first=t.header['first']
counts=collections.Counter();requests=[];traps=[];cross=[];wfi=[];previous=False;active=None;sleepstart=None
for r in t.cycles():
 c=r['cycle'];csr=r['csr'];ret=r.get('retire');stamp=zero+2*(c-first);d={k:s[prefix+v].value_at(stamp) for k,v in [('reqValid','io_req_valid'),('respValid','io_resp_valid'),('kill','io_kill'),('state','state'),('dividend','io_req_bits_dividend'),('divisor','io_req_bits_divisor')]};d['reqReady']=d['state']==0 and not d['kill'];mtime=s[names[1]].value_at(stamp);cmp=s[names[2]].value_at(stamp);pending=mtime>=cmp
 if pending and not previous:cross.append(dict(cycle=c,mtime=mtime,mtimecmp=cmp,pc=r['core']['pc']))
 previous=pending
 if d['reqValid'] and d['reqReady']:
  assert active is None;active=dict(start=c,pc=r['core']['pc'],a=d['dividend'],b=d['divisor'])
 if csr['trap']:
  x=dict(cycle=c,cause=csr['cause'],pc=r['core']['pc'],crossing=cross[-1] if cross else None)
  if active:
   active.update(end=c,kind='interrupted',lost=c-active['start']);requests.append(active);x['division']=active;active=None
  traps.append(x)
 if d['respValid']:
  assert active is not None;active.update(end=c,kind='complete',lost=c-active['start']);requests.append(active);active=None
 retired=ret is not None and 'trap' not in ret
 if not retired:
  if csr['trap']:counts['trap']+=1
  elif active is not None:counts['divider']+=1
  elif csr['wfi']:counts['wfi']+=1
  else:counts['other']+=1
 if csr['wfi'] and not retired:
  if sleepstart is None:sleepstart=c
 elif sleepstart is not None:wfi.append([sleepstart,c,c-sleepstart]);sleepstart=None
end=t.trailer['end'];diff=end['cycles']-end['instret'];assert sum(counts.values())==diff,(counts,end)
res=dict(end=end,partition=dict(counts),traps=traps,requests=requests,crossings=cross,wfi_waits=wfi)
(O/'t3-irq-analysis.json').write_text(json.dumps(res,indent=2)+'\n')
print('IRQ',end,'partition',dict(counts),'interrupted',[x for x in requests if x['kind']=='interrupted'],'traps',traps[:3])
