from backup_run import *
def act(i,k,*a):
 if i not in items:raise ValueError()
 p=folder(i);p.mkdir(parents=True,exist_ok=True)
 if k=='now':return backup(i,p)
 if k=='copies':return history(p,*a)
 if k in ('off','hourly','daily'):timer(i,k)
 elif k=='both' or k in targets:(p/'target').write_text(k)
 else:raise ValueError()
 return status(i)
a=sys.argv[2:]
if a==["menu"]:
 from time import perf_counter as now
 def pick(v,t):
  for n,s in enumerate(v,1):print(n,s)
  a=input('%.4fms · Enter exits › '%((now()-t)*1000))
  if a.isdigit() and 0<int(a)<=len(v):return v[int(a)-1]
  sys.exit()
 t=now()
 i=pick([k+'\n'+status(k,0) for k in items],t).split()[0]
 print(i,status(i))
 while 1:
  t=now()
  k=pick('Local|Drive|Both|Off|Hourly|Daily|Back up now|Local copies|Drive copies'.split('|'),t).lower()
  t=now()
  try:
   a=k.split()[::-1]
   if a[0]=='copies':
    v=act(i,*a).split()
    if not v:print('No copies');continue
    a.append(pick(v,t))
    t=now()
   else:a=a[:1]
   print(i,act(i,*a))
  except Exception:print(i,'failed')
  print('%.4f ms'%((now()-t)*1000))
if a[:1]==["web"]:
 try:s=act(*a[1:]) if a[1:] else ""
 except Exception:s="Failed"
 print(s,*map(status,items),sep="\t");sys.exit()
if a and a!=['status']:print(act(*a))
else:
 for i in items:print(i.title(),status(i),sep='\n')
