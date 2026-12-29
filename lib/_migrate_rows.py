from migrate_snapshot import *
import subprocess as sp
def buttons(k,s,v,q,peer,same):
 u=k.upper();where=''
 label='Local test' if q else 'Local' if v else 'a-git'
 def btn(c,l):return f'<button onclick="mt(\'{c}\',\'{s}\')">{l}</button>'
 act='' if v and same else btn(u,'Keep local as master' if q else 'Copy to local')
 if v or q:act+=btn(k,'Use a-git')
 if k=='n' and v and Path('local/notes.git/config').exists():
  from notechain import old
  cloud=old.startswith('a-gdrive2:')
  label='Drive' if cloud else 'Ubuntu'
  act=btn('R','Sync notes')
  if not peer:act+=btn('L','Use Ubuntu') if cloud else btn('G','Use Drive')
  where='<details open><summary>Notes master</summary>'+escape(old)+'</details>'
 return label,act,where
