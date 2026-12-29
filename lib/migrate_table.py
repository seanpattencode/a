from _migrate_rows import *
peer=sp.call(['git','--git-dir=local/notes.git','config','--get','notes.primary'],stdout=-3)==0
data,r,t=snapshot()
m=sys.argv[1];w=''
for k,s in zip('dpns','Docs Prompts Notes SSH'.split()):
 if peer and k!='n':continue
 x={} if peer else files(a,k);y=files(b,k);u=k.upper();v=u in m;q=k in m;z=y if v or q else x
 n=len(x.items()&y.items());e=len(y.keys()-x.keys())
 diff='Identical' if x==y else 'a-git only' if not y else f'{n}/{len(x)} match'+(f' · {e} local' if e else '')
 l,h,d=buttons(k,s,v,q,peer,n==len(x))
 w+=d
 if peer:diff='Cached'
 count='Ubuntu' if peer else f'{len(z.items()&data.items())} / {len(z)}'
 print(f'<tr><td>{s}<td>{l}<td>{count}<tr><td colspan=3>{diff}<aside>{h}</aside>',end='')
print('</table>'+w+(''if peer else stamp(r,t)))
