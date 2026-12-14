# Run from the repository root; recalculates the frozen prediction without editing it.
from pathlib import Path
import re,json
R=Path.cwd();O=R/'build/reports/20261215';lines=[l for l in (O/'t1-q1-divider21.retire').read_text().splitlines() if l.startswith('pc=')];template=[];skip=0;failed=0;chars=0
for i,l in enumerate(lines):
 if skip:skip-=1;continue
 if l.startswith('pc=8000133c ') and 'mem=r:10000008:4:00000000' in l:
  assert [int(x.split()[0][3:],16) for x in lines[i:i+7]]==list(range(0x8000133c,0x80001358,4))
  skip=6;failed+=1;continue
 template.append(l)
 if 'mem=w:10000000:4:' in l:chars+=1

def forecast(divider):
 cycle=0;count=0;next_tx=0;polls=0
 def tick(enqueue=False):
  nonlocal cycle,count,next_tx
  consume=count>0 and cycle>=next_tx
  if consume:next_tx=cycle+10*divider+1
  count+=int(enqueue)-int(consume);cycle+=1
 for l in template:
  if l.startswith('pc=8000133c '):
   while count==8:
    polls+=1
    for _ in range(7):tick()
  tick('mem=w:10000000:4:' in l)
 return dict(cycles=cycle,instret=cycle,failed_poll_iterations=polls)
a=forecast(21);b=forecast(42);assert a['cycles']==len(lines)==66214;assert a['failed_poll_iterations']==failed
res=dict(baseline21=a,prediction42=b,template_instructions=len(template),characters=chars,extra_nonpoll_instructions=len(template)-33624,failed_poll_instructions=failed*7)
(O/'uart42-forecast.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res,indent=2))
