set -eu
umask 077
PATH=$HOME/micromamba/bin:$PATH
d=${A_SDIR:-$HOME/a}/adata
cd "$d/primary/git/notes"
g(){ git --git-dir="$d/local/notes.git" "$@"; }
grep -q N ../.source
s=${0%/*};op=${1-}
if [ "$op" = check ];then
 test -w .;test -w "$d/local/notes.git";test ! -e "$d/local/notes.git/index.lock"
else
 g add -fA .
 g diff --cached --quiet || g commit -qm Notes
fi
if peer=$(g config notes.primary);then . "$s/_notepeer.sh"
else
 result=$(flock -F . python3 "$s/noteplace.py" "$op")
fi
[ "$op" = check ] || sh "$s/notecommit.sh"
rev=$(g rev-parse --short=10 HEAD)
[ "$result" != Ubuntu ] || result="Ubuntu · $rev"
z=$(g --no-optional-locks status --porcelain)
if [ "$z${result##* }" = "$rev" ];then echo "$result"
elif [ "$op" = check ];then echo 'Master reachable · run a sync'
else exit 1;fi
