static int git_in_repo(const char*p){char c[P];snprintf(c,P,"%s/.git",p);return fexists(c);}

static void ensure_adata(void) {
    char c[B];
    if(!git_in_repo(SROOT)){
        snprintf(c,B,"gh repo clone seanpattencode/a-git '%s' 2>/dev/null",SROOT);
        if(!system(c))puts("✓ Cloned adata/git");
        else{mkdirp(SROOT);snprintf(c,B,"git init -qb main '%s'",SROOT);
            (void)!system(c);puts("✓ Init adata/git (gh auth login for sync)");}
    }
    snprintf(c,B,"%s/my",SROOT);mkdir(c,0755);
}

static const char*note_url(const char*fn,const char*msg){
    static char l[P+256];
    if(!fn)return "Save failed";
    char o[512];if(nshare()){signal(SIGCHLD,SIG_DFL);
        int r=pcmd("a notesync",o,128);o[strcspn(o,"\n")]=0;
        snprintf(l,sizeof l,"%s%s\nLocal file · %s",r?"Saved locally. Master unconfirmed. Run a sync.":"✓ Saved to ",r?"":o,fn);return l;}
    if(NT==primary)return doclock()?"Locked":doclog(fn);
    int fd=open("/tmp/.a_note.lock",O_CREAT|O_WRONLY|O_CLOEXEC,0644);if(fd>=0)flock(fd,LOCK_EX);
    char c[B*2];
    snprintf(c,B*2,"r=$(git --git-dir='%s/.git' remote get-url origin|sed 's#.*github.com[:/]##;s#\\.git$##') && test -n \"$r\" && "
        "gh api -X PUT \"repos/$r/contents/notes/%s\" -f message=%s -f content=\"$(base64 <'%s'|tr -d '\\n')\" --jq .content.html_url",SROOT,bname(fn),msg,fn);
    int bad=pcmd(c,o,512);
    if(fd>=0)close(fd);
    if(bad||strncmp(o,"https",5))return "Saved locally. Legacy upload failed.";
    snprintf(l,sizeof l,"saved → %.*s",(int)strcspn(o,"\n"),o);return l;}
