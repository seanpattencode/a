 export GIT_SSH_COMMAND="ssh -oBatchMode=yes -oStrictHostKeyChecking=yes -oConnectTimeout=5 -oServerAliveInterval=5 -oServerAliveCountMax=1"
 send(){ $GIT_SSH_COMMAND -nT "$peer" '~/.local/bin/a notesync' "$@"; }
 if [ "$op" = check ];then result=$(send check)
 else
  result=$(send)
  url=$peer:a/adata/local/notes.git
  g fetch -q "$url" notes
  g merge-tree --write-tree HEAD FETCH_HEAD >/dev/null
  g merge -q --no-edit FETCH_HEAD
  if [ "$(g rev-list -1 FETCH_HEAD..)" ];then
   g push -q "$url" HEAD:notes
   result=$(send)
  fi
 fi
