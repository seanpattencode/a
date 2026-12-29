import subprocess as p
from websocket import create_connection
def add(v,u,b,k,i):
 p.check_call('ssh -nF none -oBatchMode=yes -oIdentitiesOnly=yes -oIdentityAgent=none -oStrictHostKeyChecking=yes -oConnectTimeout=5 -i'.split()+[i,'ssh://'+u,'true'])
 row=f'{v}={u} ssh-ed25519 {b} {k.removeprefix("a-")}'
 w=create_connection('ws://127.0.0.1:1111/chain',timeout=10)
 w.recv();w.send('edit');x=w.recv()
 if not x.startswith(':primary='):raise SystemExit('Cannot open chain')
 if row not in x.splitlines():
  if '\n'+v+'=' in x:raise SystemExit('Name in use')
  w.send('save'+x+('\n'if x[-1]!='\n'else '')+row+'\n')
  if w.recv()!='Saved':raise SystemExit('Not saved')
  w.send('edit')
  if row not in w.recv().splitlines():raise SystemExit('Check readback')
 print('Verified',v)
