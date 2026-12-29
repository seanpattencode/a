from notebundle import *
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
