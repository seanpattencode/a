import re,subprocess as p
def current():
 x=p.check_output(['a','sync','show']).decode()
 return x,next((l[6:] for l in x.splitlines() if l.startswith('notes=')),'')
def save(name,value,index=None):
 from websocket import create_connection
 w=create_connection('ws://127.0.0.1:1111/chain',timeout=10)
 w.recv();w.send('edit');x=w.recv()
 row=name+'='+value
 if index is None:
  if not x.startswith(':primary='):raise SystemExit('Cannot open chain')
  if row in x.splitlines():return
  if '\n'+name+'=' in x:raise SystemExit('Name in use')
 else:
  if x!=':'+index:raise SystemExit('Index changed')
  x=re.sub(r'(?m)^notes=.*\n?','',x)
 x+=('' if x.endswith('\n') else '\n')+row+'\n'
 w.send('save'+x)
 if w.recv()!='Saved':raise SystemExit('Not saved')
 w.send('edit')
 if w.recv()!=x:raise SystemExit('Check readback')
