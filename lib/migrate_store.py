from migrate_snapshot import *
import subprocess as sp
run=sp.check_output
k=sys.argv[1];x=files(a,k);y=files(b,k)
if not x or (x|y)!=(y|x) or k.islower() and x!=y:sys.exit(2)
if k.isupper():
 if k=='S':run(['a','backup','git/ssh','backup/ssh'])
 elif not x.items()<=snapshot()[0].items():
  run(['bash',sys.argv[2],'reuse'])
  if not x.items()<=snapshot()[0].items():sys.exit(3)
 for f in x.keys()-y.keys():
  p=Path(b,f);p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb') as w:w.write(x[f])
 def git(*cmd):return run(['git','--literal-pathspecs','-C',b,*cmd,'--',*x])
 git('add','-f')
 if git('diff','--cached','--name-only'):git('commit','-qm','Import from a-git')
y=files(b,k)
if x!=files(a,k) or not x.items()<=y.items() or k.islower() and x!=y:sys.exit(3)
print(len(x))
