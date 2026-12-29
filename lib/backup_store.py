from backup_data import *
def locate(p,f):
 try:
  import json
  a,=json.loads(run(['rclone','backend','query','a-gdrive2:',f"name='{f}' and trashed=false"]))
  (p/'url').write_text('https://drive.google.com/drive/folders/'+a['parents'][0])
 except (ValueError,LookupError,CalledProcessError):pass
def save(p,t,data):
 v=copies(p,t)
 h=digest(data)
 if not v or h!=v[-1][-68:-4]:
  import tempfile
  from datetime import datetime,timezone
  f=datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S%f-')+h+'.age'
  with tempfile.NamedTemporaryFile(dir=p) as a:
   a.write(age(data));a.flush()
   if t!='drive':os.link(a.name,p/f)
   else:run(['rclone','copyto','--immutable',a.name,drive(p/f)])
  v.append(f)
 if get(p,t,v[-1])!=data:raise ValueError('Mismatch')
 if t=='drive' and not (p/'url').exists():locate(p,v[-1])
 return time.strftime(f'{len(v)} verified %m/%d %H:%M')
def history(p,t,stamp=''):
 if t not in targets:raise ValueError()
 v=copies(p,t)[::-1]
 if not stamp:return ' '.join(x[:-61] for x in v)
 f,=[x for x in v if x[:-61]==stamp]
 data=get(p,t,f)
 import tempfile
 base=Path.home()/'Downloads';base.mkdir(exist_ok=True)
 out=Path(tempfile.mkdtemp(prefix=p.name+'-'+stamp+'-',dir=base))
 if p.name=='index':(out/'index.txt.enc').write_bytes(data)
 else:
  import tarfile,io
  with tarfile.open(fileobj=io.BytesIO(data)) as tar:tar.extractall(out,filter='data')
 return 'Restored '+str(out)
