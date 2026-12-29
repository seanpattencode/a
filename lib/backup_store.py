from backup_data import *
from subprocess import CalledProcessError
import re,tempfile,hashlib,time
dev=Path('local/.device').read_text().strip()
def folder(i):return Path('backup',dev,i)
def path(p,t):
 return ('a-gdrive2:adata/' if t=='drive' else '')+str(p)
def copies(p,t):
 try:v=run(['rclone','lsf',path(p,t),'--files-only','--max-depth','1']).decode().splitlines()
 except CalledProcessError as e:
  if e.returncode!=3:raise
  v=[]
 return sorted(x for x in v if re.fullmatch(r'\d{8}-\d{6,12}-[a-f0-9]{64}\.age',x))
def get(p,t,f):
 d=unseal(run(['rclone','cat',path(p/f,t)]))
 if hashlib.sha256(d).hexdigest()!=f[-68:-4]:raise ValueError('Bad copy')
 return d
