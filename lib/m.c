/* platonic agent: FILE = the agent (adata/git/m/agents/<name>.txt); model = ANY cmd stdin->stdout */
static volatile sig_atomic_t g_halt;
static void m_sint(int s){(void)s;g_halt=1;}
static void m_ap(const char*sf,const char*h,const char*t){FILE*f=fopen(sf,"a");if(f){fprintf(f,"## %s\n%s\n",h,t);fclose(f);}}
static void m_fresh(char*fn){strftime(fn,128,"%y%m%d-%H%M%S",localtime(&(time_t){time(0)}));}
#define MCF "claude -p --tools '' --strict-mcp-config --model '%s' --effort '%s'"  /* MCP leak made models distrust the tag tool */
static void m_cmdstr(char*o){const char*mc=cfget("m_cmd");if(*mc){snprintf(o,B,"%s",mc);return;}
    const char*md=cfget("m_model"),*ef=cfget("m_effort");
    snprintf(o,B,MCF,*md?md:"claude-fable-5",*ef?ef:"max");}
static int m_splice(char*o,const char*f,const char*v){
    char c[B];m_cmdstr(c);size_t fn=strlen(f);
    char*p=strstr(c,f),*q=p?strchr(p+fn,'\''):0;if(!q)return 0;
    snprintf(o,B,"%.*s%s%s",(int)(p+fn-c),c,v,q);return 1;}
