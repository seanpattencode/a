from pathlib import Path
from subprocess import check_call as run, check_output as read
import os,tempfile
root=Path.cwd().parents[2]/'local'
key=Path.home()/'.ssh/a-air2-1'
tmp=tempfile.TemporaryDirectory()
bundle=Path(tmp.name)/'notes'
prefix='a-gdrive2:a-notes/'
git=['git','--git-dir='+str(root/'notes.git')]
def copy(a,b):
 run(['rclone','copyto','--immutable','--contimeout=6s','--timeout=30s','--retries=2','--low-level-retries=9',a,b])
def download(p):
 f=bundle.with_name('back')
 f.unlink(missing_ok=True)
 copy(p,f)
 run(['age','-d','-i',key,'-o',bundle,f])
 run([*git,'bundle','verify',bundle],stdout=-3)
def publish():
 run([*git,'bundle','create',bundle,'notes'])
 rev=read([*git,'bundle','list-heads',bundle]).decode().split()[0]
 path=prefix+rev+'-'+os.urandom(5).hex()+'.age'
 enc=bundle.with_suffix('.age')
 run(['age','-R',str(key)+'.pub','-R',root/'agitdrive/mac.pub','-o',enc,bundle])
 copy(enc,path)
 saved=bundle.read_bytes()
 bundle.unlink()
 download(path)
 if saved!=bundle.read_bytes():raise SystemExit('Drive verification failed')
 return path
def tip(ref='HEAD'):return read([*git,'rev-parse',ref])[:40].decode()
def revision(path):return path[len(prefix):][:40]
def pull(path,rev):
 download(path)
 run([*git,'fetch','-q',bundle,'notes'])
 if tip('FETCH_HEAD')!=rev:raise SystemExit('Bad head')
 run([*git,'merge','--ff-only','-q','FETCH_HEAD'])
