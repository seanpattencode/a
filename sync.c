// reworked sync 12/24/26 to be implemented below. May need another rewrite in the future but this is aimed to get somehing workable sooner than never and its failures will probably inform a rewrite that cant be done today without more knowledge.
static int cmd_sync(int c,char**v){(void)c;(void)v;
    if(!isatty(0)||!isatty(1))return puts("a sync command received")<0;
    raw_set(&raw_orig,ISIG);
    m_pick("Sync (Esc exits) ",(const char*[]){"Create a new sync chain","Connect to an existing chain"},2,NULL,0);
    raw_exit();return 0;}
