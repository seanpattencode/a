from backup_store import *
def locate(p,f):
 try:
  a,=json.loads(run(['rclone','backend','query','a-gdrive2:',f"name='{f}' and trashed=false"]))
  (p/'url').write_text('https://drive.google.com/drive/folders/'+a['parents'][0])
 except (ValueError,LookupError,CalledProcessError):pass
def save(p,t,data):
 v=copies(p,t)
 h=hashlib.sha256(data).hexdigest()
 if not v or h!=v[-1][-68:-4]:
  f=datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S%f-')+h+'.age'
  with tempfile.TemporaryDirectory() as tmp:
   a=Path(tmp,f);a.write_bytes(seal(data))
   run(['rclone','copyto','--immutable',a,path(p/f,t)])
  v.append(f)
 if get(p,t,v[-1])!=data:raise ValueError('Mismatch')
 if t=='drive' and not (p/'url').exists():locate(p,v[-1])
 return time.strftime(f'{len(v)} verified %m/%d %H:%M')
