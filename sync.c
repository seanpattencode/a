// reworked sync 12/24/26 to be implemented below. May need another rewrite in the future but this is aimed to get somehing workable sooner than never and its failures will probably inform a rewrite that cant be done today without more knowledge.
#include <dlfcn.h>
#ifdef __APPLE__
#include <sys/random.h>
#include <sys/event.h>
#endif
enum {Edit=2,Save,Pack,Fetch,Accept,Limit=8*B+40};
static int store_idx(const char*p,void*d,size_t n,int fresh){
  char t[]="chain/.saveXXXXXX";
  int f=fresh?open(p,O_CREAT|O_EXCL|O_WRONLY,0600):mkstemp(t);
  if(f<0)return 1;
  int bad=write(f,d,n)!=(ssize_t)n||fsync(f);
  if(!close(f)&&!bad&&(fresh||!rename(t,p)))return 0;
  unlink(fresh?p:t);return 1;}
static char role[36]="Primary: unassigned";
static int chain(int op,char**out){
  typedef unsigned char U;
  static U rev[16];static int editing;static char t[B];
  char*txt=op>=Edit?*out:0;
  static void*h;const char*s[]={"libsodium.so.26","libsodium.so.23","libsodium.so","/opt/homebrew/lib/libsodium.dylib","libsodium.dylib",0};
  for(int i=0;!h&&s[i];i++)h=dlopen(s[i],RTLD_NOW);
  if(!h){*out="Install libsodium\n";return 1;}
  *out="Cannot open chain\n";
  int(*init)(void)=(int(*)(void))dlsym(h,"sodium_init");
  typedef int Box(U*,const U*,unsigned long long,const U*,const U*);Box*box=(Box*)dlsym(h,op==1?"crypto_secretbox_easy":"crypto_secretbox_open_easy");
  if(!init||init()<0||!box||chdir(DDIR))return 1;
  char*p="chain/index.txt.enc",*k="chain.key";
  char self[B],*u=getenv("USER");
  if(!u)return 1;
  snprintf(self,B,"primary=%s@%.*s.local:%s/%s\n",u,(int)strcspn(DEV,"."),DEV,DDIR,p);
  U data[Limit],buf[Limit+17],*v=buf+16;
  if(op==1||op>=72){
    U*q=op==1?buf:(U*)txt;size_t z=(size_t)op;
    if(op==1){
      size_t n=(size_t)snprintf(t,B,"%sdummy=Hello 🌎\n",self);
      if(n>=B||getentropy(q,56)||box(q+56,(U*)t,n,q+32,q))return 1;
      z=n+72;
    }else if(z>Limit+32||box(NULL,q+56,z-56,q+32,q))return 1;
    if(mkdir("chain",0700)){if(errno==EEXIST)*out="Chain exists\n";return 1;}
    if(store_idx(k,q,32,1)){rmdir("chain");return 1;}
    if(store_idx(p,q+32,z-32,1)){unlink(k);rmdir("chain");return 1;}
    *out=op==1?t:"Joined";return 0;}
  int r=1,fd=-1,put=op==Accept;
  size_t n=0,l=0,z=put?fread(buf,1,sizeof buf,stdin):0;
  if(put||op==Save||op==Edit||(op==Pull&&fexists(p))){
    if((fd=open("chain",O_RDONLY|O_CLOEXEC))<0)return 1;
    if(flock(fd,LOCK_EX)){close(fd);return 1;}}
  U*key=(U*)readf(k,&l),*b=(U*)readf(p,&n);
  int ok=key&&l==32&&b&&n>=40&&n<=Limit&&!box(data,b+24,n-24,b,key)&&!memchr(data,0,n-40);
  char *line=(char*)data,*changed="Index changed. Reopen before saving.";
  data[ok?n-40:0]=0;
  size_t hdr=strcspn(line,"\n")+1;
  int home=!strncmp(line,self,strlen(self)),remote=!home&&!strncmp(line,"primary=",8);
  U*tag=b;
  if(!ok&&op>=0)goto done;
  if(op==Fetch){r=!home||fwrite(b,1,n,stdout)!=n;goto done;}
  if(put||(remote&&(op==Pull||op==Edit))){
    if(put){
      if(!home||z<56||z==sizeof buf||!feof(stdin))goto done;
      if(memcmp(buf,b+24,16)){r=2;goto done;}
      z-=16;
    }else{
      *out="Primary unavailable. Check SSH.";
      z=Limit+1;
      if(ssh_index(line,v,&z,0)||hdr>=B)goto done;
      memcpy(self,line,hdr);}
    if(z<40+hdr||z>Limit||box(data,v+24,z-24,v,key)||memcmp(data,self,hdr)||memchr(data,0,z-40))goto done;
    if((z!=n||memcmp(v,b,n))&&store_idx(p,v,z,0))goto done;
    n=z;tag=v;data[n-40]=0;r=0;}
  if(op<0){
    char*extra=readf("storage.txt",0);
    sscanf(line,"primary=%*[^@]@%25[a-zA-Z0-9_-]",role+9);
    snprintf(t,B,"%s · %zu bytes\n\nPrimary (authoritative)\n%.*s\n%s\n\nDocs · %s\n%s/adocs\nPrompts · %s\n%s/common/prompts\nNotes %s/notes\nSSH %s/ssh\nFolder backup · %s\n%s\nIndex\n%s/%s\n\nKey file\n%s/%s\n\nEncryption\nXSalsa20-Poly1305 · 256-bit · libsodium",ok?"Local chain verified":"Verification failed",n,(int)hdr-9,home||remote?line+8:"Unassigned",home?"Other devices sync here.":remote?"Local copy. Edits go to the primary.":"Local only.",label('D'),DOC,label('P'),PR,NT,SH,daily()?"daily 03:00":"off",extra?extra:"Backup · none recorded\n",DDIR,p,DDIR,k);free(extra);
    *out=key||fexists("chain")?t:"";r=!ok&&**out;}
  if(op==Pack){memcpy(txt,key,32);memcpy(txt+32,b,n);r=(int)n+32;}
  if(!op){*out="";r=fwrite(data,1,n-40,stdout)!=n-40;}
  if(op==Key||op==Edit){
    *out=txt;if(op==Edit){memcpy(rev,tag+24,16);editing=1;*txt++=':';}
    memcpy(txt,data,n-39);r=0;}
  if(op==Save){
    *out=changed;
    if(!editing||memcmp(rev,b+24,16))goto done;
    if((home||remote)&&strncmp(line,txt,hdr)){*out="Keep the primary line unchanged.";goto done;}
    Box*seal=(Box*)dlsym(h,"crypto_secretbox_easy");*out="Save failed";
    z=strlen(txt);
    if(z>Limit-40||!seal||getentropy(v,24)||seal(v+24,(U*)txt,z,v,key))goto done;
    z+=40;
    if(remote){
      memcpy(buf,rev,16);size_t len=z+16;
      int err=ssh_index(line,buf,&len,1);
      if(err){*out=err==2?changed:"Primary unavailable. Keep this draft.";goto done;}}
    if(!store_idx(p,v,z,0)){editing=0;*out="Saved";r=0;}}
done:
  if(fd>=0)close(fd);
  free(key);free(b);return r;}
