static char primary[P],picks[24],rdir[P];
static char*baseof(int k){return k&&(strchr(picks,k)||strchr(picks,k+32))?primary:SROOT;}
static void roots(void){
    snprintf(primary,P,"%s/primary/git/.source",AROOT);
    FILE*f=fopen(primary,"r");*strrchr(primary,'/')=0;*picks=0;
    if(f){if(fgets(picks,24,f)){if(*picks=='T')strcpy(picks,"dp");if(*picks=='L')strcpy(picks,"DP");}fclose(f);}
    snprintf(rdir,P,"%s/notes",baseof('N'));}
static char*label(int k){return baseof(k)==SROOT?"Legacy Git":strchr(picks,k)?"Local Git":"TEST COPY ONLY";}
#define DOC baseof('D')
#define PR baseof('P')
#define NT baseof('N')
static int nshare(void){char f[P];snprintf(f,P,"%s/notes.git/config",DDIR);return NT==primary&&!access(f,F_OK);}
#define SH baseof('S')
/* init */
static void init_paths(void) {
    const char *h = getenv("HOME");
#ifdef __CYGWIN__
    static char hb[80];const char*hu=getenv("USERNAME");  /* PS/cmd launch: Windows env has no HOME */
    if(!h&&hu){snprintf(hb,80,"/home/%s",hu);setenv("HOME",hb,1);h=hb;}
#endif
    if (!h) h = "/tmp";
    snprintf(HOME, P, "%s", h);
    {const char*t=getenv("TMPDIR");snprintf(TMP,P,"%s",t&&*t?t:"/tmp");}
#ifdef __APPLE__
    /* non-interactive ssh PATH on macOS omits Homebrew, so tmux/brew tools aren't found. prepend them once. */
    {const char*pe=getenv("PATH");if(!pe||!strstr(pe,"/opt/homebrew/bin")){char np[4096];snprintf(np,4096,"/opt/homebrew/bin:/usr/local/bin:%s",pe?pe:"/usr/bin:/bin");setenv("PATH",np,1);}}
#endif
    char self[P];
#ifdef __APPLE__
    ssize_t n = -1; uint32_t sz = P - 1;
    if (_NSGetExecutablePath(self, &sz) == 0) { n = (ssize_t)strlen(self); char rp[P]; if (realpath(self, rp)) { snprintf(self, P, "%s", rp); n = (ssize_t)strlen(self); } }
#else
    ssize_t n = readlink("/proc/self/exe", self, P - 1);
#endif
    const char*e=getenv("A_SDIR");
    if(e&&*e)snprintf(SDIR,P,"%s",e);
    else if(n>0&&memchr(self,'/',(size_t)n)){self[n]=0;*strrchr(self,'/')=0;char*a=strstr(self,"/adata/local");if(a)*a=0;strcpy(SDIR,self);}
    else snprintf(SDIR,P,"%s/a",h);
    snprintf(AROOT,P,"%s/adata",SDIR);
    snprintf(SROOT,P,"%s/git",AROOT);
    roots();
    snprintf(DDIR, P, "%s/local", AROOT);
#ifdef __CYGWIN__  /* Bundled tools before Windows Git; environ avoids setenv's ~28ms conversion. */
    if(!getenv("A_PYOK")){static char p[B*4];snprintf(p,sizeof p,"PATH=%s:/bin:%s",DDIR,getenv("PATH"));for(char**e=environ;*e;e++)if(!strncmp(*e,"PATH=",5))*e=p;}
#endif
}
static void init_dev(void) {
    char df[P]; snprintf(df, P, "%s/.device", DDIR);
    FILE *f = fopen(df, "r");
    if (f) { if (fgets(DEV, 128, f)) DEV[strcspn(DEV, "\n")] = 0; fclose(f); }
    if (!DEV[0] || !strcmp(DEV, "localhost")) {
        DEV[0] = 0; mkdirp(DDIR);
        if (!access("/data/data/com.termux", F_OK)) {
            FILE *p = popen("getprop ro.product.model 2>/dev/null", "r");
            if (p) { if (fgets(DEV, 128, p)) { DEV[strcspn(DEV, "\n")] = 0; for (char *c = DEV; *c; c++) *c = (*c == ' ') ? '-' : (char)tolower((unsigned char)*c); } pclose(p); }
        }
        if (!DEV[0]) gethostname(DEV, 128);
        f = fopen(df, "w"); if (f) { fputs(DEV, f); fclose(f); }
    }
    snprintf(LOGDIR, P, "%s/backup/%s", AROOT, DEV);
}
