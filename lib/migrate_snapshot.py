from pathlib import Path
import os,sys
from subprocess import check_output as run,CalledProcessError
groups=dict(d='adocs mem',p='common/prompts prompts',n='notes',s='ssh')
def files(root,k,load=True):
 out={}
 def walk(d):
  with os.scandir(d) as entries:
   for f in entries:
    if f.is_symlink():sys.exit('Linked file')
    if f.is_dir():walk(f)
    elif f.is_file():out[f.path[len(root)+1:]]=load and Path(f).read_bytes()
 for c in k.lower():
  for part in groups[c].split():
   top=Path(root,part)
   if top.resolve()!=top.absolute():sys.exit('Linked folder')
   if top.exists():walk(top)
 return out
a='git'
b='primary/git'
def snapshot():
 parts=tuple('git/'+s+'/' for g in groups.values() for s in g.split())
 for v in sorted(Path('local/agitdrive').glob('*.tar.verified'),reverse=True):
  t=v.with_suffix('');n=v.read_text().strip();m=v.stat().st_mtime
  if not t.exists() or m<t.stat().st_mtime or n!='a-gdrive2:a-git-backup/'+t.name+'.age':continue
  import tarfile
  with tarfile.open(t) as f:
   return {i.name[4:]:f.extractfile(i).read() for i in f if i.isfile() and i.name.startswith(parts)},stamp(n,m)
 return {},stamp('',0)
def stamp(n,t):
 from time import strftime,localtime
 from html import escape
 return ('Verified Drive backup · '+strftime('%b %d, %H:%M',localtime(t)) if t else 'No verified backup')+'<details open><summary>Drive path</summary>'+escape(n)+'</details>'