static int cmd_sync(int c,char**v){
  char*a=c<3?"":v[2],*x=NULL;
  if(c==4&&!strcmp(a,"wait")){
    if(chdir(DDIR)||chdir("notes.git/refs"))return 1;
    alarm(300);
#ifdef __APPLE__
    int f=kqueue();struct kevent e;
    EV_SET(&e,open(".",0),EVFILT_VNODE,EV_ADD|EV_CLEAR,NOTE_WRITE,0,NULL);
    if(kevent(f,&e,1,NULL,0,NULL))return 1;
#elif defined(__linux__)
    int f=inotify_init();char b[B];
    if(inotify_add_watch(f,".",IN_MOVED_TO)<0)return 1;
#endif
    for(;;){
      x=readf("confirmed",0);
      if(x&&strncmp(x,v[3],strcspn(x,"\n"))){puts("changed");return 0;}
      free(x);
#ifdef __APPLE__
      if(kevent(f,NULL,0,&e,1,NULL)<1)return 1;
#elif defined(__linux__)
      if(read(f,b,B)<1)return 1;
#else
      return 1;
#endif
    }}
  if(c==3){
    if(!strcmp(a,"lock"))return flock(9,LOCK_EX);
    if(!strcmp(a,"--fetch")&&!isatty(1))return chain(Fetch,&x);
    if(!strcmp(a,"--accept")&&!isatty(0))return chain(Accept,&x);}
  int menu=!strcmp(a,"menu"),tty=isatty(0)&&isatty(1);
  int op=!*a?Pull:!strcmp(a,"create")?1:!strcmp(a,"show")?0:-1;
  if(c>3||(menu?!tty:*a&&op<0&&strcmp(a,"status"))){
    puts("a sync  Refresh from primary\n menu   Setup\n status Paths\n show   Local text\n create Make this primary");
    return strcmp(a,"-h")&&strcmp(a,"--help")&&strcmp(a,"help");}
  if(op==Pull&&nshare()&&system("a notesync"))return 1;
  int r=chain(op,&x);
  if(menu||(!*a&&!*x&&tty)){
    op=pick_primary(*x,role);
    if(op<Pull)return 0;
    if(op!=-1)r=chain(op,&x);}
  if(*x||op)puts(*x?x:"No local chain");
  if(!*a)puts("a sync menu for options");
  return r;}
