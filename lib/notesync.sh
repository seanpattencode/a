set -eu
umask 077
PATH=$HOME/.local/bin:$HOME/micromamba/bin:$PATH
a=${A_SDIR:-$HOME/a}/adata
cd "$a/primary/git"
d=$PWD;m=.source;k=
grep -q N $m
n=notes;files=.;q=;op=${1-}
g(){ git --git-dir="$r" "$@"; }
r=$a/local/$n.git
peer=$(g config notes.primary||:)
commit(){ for f in $files;do
 "$1" add -fA "$f";"$1" diff --cached --quiet -- "$f"||"$1" commit -qm "$n" -- "$f"
done; }
case $op in
docs)
 n=docs;files="adocs mem";r=$a/local/$n.git
 exec 9>.git/save;a sync lock
 grep -q D $m||k=D
 [ "$peer" ]||[ ! "$k" ]||{ echo inactive;exit; }
 mkdir -p $files
 if [ ! -d "$r" ];then
  g --work-tree=. init -qb $n
  g config receive.denyCurrentBranch updateInstead
  [ "$peer" ]||g commit -qm $n --allow-empty
 fi;;
check)cd notes;q=-S;test -w .;test -w "$r";test ! -e "$r/index.lock";;
*)op=;cd notes;exec 9>"$r/save";a sync lock;;
esac
[ "$q" ]||commit g
rev(){ g rev-parse -q --short=10 HEAD; }
if [ "$peer" ];then
 export GIT_SSH_COMMAND="ssh -S %d/.ssh/a-%C -oBatchMode=yes -oStrictHostKeyChecking=yes -oConnectTimeout=5 -oServerAliveInterval=5 -oServerAliveCountMax=1"
 send(){ $GIT_SSH_COMMAND -nT "$peer" "~/.local/bin/a notesync $op"; }
 s=$(send)
 [ "$s" != inactive ]||{ echo "$s";exit; }
 h=$(rev||:)
 if [ ! "$q" ]&&[ "$h" != "${s##* }" ];then
  url=$peer:a/adata/local/$n.git
  g fetch -q "$url" "$n"
  [ -z "$h" ]||g merge-tree --write-tree HEAD FETCH_HEAD >/dev/null||{ echo "$n conflict" >&2;exit 1; }
  g merge -q --no-edit FETCH_HEAD
  h=$(rev)
  if [ "$h" != "${s##* }" ];then g push -q "$url" HEAD:"$n";s=$(send);fi
 fi
else
 a sync --fetch >/dev/null
 s=Docs
 [ "$op" = docs ]||s=$(flock -F . python3 $q "${0%/*}/noteplace.py" "${1-}")
 h=$(rev)
 case $s in Ubuntu|Docs)s="$s · $h";;esac
fi
[ "$q" ]||commit git
z=$(g --no-optional-locks status -s $files)
if [ "$z${s##* }" = "$h" ];then
 if [ "$k" ];then v=$(cat $m);. "${0%/*}/_migrate_set.sh";fi
 g update-ref refs/confirmed "$h";date '+%b %d %H:%M:%S' >"$r/synced";echo "$s"
elif [ "$q" ];then echo 'Master reachable · run a sync'
else exit 1;fi
