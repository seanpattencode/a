import urllib.request as u,json,configparser,os;c=configparser.RawConfigParser();c.read(os.path.expanduser('~/.config/rclone/rclone.conf'))
h={'Authorization':'Bearer '+json.loads(c['a-gdrive2']['token'])['access_token'],'Content-Type':'text/plain'}
def api(p,b=None,m=None):
 try:return u.urlopen(u.Request('https://www.googleapis.com/'+p,b,h,method=m),timeout=12).read()
 except u.HTTPError as e:
  if b and e.code==401:raise SystemExit(2)
  print('Google',e.code);raise
b=os.urandom(16).hex().encode();p='drive/v3/files';f=p+'/'+json.loads(api('upload/'+p+'?uploadType=media',b))['id']
try:ok=api(f+'?alt=media')==b
finally:api(f,m='DELETE')
print('Drive matched. File deleted.' if ok else 'Readback differs.')
