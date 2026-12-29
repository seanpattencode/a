from _notepull import *
if to=='check' and dest==local:
 if not old or not Path(old.split(':',1)[1]).samefile('.'):sys.exit('Wrong master')
 with tempfile.TemporaryFile(dir='.'):pass
if to=='local':dest=local
elif (to=='drive' or not to and rev) and tip()!=rev:
 if not dest.endswith('.head'):dest=prefix+os.urandom(12).hex()+'.head'
 path=publish()
 read(['rclone','rcat',dest],input=path.encode())
 if head()!=path:sys.exit('Drive head changed')
 rev=path[len(prefix):][:40]
if old!=dest:save(dest)
print('Ubuntu' if dest==local else 'Google Drive · '+rev[:10])