static void m_run(const char*sf,const char*wd){
    static char b[1<<16],x[B*4],mc[B];char last[B]="";
    m_cmdstr(mc);
    for(int i=0;i<25&&!g_halt;i++){
        double t0=tkms();
        snprintf(x,sizeof x,"{ cat '%s/common/prompts/%s.txt' 2>/dev/null;echo 'cwd: %s';cat '%s/common/prompts/m-shell.txt' 2>/dev/null||echo 'Tool: <bash>cmd</bash> runs it, output fed back; no valid tag = final answer.';cat '%s';} | %s",SROOT,*cfget("prompt")?cfget("prompt"):"default",wd,SROOT,sf,mc);
        FILE*p=popen(x,"r");if(!p)return;
        size_t al=0;ssize_t n;char ch[4096];
        while(!g_halt){
            struct pollfd pf={fileno(p),POLLIN,0};int pr=poll(&pf,1,100);  /* timeout keeps ^C live mid-wait */
            if(pr<0)break;if(!pr)continue;
            n=read(pf.fd,ch,sizeof ch);if(n<=0)break;
            fwrite(ch,1,(size_t)n,stdout);fflush(stdout);
            if(al+(size_t)n<sizeof b-1){memcpy(b+al,ch,(size_t)n);al+=(size_t)n;}}
        pclose(p);b[al]=0;
        if(!al)fputs(strcpy(b,"(empty reply — a m cmd?)"),stdout);
        fprintf(stderr,"\n\033[2m[%.1fs]\033[0m\n",(tkms()-t0)/1e3);
        m_ap(sf,"assistant",b);
        char*cm=0;for(char*s=b,*q=0;(s=strstr(s,"<bash>"));s=q+7){if(!(q=strstr(s+6,"</bash>")))break;*q=0;cm=s+6;}  /* LAST complete pair only; unclosed tag never runs */
        if(!cm||g_halt)break;
        if(!strcmp(cm,last))break;  /* repeat = loop, stop */
        snprintf(last,B,"%s",cm);
        printf("\033[33m$ %s\033[0m\n",cm);
        snprintf(x,sizeof x,"cd '%s'&&(%s) 2>&1|tail -c 4000",wd,cm);
        p=popen(x,"r");al=p?fread(b,1,sizeof b-1,p):0;if(p)pclose(p);b[al]=0;
        if(!al)strcpy(b,"(no output)");
        fputs(b,stdout);
        m_ap(sf,"tool",b);
    }
    snprintf(x,sizeof x,"flock /tmp/.a_git.lock sh -c \"cd '%s'&&git add m&&git commit -qm m&&timeout 8 git push -q\" >/dev/null 2>&1 &",SROOT);
    (void)!system(x);
}
/* picks set m_cmd ONLY (fleet keys untouched) */
static int m_slash(char *m){
    static char ib[64][96];static const char*it[64];char ol[8192];int n=0;
    {char gc[B];snprintf(gc,B,"printf '/new\tfresh\n/q\tquit\n';printf '%%s\tmodel\n' claude-fable-5 opus sonnet haiku;printf '%%s\teffort\n' max xhigh high medium low;"  /* exact fable id: bare alias = 5.1 = regression */
        "awk -F'\t' '!/^#/&&NF>1{print $1\"\tserver\"}' '%s/m/models.txt' 2>/dev/null;"
        "cd '%s/m/agents' 2>/dev/null&&ls -t|sed 's/\\.txt$//'|while read -r f;do printf '/%%s\t%%.50s\n' \"$f\" \"$(sed -n 2p \"$f.txt\")\";done",SROOT,SROOT);pcmd(gc,ol,sizeof ol);}
    for(char*q=ol;*q&&n<64;){char*nl=strchr(q,'\n');int L=nl?(int)(nl-q):(int)strlen(q);
        if(L){snprintf(ib[n],96,"%.*s",L,q);it[n]=ib[n];n++;}if(!nl)break;q=nl+1;}
    char sel[96];
    if(m_pick("> /",it,n,sel,sizeof sel)<=0)return 1;
    char *tb=strchr(sel,'\t');int srv=tb&&strstr(tb+1,"server"),eff=tb&&strstr(tb+1,"effort");if(tb)*tb=0;
    if(sel[0]=='/'){snprintf(m,B,"%s",sel);return 1;}
    char nc[B];
    if(eff){if(!m_splice(nc,"--effort '",sel)){puts("\033[999Hx cmd takes no --effort");return 0;}}
    else if(srv){char gc[B];snprintf(gc,B,"grep -m1 '^%s\t' '%s/m/models.txt'|cut -f2-",sel,SROOT);pcmd(gc,nc,B);nc[strcspn(nc,"\n")]=0;if(!nc[0])return 1;}
    else if(!m_splice(nc,"--model '",sel)){const char*ef=cfget("m_effort");snprintf(nc,B,MCF,sel,*ef?ef:"max");}
    cfset("m_cmd",nc);snprintf(m,B,"/new");return 1;
}
/* NULL on quit; buf lives until next call */
static char* m_input(const char *sfn){
    static size_t cap;static char *m;if(!m){cap=4096;m=malloc(cap);}
    struct termios o,r;tcgetattr(0,&o);r=o;r.c_lflag&=~(tcflag_t)(ICANON|ECHO|ISIG);r.c_cc[VMIN]=1;r.c_cc[VTIME]=0;tcsetattr(0,TCSANOW,&r);
    size_t l=0;int paste=0,q=0;
    pr: {load_cfg();char mc[B];m_cmdstr(mc);struct winsize w={0};ioctl(1,TIOCGWINSZ,&w);int W=w.ws_col?w.ws_col:80;
        printf("\033[?2004h\033[999H\n\033[2m%s · %s · /=menu\033[0m\n",sfn,mc);
        for(int k=0;k<=2*W;k++)fputs(k==W?"\n\n":"─",stdout);fputs("\033[A\r> ",stdout);}fflush(stdout);l=0;
    for(;;){
        unsigned char c;if(read(0,&c,1)!=1){q=1;break;}
        if(c==27){char s[8];int av=0;usleep(2000);ioctl(0,FIONREAD,&av);
            if(!av){putchar('\n');goto pr;}
            (void)!read(0,s,1);if(s[0]!='['&&s[0]!='O')continue;
            size_t si=0;while(si<7){if(read(0,s+1+si,1)!=1)break;char e=s[1+si];si++;if(isalpha((unsigned char)e)||e=='~')break;}
            if(si>=4&&!memcmp(s+1,"20",2)&&s[4]=='~')paste=s[3]=='0';
            continue;}
        if(c=='/'&&!l&&!paste){snprintf(m,B,"/%s",sfn);if(!m_slash(m))goto pr;l=strlen(m);break;}
        if(c=='\r'||c=='\n'){if(!paste)break;(void)!write(1,"\n",1);if(l+2>cap)m=realloc(m,cap*=2);m[l++]='\n';}
        else if(c==127||c==8){while(l&&(m[l-1]&0xC0)==0x80)l--;if(l){l--;(void)!write(1,"\b \b",3);}}
        else if(c==21){putchar('\n');goto pr;}
        else if(c==3||(c==4&&!l)){q=1;break;}
        else if(c>=32||c=='\t'){if(l+2>cap)m=realloc(m,cap*=2);m[l++]=(char)c;(void)!write(1,&c,1);}
    }
    m[l]=0;
    (void)!write(1,"\n\n\033[?2004l",10);tcsetattr(0,TCSANOW,&o);
    return q?NULL:m;
}
static int cmd_m(int c,char**v){
    if(c>2){char k[32];snprintf(k,32,"|%s|",v[2]);
        if(strstr("|cmd|model|agent|effort|",k)){load_cfg();snprintf(k,32,"m_%s",v[2]);
            if(c>3){char val[B]="";ajoin(val,B,c,v,3);cfset(k,strcmp(val,"clear")?val:"");}
            printf("%s=%s\n",k,cfget(k));return 0;}
        if(!strcmp(v[2],"use")){load_cfg();if(c>4){cfset("m_agent",v[3]);cfset("m_model",v[4]);if(c>5)cfset("m_effort",v[5]);}
            printf("m_agent=%s m_model=%s m_effort=%s m_cmd=%s\n",cfget("m_agent"),cfget("m_model"),cfget("m_effort"),cfget("m_cmd"));return 0;}}
    perf_disarm();init_db();load_cfg();signal(SIGINT,m_sint);
    char fn[128],sf[P];int ai=2;CWD(wd);
    m_fresh(fn);
    if(c>2){ai=3;if(strcmp(v[2],"new"))snprintf(fn,128,"%s",v[2]);}
    snprintf(sf,P,"%s/m/agents",SROOT);mkdirp(sf);
ag: snprintf(sf,P,"%s/m/agents/%s.txt",SROOT,fn);
    if(c>ai){char pr[B]="";ajoin(pr,B,c,v,ai);m_ap(sf,"user",pr);m_run(sf,wd);return 0;}
    if(!getenv("TMUX")){char b2[B],sn[64];ajoin(b2,B,c,v,0);snprintf(sn,64,"m-%s",fn);tm_new(sn,wd,b2);tm_go(sn);return 0;}
    {size_t tl=0;char*tb=readf(sf,&tl);printf("\033[2J\033[999H");if(tb){fputs(tl>4000?tb+tl-4000:tb,stdout);free(tb);}}
    for(;;){
        g_halt=0;
        char*m=m_input(fn);
        if(!m)return 0;
        if(!*m)continue;
        if(m[0]=='/'){m[strcspn(m,"\n")]=0;
            if(!strcmp(m,"/q"))return 0;
            if(!strcmp(m,"/new"))m_fresh(fn);
            else snprintf(fn,128,"%s",m+1);
            goto ag;}
        m_ap(sf,"user",m);
        m_run(sf,wd);
    }
}
