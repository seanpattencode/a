from backup_copy import *
from backup_timer import *
import fcntl
def target(p):return read(p/'target','local')
def backup(i,p):
 fcntl.flock(os.open(p,0),fcntl.LOCK_EX|fcntl.LOCK_NB)
 e=p/'error'
 e.write_text('Backup incomplete')
 d=payload(i);bad=[]
 for t in (['local','drive'] if target(p)=='both' else [target(p)]):
  try:(p/t).write_text(save(p,t,d))
  except (CalledProcessError,ValueError,OSError) as x:
   bad.append(t);print(x,file=sys.stderr)
 if bad:
  s='Failed: '+', '.join(bad)
  e.write_text(s);raise ValueError(s)
 e.unlink()
 return 'Verified'
def status(i):
 p=folder(i)
 return f"{target(p).upper()} · {interval(i)}\n"+''.join(t.title()+' '+read(p/t,'—')+'\n' for t in ('local','drive'))+read(p/'error')
