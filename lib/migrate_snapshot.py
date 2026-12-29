import tarfile
from html import escape
from migrate_files import *
def snapshot():
 parts=tuple('git/'+s+'/' for g in groups.values() for s in g.split())
 for v in sorted(Path('local/agitdrive').glob('*.tar.verified'),reverse=True):
  t=v.with_suffix('');n=v.read_text().strip()
  if not t.exists() or v.stat().st_mtime<t.stat().st_mtime or n!='a-gdrive2:a-git-backup/'+t.name+'.age':continue
  with tarfile.open(t) as f:
   return {i.name[4:]:f.extractfile(i).read() for i in f if i.isfile() and i.name.startswith(parts)},escape(n),v.stat().st_mtime
 return {},'',0
from time import strftime,localtime
def stamp(n,t):
 return ('Verified Drive backup · '+strftime('%b %d, %H:%M',localtime(t)) if t else 'No verified backup')+'<details open><summary>Drive path</summary>'+n+'</details>'
