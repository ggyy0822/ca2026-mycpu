# Run from the repository root; reads raw build artifacts, never edits notes.
from pathlib import Path
import sys,re,csv,json,collections
R=Path.cwd();O=R/'build/reports/20261215';D=R/'reports/evidence';sys.path.insert(0,str(R/'scripts'));sys.path.insert(0,str(O/'python-tools'));from obslib import Trace
import pywellen

def flatten(d,p=''):
 o={}
 for k,v in d.items():
  key=p+k
  if isinstance(v,dict):o.update(flatten(v,key+'.'))
  else:o[key]=v
 return o

def export(name,windows,extra=None):
 t=Trace(O/(name+'.obs'));f=pywellen.Waveform(str(O/(name+'.fst')));vs={v.full_name:v for v in f.all_vars()};clock=vs['TOP.clock'].signal;start=clock[0][0];first=t.header['first'];sig={k:vs[v].signal for k,v in (extra or {}).items() if v in vs};rows=[]
 for r in t.cycles():
  c=r['cycle']
  if not any(a<=c<b for a,b in windows):continue
  row=flatten(r);tm=start+2*(c-first)
  row['fst_time_ps']=tm
  for k,s in sig.items():row[k]=s.value_at(tm)
  rows.append(row)
 if not rows:raise RuntimeError(name)
 fields=list(dict.fromkeys(k for r in rows for k in r))
 path=D/(name+'-cycles.csv')
 with path.open('w') as w:
  a=csv.DictWriter(w,fieldnames=fields,lineterminator='\n');a.writeheader();a.writerows(rows)
 return rows
# T3 interrupted divisions: each request, trap, handler return and restarted request.
a=json.loads((O/'t3-irq-analysis.json').read_text());reqs=a['requests'];wins=[];selected=[]
for tr in a['traps'][:3]:
 req=tr['division'];restart=next(x for x in reqs if x['start']>tr['cycle'] and x['pc']==req['pc']);wins.append((req['start']-2,restart['end']+3));selected.append(dict(trap=tr,restart=restart))
ex={k:'TOP.SimTop.cpu.execute.divider.'+n for k,n in [('div.state','state'),('div.kill','io_kill'),('div.reqValid','io_req_valid'),('div.respValid','io_resp_valid'),('div.quotient','quotient'),('div.remainder','remainder')]};ex.update({'clint.mtime':'TOP.SimTop.clint.mtime','clint.mtimecmp':'TOP.SimTop.clint.mtimecmp'})
rows=export('t3-report-irq',wins,ex);(D/'t3-interrupt-restarts.json').write_text(json.dumps(selected,indent=2)+'\n')
# Locate two additional idle cycles at WFI entry, so whole-run accounting has no unexplained residual.
t=Trace(O/'t3-report-irq.obs');others=[];active=False
for r in t.cycles():
 ret=r.get('retire');d=next((x for x in reqs if x['start']<=r['cycle']<x['end']),None) if False else None
 if ret is None and not r['csr']['wfi'] and not any(x['start']<=r['cycle']<x['end'] for x in reqs):others.append(dict(cycle=r['cycle'],pc=r['core']['pc'],inst=r['core']['inst']))
(D/'t3-extra-idle.json').write_text(json.dumps(others,indent=2)+'\n')
# Pipeline timing around the fifth iteration, with the actual classifier and serialization flags.
b=json.loads((O/'timing-analysis.json').read_text())
pipeextra={f'hpm.event{i+1}':'TOP.SimTop.cpu.classifier.io_events_'+str(i) for i in range(8)};pipeextra.update({'serial_wait':'TOP.SimTop.cpu.serial_wait','behind_serial':'TOP.SimTop.cpu.behind_serial'})
for v in ['Stall','Forward','EarlyBranch']:
 for p in ['hazard','serial']:
  n=f't4-{v}-report-{p}';hits=b[n]['cycles'];export(n,[(hits[4]-6,hits[6]+5)],pipeextra)
