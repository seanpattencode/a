set -eu
umask 077
PATH=$HOME/.local/bin:$HOME/micromamba/bin:$PATH
d=${A_SDIR:-$HOME/a}/adata
r=$d/local/notes.git
cd "$d/primary/git/notes"
g(){ git --git-dir="$r" "$@"; }
grep -q N ../.source
commit(){ "$@" add -fA .; "$@" diff --cached --quiet -- .||"$@" commit -qm Notes -- .; }
op=${1-};q=
if [ "$op" = check ];then
 q=-S
 test -w .;test -w "$r";test ! -e "$r/index.lock"
else exec 9>"$r/save";python3 -c "import fcntl;fcntl.flock(9,2)";commit g;fi
if peer=$(g config notes.primary);then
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
else
 result=$(flock -F . python3 $q "${0%/*}/noteplace.py" "$op")
fi
[ "$op" = check ] || commit git
rev=$(g rev-parse --short=10 HEAD)
[ "$result" != Ubuntu ] || result="Ubuntu · $rev"
z=$(g --no-optional-locks status -s)
if [ "$z${result##* }" = "$rev" ];then g update-ref refs/confirmed "$rev";date '+%b %d %H:%M:%S' >"$r/synced";echo "$result"
elif [ "$op" = check ];then echo 'Master reachable · run a sync'
else exit 1;fi
