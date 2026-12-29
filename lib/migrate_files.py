from pathlib import Path
import os,sys
groups=dict(d='adocs mem',p='common/prompts prompts',n='notes',s='ssh')
def files(root,k):
 out={}
 def walk(d):
  with os.scandir(d) as entries:
   for f in entries:
    if f.is_symlink():sys.exit('Linked file')
    if f.is_dir():walk(f)
    elif f.is_file():out[f.path[len(root)+1:]]=Path(f).read_bytes()
 for c in k.lower():
  for part in groups[c].split():
   top=Path(root,part)
   if top.resolve()!=top.absolute():sys.exit('Linked folder')
   if top.exists():walk(top)
 return out
a='git'
b='primary/git'
