from backup_store import *
from datetime import datetime,timezone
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
 return str(len(v))+' verified '+time.strftime('%m/%d %H:%M')
