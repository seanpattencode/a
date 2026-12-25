// reworked sync 12/24/26 to be implemented below. May need another rewrite in the future but this is aimed to get somehing workable sooner than never and its failures will probably inform a rewrite that cant be done today without more knowledge.
#include <dlfcn.h>
static int fresh(const char*p,void*d,size_t n){
    int f=open(p,O_CREAT|O_EXCL|O_WRONLY,0600);
    if(f<0)return 1;ssize_t r=write(f,d,n);return close(f)||r!=(ssize_t)n;}
enum {ChainEdit=2,ChainSave,ChainLimit=32768};
static int chain(int mode,char**out){
    static unsigned char rev[16];static int editing; /* One process per socket. */
    char*txt=mode>=ChainEdit?*out:NULL;
    static void*h;const char*s[]={"libsodium.so.26","libsodium.so.23","libsodium.so","libsodium.dylib",0};
    for(int i=0;!h&&s[i];i++)h=dlopen(s[i],RTLD_NOW);
    if(!h){*out="Install libsodium\n";return 1;}
    *out="Cannot open chain\n";
    int(*init)(void)=(int(*)(void))dlsym(h,"sodium_init");
    typedef unsigned char U;
    typedef int Box(U*,const U*,unsigned long long,const U*,const U*);Box*box=(Box*)dlsym(h,mode==1?"crypto_secretbox_easy":"crypto_secretbox_open_easy");
    if(!init||init()<0||!box||chdir(DDIR))return 1;
    char*p="chain/index.txt.enc",*k="chain.key";
    if(mode==1){
        static char t[B]="Created\n";char host[256],*u=getenv("USER");U b[B+40],key[32];
        if(!u||gethostname(host,256)||getentropy(key,32)||getentropy(b,24))return 1;
        host[strcspn(host,".")]=0;
        size_t n=(size_t)snprintf(t+8,B-8,"ssh=%s@%s.local:%s/%s\ndummy=Hello 🌎\n",u,host,DDIR,p);
        if(n>=B-8||box(b+24,(U*)t+8,n,b,key))return 1;
        if(mkdir("chain",0700)){if(errno==EEXIST)*out="Chain exists. Run a sync show\n";return 1;}
        if(fresh(k,key,32)||fresh(p,b,n+40))return 1;*out=t;return 0;}
    int r=1,lock=mode==ChainSave?open("chain",O_RDONLY):-1;
    if(mode==ChainSave&&(lock<0||flock(lock,LOCK_EX))){if(lock>=0)close(lock);return 1;}
    size_t l,n=0;U*key=(U*)readf(k,&l),*b=(U*)readf(p,&n);
    int ok=key&&l==32&&b&&n>=40&&!box(!mode||mode==ChainEdit?b+40:NULL,b+24,n-24,b,key);
    if(mode<0){
        static char info[B],good[64];
        snprintf(good,64,"Local chain verified · %zu bytes",n);
        char*state=ok?good:!b?"Index unavailable":!key?"Key unavailable":l!=32?"Invalid key size":"Verification failed";
        snprintf(info,B,"%s\n\nIndex on %s\n%s/%s\n\nKey file\n%s/%s\n\nEncryption\nXSalsa20-Poly1305 · 256-bit key · libsodium",state,DEV,DDIR,p,DDIR,k);
        *out=fexists("chain")||fexists(k)?info:"";free(key);free(b);return !ok&&**out;}
    if(ok&&!mode){*out="";r=fwrite(b+40,1,n-40,stdout)!=n-40;}
    if(ok&&mode==ChainEdit){
        *out="Index too large or binary";
        if(n-40<=ChainLimit&&!memchr(b+40,0,n-40)){
            memcpy(rev,b+24,16);editing=1;*txt=':';memcpy(txt+1,b+40,n-39);*out=txt;r=0;}}
    if(mode==ChainSave){
        *out="Index changed. Reopen before saving.";
        if(ok&&editing&&!memcmp(rev,b+24,16)){
            U v[ChainLimit+40];size_t z=strlen(txt);char tmp[]="chain/.saveXXXXXX";
            Box*seal=(Box*)dlsym(h,"crypto_secretbox_easy");*out="Save failed";
            if(z<=ChainLimit&&seal&&!getentropy(v,24)&&!seal(v+24,(U*)txt,z,v,key)){
                int f=mkstemp(tmp);
                if(f>=0){int bad=write(f,v,z+40)!=(ssize_t)(z+40)||fsync(f);
                    if(close(f)||bad||rename(tmp,p))unlink(tmp);
                    else{editing=0;*out="Saved";r=0;}}}}
        close(lock);}
    free(key);free(b);return r;}
static int cmd_sync(int c,char**v){
    char*a=c<3?"":v[2],*x;
    int menu=!strcmp(a,"menu"),tty=isatty(0)&&isatty(1);
    int mode=!strcmp(a,"create")?1:!strcmp(a,"show")?0:-1;
    if(c>3||(menu?!tty:*a&&mode<0&&strcmp(a,"status"))){
        puts("a sync  Check local chain (no transfers yet)\n  menu    Setup or options\n  status  Verify and show paths\n  show    Print decrypted index\n  create  New local chain\n  -h, --help  Help");
        a=v[c-1];return !(menu&&c==3)&&strcmp(a,"-h")&&strcmp(a,"--help")&&strcmp(a,"help");}
    int r=chain(mode,&x);
    if(menu||(!*a&&!*x&&tty)){
        const char*m[]={"Create a new sync chain","Connect to an existing chain","Status and paths","Show decrypted index"},
            *w[]={"This computer","Google Drive","Other storage"};char s[32]="";
        raw_set(&raw_orig,ISIG);
        while(m_pick("Sync ",m+(*x?2:0),2,s,32)>0&&!strcmp(s,*m))
            if(m_pick("Index ",w,3,s,32)>0)break;
        raw_exit();
        if(!strcmp(s,*w)||!strcmp(s,m[3])){mode=!strcmp(s,*w);r=chain(mode,&x);}
        else if(strcmp(s,m[2]))return 0;a="menu";}
    if(mode>=0)fputs(x,r?stderr:stdout);
    else{if(!*x)x="No local chain";if(*a)puts(x);
        else printf("%.*s\nLocal only. Nothing transferred.\na sync menu for options\n",(int)strcspn(x,"\n"),x);}
    return r;}