export('t4-q1-wave',[(31388,31445)],pipeextra)
# NOP stream: dynamic retire intervals, independently from FST.
dis=(O/'sw/mycpu/rv32im_zicsr/report-fetch.dis').read_text();lo=int(re.search(r'^([0-9a-f]+) <report_fetch_begin>:',dis,re.M)[1],16);hi=int(re.search(r'^([0-9a-f]+) <report_fetch_end>:',dis,re.M)[1],16);c=0;hits=[]
for l in (O/'t4-fetch-diagnostic.retire').open():
 if l.startswith('idle '):c+=int(l.split()[1]);continue
 if not l.startswith('pc='):continue
 pc=int(l[3:11],16)
 if lo<=pc<hi:hits.append(dict(cycle=c,pc=pc))
 c+=1
intervals=collections.Counter(b['cycle']-a['cycle'] for a,b in zip(hits,hits[1:]));assert len(hits)==128 and set(intervals)<=set([1,2])
fetch=dict(first=hits[0],last=hits[-1],instructions=len(hits),intervals=dict(intervals));(D/'t4-fetch-diagnostic-summary.json').write_text(json.dumps(fetch,indent=2)+'\n');export('t4-fetch-diagnostic',[(hits[3]['cycle']-3,hits[21]['cycle']+4)],pipeextra)
# T5 selected late benchmark load and instruction fetch, with both AXI masters read channels.
extra={}
for m in ['i','d']:
 for k,n in [('ARVALID','ar_valid'),('ARREADY','ar_ready'),('ARADDR','ar_bits_addr'),('RVALID','r_valid')]:extra[m+'.'+k]='TOP.SimTop.'+m+'_master.io_axi_'+n
sel=json.loads((O/'t5-q2-wave-selection.json').read_text());rows=export('t5-q2-wave',[(sel['start'],sel['start']+100)],extra);bus=[]
for m in ['i','d']:
 pending=None
 for r in rows:
  if r.get(m+'.RVALID') and pending is not None:
   bus.append(dict(master=m,ar=pending['cycle'],r=r['cycle'],latency=r['cycle']-pending['cycle'],address=pending[m+'.ARADDR']));pending=None
  if r.get(m+'.ARVALID') and r.get(m+'.ARREADY'):pending=r
(D/'t5-wait3-transactions.json').write_text(json.dumps(bus,indent=2)+'\n')
# Device loop stores: first palette and RAM store with data7 after benchmark setup.
t=Trace(O/'t5-q3-device.obs');targets=[];pending=None;trans=[];retstores=collections.defaultdict(list)
cell=int(re.search(r'# ([0-9a-f]+) <cell>',(O/'sw/mycpu/rv32im_zicsr/report-device.dis').read_text())[1],16)
for r in t.cycles():
 c=r['cycle'];b=r['bus'];ret=r.get('retire');p=r['pipe']['memory']
 if b['aw']['valid'] and b['aw']['ready'] and b['w']['valid'] and b['w']['ready'] and b['w']['data']==7 and b['aw']['addr'] in [cell,0x20000040]:
  if not targets or b['aw']['addr']!=targets[-1]['addr']:
   targets.append(dict(cycle=c,addr=b['aw']['addr']));
  pending=dict(aw=c,w=c,addr=b['aw']['addr'])
 if b['b']['valid'] and b['b']['ready'] and pending:
  pending['b']=c;pending['latency']=c-pending['aw'];trans.append(pending);pending=None
 if ret and ret.get('mem',{}).get('write') and ret['mem']['data']==7:retstores[ret['mem']['addr']].append(c)
export('t5-q3-device',[(x['cycle']-2,x['cycle']+5) for x in targets[:2]])
store_summary=dict(first_transactions=[next(x for x in trans if x['addr']==t['addr']) for t in targets[:2]],retire_intervals={hex(k):dict(collections.Counter(b-a for a,b in zip(v,v[1:]))) for k,v in retstores.items()})
(D/'t5-device-transactions.json').write_text(json.dumps(store_summary,indent=2)+'\n')
print('NOP',fetch,'T5 wait3',bus,'stores',store_summary,'T3 idle extras',others)
