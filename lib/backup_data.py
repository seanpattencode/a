from migrate_files import *
from subprocess import check_output as run
os.umask(0o077)
os.chdir(Path(os.getenv('A_SDIR',Path(__file__).parents[1]))/'adata')
key=Path.home()/'.ssh/a-air2-1'
def seal(data):
 return run(['age','-R',str(key)+'.pub','-R','local/agitdrive/mac.pub'],input=data)
def unseal(blob):
 return run(['age','-d','-i',key],input=blob)
items='index prompts notes docs'.split()
def payload(item):
 index=run(['a','sync','--fetch'])
 if item=='index':return index
 k=item[0]
 m=Path(b,'.source');m=m.read_text().strip() if m.exists() else ''
 root=b if k in ('dp' if m in ('TEST COPY ONLY','Local') else m.lower()) else a
 paths=[d for d in groups[k].split() if Path(root,d).is_dir()]
 if not files(root,k):raise ValueError('Empty')
 return run(['tar','czf','-','-C',root,*paths])
