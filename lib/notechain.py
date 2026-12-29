import re,subprocess
def location(text):
 return next((l[6:] for l in text.splitlines() if l.startswith('notes=')),'')
index=subprocess.check_output(['a','sync','show']).decode()
old=location(index)
local=index.splitlines()[0].split('=',1)[1].split('/local/chain/')[0]+'/primary/git/notes'
def save(path):
 from websocket import create_connection
 w=create_connection('ws://127.0.0.1:1111/chain',timeout=10)
 w.recv();w.send('edit')
 if w.recv()!=':'+index:raise SystemExit('Index changed')
 s=re.sub(r'(?m)^notes=.*\n?', '',index)
 w.send('save:'+s+('' if s.endswith('\n') else '\n')+'notes='+path+'\n')
 if w.recv()!='Saved':raise SystemExit('Not saved')
 w.send('edit')
 if location(w.recv())!=path:raise SystemExit('Check notes pointer')
