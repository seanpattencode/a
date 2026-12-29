from backup_run import *
from backup_restore import history
def act(i,k,*a):
 if i not in items:raise ValueError()
 p=folder(i);p.mkdir(parents=True,exist_ok=True)
 if k=='now':return backup(i,p)
 if k=='copies':return history(p,*a)
 if k in ('off','hourly','daily'):timer(i,k)
 elif k in ('both','drive','local'):(p/'target').write_text(k)
 else:raise ValueError()
 return status(i)
a=sys.argv[2:]
if a==["menu"]:
 from backup_menu import menu
 menu(status,act)
if a[:1]==["web"]:
 try:s=act(*a[1:]) if a[1:] else ""
 except Exception:s="Failed"
 print(s,*map(status,items),sep="\t");sys.exit()
if a and a!=['status']:print(act(*a))
else:
 for i in items:print(i.title(),status(i),sep='\n')
