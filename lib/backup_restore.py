from backup_store import *
import tarfile,io
def history(p,t,stamp=''):
 if t not in ('local','drive'):raise ValueError()
 v=copies(p,t)[::-1]
 if not stamp:return ' '.join(x[:-61] for x in v)
 f,=[x for x in v if x[:-61]==stamp]
 data=get(p,t,f)
 base=Path.home()/'Downloads';base.mkdir(exist_ok=True)
 out=Path(tempfile.mkdtemp(prefix=p.name+'-'+stamp+'-',dir=base))
 if p.name=='index':(out/'index.txt.enc').write_bytes(data)
 else:
  with tarfile.open(fileobj=io.BytesIO(data)) as tar:tar.extractall(out,filter='data')
 return 'Restored '+str(out)
