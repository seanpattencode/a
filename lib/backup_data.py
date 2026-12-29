from migrate_snapshot import *
import re,time
targets='local','drive'
os.umask(0o077)
os.chdir(Path(os.getenv('A_SDIR',Path(__file__).parents[1]))/'adata')
dev=Path('local/.device').read_text().strip()
def folder(i):return Path('backup',dev,i)
def digest(d):
 from hashlib import sha256
 return sha256(d).hexdigest()
key=str(Path.home()/'.ssh/a-air2-1')
def age(d,decrypt=False):
 args=['-d','-i',key] if decrypt else ['-R',key+'.pub','-R','local/agitdrive/mac.pub']
 return run(['age',*args],input=d)
items='index prompts notes docs'.split()
def payload(item):
 index=run(['a','sync','--fetch'])
 if item=='index':return index
 k=item[0]
 m=read(Path(b,'.source'))
 root=b if k in ('dp' if m in ('TEST COPY ONLY','Local') else m.lower()) else a
 paths=[d for d in groups[k].split() if Path(root,d).is_dir()]
 if not files(root,k,False):raise ValueError('Empty')
 return run(['tar','czf','-','-C',root,*paths])
def read(f,v=''):return f.read_text().strip() if f.exists() else v
def drive(p):return f"a-gdrive2:adata/{p}"
def copies(p,t):
 try:
  v=(f.name for f in os.scandir(p) if f.is_file(follow_symlinks=False)) if t!='drive' else run(['rclone','lsf',drive(p),'--files-only'],text=True).splitlines()
 except CalledProcessError as e:
  if e.returncode!=3:raise
  return []
 return sorted(x for x in v if re.fullmatch(r'\d{8}-\d{6,12}-[a-f0-9]{64}\.age',x))
def get(p,t,f):
 d=age((p/f).read_bytes() if t!='drive' else run(['rclone','cat',drive(p/f)]),True)
 if digest(d)!=f[-68:-4]:raise ValueError('Bad copy')
 return d
