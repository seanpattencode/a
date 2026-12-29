from backup_store import *
import fcntl
def target(p):return read(p/'target','local')
def job(i):return f'backup-{dev}-{i}'
def rule(i):return Path('git/hub',job(i)+'.txt')
def timer(i,k):
 if k=='off':
  if rule(i).exists():run(['a','cron','rm',job(i)])
 else:run(['a','cron','add',job(i),'hourly' if k=='hourly' else '03:00','a','backups',i,'now'])
def interval(i):
 r=read(rule(i))
 if 'Enabled: true' not in r:return 'Off'
 s='Hourly' if 'hourly' in r else 'Daily 03:00'
 if Path('/run/systemd/system').exists():
  try:n=run(['systemctl','--user','show','a-'+job(i)+'.timer','-p','NextElapseUSecRealtime','--value']).split()
  except CalledProcessError:n=[]
  s+=' · '+('Next '+n[2][:5].decode() if len(n)>2 else 'Inactive')
 return s
def backup(i,p):
 fcntl.flock(os.open(p,0),fcntl.LOCK_EX|fcntl.LOCK_NB)
 e=p/'error'
 e.write_text('Backup incomplete')
 d=payload(i);bad=[];k=target(p)
 for t in targets if k=='both' else [k]:
  try:(p/t).write_text(save(p,t,d))
  except (CalledProcessError,ValueError,OSError) as x:
   bad.append(t);print(x,file=sys.stderr)
 if bad:
  s='Failed: '+', '.join(bad)
  e.write_text(s);raise ValueError(s)
 e.unlink()
 return 'Verified'
def status(i,links=1):
 p=folder(i)
 s=f"{target(p).upper()} · {interval(i)}\n"+''.join(t.title()+' '+read(p/t,'—')+'\n' for t in targets)+read(p/'error')
 return s.rstrip()+(f"\n{p.resolve()}\n"+read(p/'url',drive(p)) if links else '')
