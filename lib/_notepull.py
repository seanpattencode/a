from notechain import *
import sys
to=sys.argv[1]
if old==local and not to:print("Ubuntu");sys.exit()
from notepublish import *
def tip(ref='HEAD'):return read([*git,'rev-parse',ref])[:40].decode()
def head():return read('rclone cat --count=128'.split()+[dest],timeout=6 if to=='check' else 90).decode()
dest=old or local
rev=''
if dest!=local:
 path=head() if re.fullmatch(prefix+r'[a-f0-9]{24}\.head',dest) else dest
 if not re.fullmatch(prefix+r'[a-f0-9]{40}-[a-f0-9]{10}\.age',path):sys.exit('Bad master')
 rev=path[len(prefix):][:40]
 if to=='check':read(['rclone','lsjson','--stat',path],timeout=6)
 elif to=='local' or tip()!=rev:
  download(path)
  run([*git,'fetch','-q',bundle,'notes'])
  if tip('FETCH_HEAD')!=rev:sys.exit('Bad head')
  run([*git,'merge','--ff-only','-q','FETCH_HEAD'])
