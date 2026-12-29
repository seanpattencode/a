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
 f=Path(tmp.name)/'back'
 f.unlink(missing_ok=True)
 copy(p,f)
 run(['age','-d','-i',key,'-o',bundle,f])
 run([*git,'bundle','verify',bundle],stdout=-3)
