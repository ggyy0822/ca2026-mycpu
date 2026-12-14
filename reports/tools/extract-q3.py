import pathlib,sys,csv,json
R=pathlib.Path(__file__).resolve().parents[2];O=R/'build/reports/20261215'
sys.path.insert(0,str(O/'python-tools'));sys.path.insert(0,str(R/'scripts'))
import pywellen
from obslib import Trace
f=pywellen.Waveform(str(O/'t2-q3.fst'));v={v.full_name:v.signal for v in f.all_vars()};rows=list(Trace(O/'t2-q3.obs').cycles());first=rows[0]['cycle'];time0=v['TOP.clock'][0][0]
q=json.loads((O/'t2-q3-selected.json').read_text());start=q['cycle']-34
out=[]
for r in rows:
 c=r['cycle'];t=time0+2*(c-first)
 if not start-2<=c<=q['cycle']+2:continue
 d={'cycle':c,'fst_time_ps':t,'pc':f"{r['core']['pc']:08x}",'wbEnable':r['core']['wbEnable'],'reqValid':r['div']['reqValid'],'reqReady':r['div']['reqReady'],'respValid':r['div']['respValid']}
 for n in ['quotient','remainder','state','count']:
  d[n]=v['TOP.SimTop.cpu.execute.divider.'+n].value_at(t)
 for name in ['core_pc','core_wbEnable','div_reqValid','div_respValid']:
  a,b=name.split('_',1);assert v['TOP.io_obs_'+name].value_at(t)==r[a][b]
 out.append(d)
with (O/'t2-q3-cycles.csv').open('w') as w:
 cw=csv.DictWriter(w,fieldnames=out[0],lineterminator='\n');cw.writeheader();cw.writerows(out)
print('request',start,'response',q['cycle']);print(out[:7]);print('last',out[-3:]);print('FST/obs alignment verified')
