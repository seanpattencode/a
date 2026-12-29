from pathlib import Path
import sys,re,subprocess as p
from chainline import add
a,k,*opt=sys.argv[1:]
h=Path.home()
if opt not in ([],['--copy']) or not re.fullmatch(r'[\w.-]+',a) or not re.fullmatch(r'(id_|a-)[a-zA-Z0-9_-]{1,58}',k):sys.exit('Bad name or key')
f=Path(p.check_output(['a','ssh','--dir'],text=True).strip(),a+'.txt')
d=dict(l.split(': ',1) for l in f.read_text().splitlines() if ': 'in l)
u=d['Host'].lstrip('@')
if d['Name']!=a or d.get('Jump') or not re.fullmatch(r'(?!-)[\w.@-]{1,249}(:\d{1,5})?',u,re.A):sys.exit('Need direct host')
i=h/'.ssh'/k
t,b,*_=p.check_output(['ssh-keygen','-y','-P','','-f',i],text=True).split()
if t!='ssh-ed25519':sys.exit('Need Ed25519')
v='ssh.'+(h/'a/adata/local/.device').read_text().strip()+'.'+('COPY-' if opt else '')+a
add(v,u,b,k,i)
