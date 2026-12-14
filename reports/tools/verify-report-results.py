# Run from the repository root; reads raw build artifacts, never edits notes.
from pathlib import Path
import json,re,csv,hashlib,subprocess
R=Path.cwd();O=R/'build/reports/20261215';checks=[]
def check(name,ok,detail=''):
 checks.append(dict(name=name,pass_=bool(ok),detail=detail))
 if not ok:raise AssertionError((name,detail))
for p in ['remaining-results.json','phase2-results.json','wave-results.json','fetch-diagnostic-results.json']:
 for x in json.loads((O/p).read_text()):
  if x['name']=='t1-q2-small-ram':check(x['name'],x['exit_code']==2 and x['verdict']=='EXPECTED_HALT_CONFIRMED')
  else:check(x['name'],x['exit_code']==0)
for file in ['t4-q1.csv','t5-q2.csv']:
 rows=list(csv.DictReader((O/file).open()));check(file+' 10 rows',len(rows)==10)
 for r in rows:
  part=sum(int(r['hpm'+str(i)]) for i in [1,4,5,6,7,8]);check(file+' '+r['benchmark'],r['exit']=='0' and int(r['hpm_cycles'])-int(r['hpm_instret'])==part)
# Compare the stable outputs of each new experiment and the repaired small-RAM program.
cases=[('t3-report-irq','report-irq'),('t3-report-count','report-count'),('t3-report-count-late','report-count-late'),('t3-irqtrap','irqtrap'),('t3-tick52-irqtrap','irqtrap'),('t1-q2-fixed','quicksort'),('t1-q1-divider21','strings'),('t1-q1-divider42','strings'),('t4-fetch-diagnostic','report-fetch'),('t5-q3-device','report-device')]
for v in ['Stall','Forward','EarlyBranch']:
 for prog in ['hazard','serial']:cases.append((f't4-{v}-report-{prog}',f'report-{prog}'))
for n,prog in cases:
 s=(O/(n+'.log')).read_text();body=s.rsplit('/Vsim +elf=',1)[1].split('\n',1)[1];out='\n'.join(x for x in body.splitlines() if not x.startswith(('perf:','cycles=')))
 expected='\n'.join(x for x in (R/f'software/programs/{prog}/expected.txt').read_text().splitlines() if not x.startswith('perf:'));check(n+' expected output',out==expected,repr(out) if out!=expected else '')
m=json.loads((R/'reports/evidence/prediction-sha256.json').read_text());check('15 original predictions unchanged',all(hashlib.sha256((R/p).read_bytes()).hexdigest()==h for p,h in m['files'].items()))
for commit in ['ece3241','618ee3d','d7be1d8','c401c3a']:check(commit+' present on origin/main','origin/main' in subprocess.check_output(['git','branch','-r','--contains',commit],text=True))
check('UART42 exact prediction',(O/'t1-q1-divider42.log').read_text().endswith('cycles=108648 instret=108648\n'))
q=json.loads((O/'t3-irq-analysis.json').read_text());check('T3 whole-run cycle partition',sum(q['partition'].values())==q['end']['cycles']-q['end']['instret'])
fetch=json.loads((R/'reports/evidence/t4-fetch-diagnostic-summary.json').read_text());check('fetch gaps match prospective diagnosis',fetch['intervals']=={'1':96,'2':31})
check('T5 I/D AR to R exactly 4',all(x['latency']==4 for x in json.loads((R/'reports/evidence/t5-wait3-transactions.json').read_text())))
check('T5 RAM/device B latencies',[x['latency'] for x in json.loads((R/'reports/evidence/t5-device-transactions.json').read_text())['first_transactions']]==[1,2])
(O/'report-verification.json').write_text(json.dumps(checks,indent=2)+'\n');print(len(checks),'checks passed')
