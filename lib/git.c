static int git_in_repo(const char *p) {
    char c[P]; snprintf(c, P, "%s/.git", p); return dexists(c)||fexists(c);
}

static void ensure_adata(void) {
    char c[B];
    if(!git_in_repo(SROOT)){
        snprintf(c,B,"gh repo clone seanpattencode/a-git '%s' 2>/dev/null",SROOT);
        if(!system(c))puts("✓ Cloned adata/git");
        else{mkdirp(SROOT);snprintf(c,B,"git -C '%s' init -q&&git -C '%s' checkout -b main 2>/dev/null",SROOT,SROOT);
            (void)!system(c);puts("✓ Init adata/git (gh auth login for sync)");}
    }
    char d[P];snprintf(d,P,"%s/my",SROOT);mkdir(d,0755);
}

static const char*note_url(const char*fn,const char*msg){
    static char l[P+256];
    if(!fn)return "Save failed";
    if(nshare()){char o[128];signal(SIGCHLD,SIG_DFL);
        int r=pcmd("a notesync",o,128);o[strcspn(o,"\n")]=0;
        snprintf(l,sizeof l,"%s%s\nLocal file · %s",r?"Saved locally. Master unconfirmed. Run a sync.":"✓ Saved to ",r?"":o,fn);return l;}
    if(NT==primary)return doclock()?"Locked":doclog(fn);
    const char*rel=fn;size_t sl=strlen(SROOT);if(!strncmp(fn,SROOT,sl)&&fn[sl]=='/')rel=fn+sl+1;
    int fd=open("/tmp/.a_note.lock",O_CREAT|O_WRONLY|O_CLOEXEC,0644);if(fd>=0)flock(fd,LOCK_EX);
    char c[B*2],o[512]="";
    snprintf(c,B*2,"D='%s';"
        "r=$(git -C $D remote get-url origin 2>/dev/null|sed 's#.*github.com[:/]##;s#\\.git$##');[ -n \"$r\" ]||exit 1;"
        "d=$(base64 -w0 <'%s' 2>/dev/null||base64 <'%s'|tr -d '\\n');"
        "gh api --method PUT \"repos/$r/contents/%s\" -f message=%s -f content=\"$d\" --jq .content.html_url",SROOT,fn,fn,rel,msg);
    pcmd(c,o,512);o[strcspn(o,"\n")]=0;
    if(fd>=0)close(fd);
    if(!strncmp(o,"https",5))snprintf(l,300,"saved \342\206\222 %s",o);else snprintf(l,300,"saved locally · sync FAILED · retry: a sync");
    return l;}
