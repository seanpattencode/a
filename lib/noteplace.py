from chainline import *
index,old=current()
local=index.splitlines()[0].split('=',1)[1].split('/local/chain/')[0]+'/primary/git/notes'
import sys
to=sys.argv[1]
if old==local and not to:print("Ubuntu");sys.exit()
from notebundle import *
def head():return read('rclone cat --count=128'.split()+[dest],timeout=6 if to=='check' else 90).decode()
dest=old or local
rev=''
if dest!=local:
 path=head() if re.fullmatch(prefix+r'[a-f0-9]{24}\.head',dest) else dest
 if not re.fullmatch(prefix+r'[a-f0-9]{40}-[a-f0-9]{10}\.age',path):sys.exit('Bad master')
 rev=revision(path)
 if to=='check':read(['rclone','lsjson','--stat',path],timeout=6)
 elif to=='local' or tip()!=rev:pull(path,rev)
if to=='check' and dest==local:
 if not old or not Path(old.split(':',1)[1]).samefile('.'):sys.exit('Wrong master')
 with tempfile.TemporaryFile(dir='.'):pass
if to=='local':dest=local
elif (to=='drive' or not to and rev) and tip()!=rev:
 if not dest.endswith('.head'):dest=prefix+os.urandom(12).hex()+'.head'
 path=publish()
 read(['rclone','rcat',dest],input=path.encode())
 if head()!=path:sys.exit('Drive head changed')
 rev=revision(path)
if old!=dest:save('notes',dest,index)
print('Ubuntu' if dest==local else 'Google Drive · '+rev[:10])
