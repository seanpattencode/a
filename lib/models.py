"""a models: {agent:[[ids],[efforts]]} mined from the CLIs' own binaries/caches -> stdout + adata/local/models.json"""
import os,re,json,mmap,shutil
B=shutil.which('claude');b=B and mmap.mmap(os.open(B,0),0,access=mmap.ACCESS_READ)or b''
R=sorted(sorted(set(re.findall(rb'claude-[fosh][a-z]+-[5-9](?:-\d)?(?!\d)',b)))[::-1],key=lambda x:b'fosh'.find(x[7:8])) # ids anywhere in the binary, 5 and up, fable first
O={'claude':[[x.decode()for x in R]or['claude-fable-5'],'max xhigh high medium low'.split()],'agy':[re.findall(r'^(gemini-\d\S+)\t',os.popen('timeout 9 agy models 2>/dev/null').read(),re.M),['low','medium','high']]}
C=os.getenv('HOME')+'/.codex/models_cache.json'
M=os.path.isfile(C)and[x for x in json.load(open(C))['models']if x['visibility']=='list']
if M:O['codex']=[[x['slug']for x in M],[e['effort']for e in M[0]['supported_reasoning_levels'][::-1]]]
j=json.dumps(O);print(os.sys.argv[1:]and'\n'.join(sum((v[0]for v in O.values()),[]))or j)
try:p=os.path.abspath(__file__)[:-13]+'adata/local/models.json';t=f'{p}.{os.getpid()}';open(t,'w').write(j);os.replace(t,p)
except OSError:pass
