set -eu
umask 077
PATH=$HOME/.local/bin:$HOME/micromamba/bin:$PATH
d=${A_SDIR:-$HOME/a}/adata
cd "$d/primary/git"
grep -q N .source
n=notes;files=.;q=;op=${1-}
g(){ git --git-dir="$r" "$@"; }
r=$d/local/notes.git
peer=$(g config notes.primary||:)
commit(){ for f in $files;do
 "$1" add -fA "$f";"$1" diff --cached --quiet -- "$f"||"$1" commit -qm "$n" -- "$f"
done; }
case $op in
docs)
 n=docs;files="adocs mem";r=$d/local/docs.git
 exec 9>.git/save;a sync lock
 [ "$peer" ]||grep -q D .source||{ echo inactive;exit; }
 mkdir -p $files
 if [ ! -d "$r" ];then
  g --work-tree="$PWD" init -qb docs
  g config receive.denyCurrentBranch updateInstead
  [ "$peer" ]||g commit -qm docs --allow-empty
 fi;;
check)cd notes;q=-S;test -w .;test -w "$r";test ! -e "$r/index.lock";;
*)cd notes;exec 9>"$r/save";a sync lock;;
esac
[ "$q" ]||commit g
rev(){ g rev-parse -q --verify --short=10 HEAD; }
if [ "$peer" ];then
 export GIT_SSH_COMMAND="ssh -S %d/.ssh/a-%C -oBatchMode=yes -oStrictHostKeyChecking=yes -oConnectTimeout=5 -oServerAliveInterval=5 -oServerAliveCountMax=1"
 case $op in docs|check);;*)op=;;esac
 send(){ $GIT_SSH_COMMAND -nT "$peer" "~/.local/bin/a notesync $op"; }
 s=$(send)
 [ "$s" != inactive ]||{ echo inactive;exit; }
 if [ ! "$q" ]&&[ "$(rev)" != "${s##* }" ];then
  url=$peer:a/adata/local/$n.git
  g fetch -q "$url" "$n"
  if rev;then g merge-tree --write-tree HEAD FETCH_HEAD||{ echo "$n conflict" >&2;exit 1; };fi >/dev/null
  g merge -q --no-edit FETCH_HEAD
  if [ "$(g rev-list -1 FETCH_HEAD..)" ];then
   g push -q "$url" HEAD:"$n"
   s=$(send)
  fi
 fi
else
 a sync --fetch >/dev/null
 s=Docs
 [ "$op" = docs ]||s=$(flock -F . python3 $q "${0%/*}/noteplace.py" "$op")
fi
[ "$q" ]||commit git
h=$(rev)
case $s in Ubuntu|Docs)s="$s · $h";;esac
z=$(g --no-optional-locks status -s -- $files)
if [ "$z${s##* }" = "$h" ];then
 if [ "$op" = docs ]&&! grep -q D .source;then k=D;v=$(cat .source);d=$PWD;m=.source;. "${0%/*}/_migrate_set.sh";fi
 g update-ref refs/confirmed "$h";date '+%b %d %H:%M:%S' >"$r/synced";echo "$s"
elif [ "$q" ];then echo 'Master reachable · run a sync'
else exit 1;fi
