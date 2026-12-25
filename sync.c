// reworked sync 12/24/26 to be implemented below. May need another rewrite in the future but this is aimed to get somehing workable sooner than never and its failures will probably inform a rewrite that cant be done today without more knowledge.
#include <dlfcn.h>
static int fresh(const char*p,void*d,size_t n){
    int f=open(p,O_CREAT|O_EXCL|O_WRONLY,0600);
    if(f<0)return 1;ssize_t r=write(f,d,n);return close(f)||r!=(ssize_t)n;}
static int chain(int mode,char**out){
    static void*h;const char*s[]={"libsodium.so.26","libsodium.so.23","libsodium.so","libsodium.dylib",0};
    for(int i=0;!h&&s[i];i++)h=dlopen(s[i],RTLD_NOW);
    if(!h){*out="Install libsodium\n";return 1;}
    *out="Cannot open chain\n";
    int(*init)(void)=(int(*)(void))dlsym(h,"sodium_init");
    typedef unsigned char U;
    typedef int Box(U*,const U*,unsigned long long,const U*,const U*);Box*box=(Box*)dlsym(h,mode>0?"crypto_secretbox_easy":"crypto_secretbox_open_easy");
    if(!init||init()<0||!box||chdir(DDIR))return 1;
    char*p="chain/index.txt.enc",*k="chain.key";
    if(mode>0){
        static char t[B]="Created\n";char host[256],*u=getenv("USER");U b[B+40],key[32];
        if(!u||gethostname(host,256)||getentropy(key,32)||getentropy(b,24))return 1;
        host[strcspn(host,".")]=0;
        size_t n=(size_t)snprintf(t+8,B-8,"ssh=%s@%s.local:%s/%s\ndummy=Hello 🌎\n",u,host,DDIR,p);
        if(n>=B-8||box(b+24,(U*)t+8,n,b,key))return 1;
        if(mkdir("chain",0700)){if(errno==EEXIST)*out="Chain exists. Run a sync show\n";return 1;}
        if(fresh(k,key,32)||fresh(p,b,n+40))return 1;*out=t;return 0;}
    size_t l,n=0;U*key=(U*)readf(k,&l),*b=(U*)readf(p,&n);
    int ok=key&&l==32&&b&&n>=40&&!box(mode?NULL:b+40,b+24,n-24,b,key);
    if(mode<0){
        static char info[B],good[64];
        snprintf(good,64,"Local chain verified · %zu bytes",n);
        char*state=ok?good:!b?"Index unavailable":!key?"Key unavailable":l!=32?"Invalid key size":"Verification failed";
        snprintf(info,B,"%s\n\nIndex on %s\n%s/%s\n\nKey file\n%s/%s\n\nEncryption\nXSalsa20-Poly1305 · 256-bit key · libsodium",state,DEV,DDIR,p,DDIR,k);
        *out=fexists("chain")||fexists(k)?info:"";free(key);free(b);return 0;}
    if(!ok)return 1;*out="";return fwrite(b+40,1,n-40,stdout)!=n-40;}
static int cmd_sync(int c,char**v){
    int make=c==3&&!strcmp(v[2],"create");
    if(!make&&(c!=3||strcmp(v[2],"show"))){
        if(!isatty(0)||!isatty(1))return puts("a sync command received")<0;
        const char*m[]={"Create a new sync chain","Connect to an existing chain"},
            *w[]={"This computer","Google Drive","Other storage"};char s[32]="";
        raw_set(&raw_orig,ISIG);
        while(m_pick("Sync (Esc exits) ",m,2,s,32)>0&&!strcmp(s,*m))
            if(m_pick("Sync index (Esc back) ",w,3,s,32)>0)break;
        raw_exit();if(strcmp(s,*w))return 0;make=1;}
    double t=tkms();char*m;int r=chain(make,&m);
    fputs(m,r?stderr:stdout);fflush(stdout);dprintf(2,"%.4fms\n",tkms()-t);_exit(r);}
