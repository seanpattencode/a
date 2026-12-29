from backup_store import *
def target(p):return read(p/'target','local')
def job(i):return f'backup-{dev}-{i}'
def read(f,v=''):return f.read_text().strip() if f.exists() else v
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
