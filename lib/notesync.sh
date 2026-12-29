set -eu
umask 077
PATH=$HOME/.local/bin:$HOME/micromamba/bin:$PATH
d=${A_SDIR:-$HOME/a}/adata
r=$d/local/notes.git
cd "$d/primary/git/notes"
g(){ git --git-dir="$r" "$@"; }
grep -q N ../.source
s=${0%/*};op=${1-};q=
if [ "$op" = check ];then
 q=-S
 test -w .;test -w "$r";test ! -e "$r/index.lock"
else
 g add -fA .
 g diff --cached --quiet || g commit -qm Notes
fi
if peer=$(g config notes.primary);then . "$s/_notepeer.sh"
else
 result=$(flock -F . python3 $q "$s/noteplace.py" "$op")
fi
[ "$op" = check ] || sh "$s/notecommit.sh"
rev=$(g rev-parse --short=10 HEAD)
[ "$result" != Ubuntu ] || result="Ubuntu · $rev"
z=$(g --no-optional-locks status -s)
if [ "$z${result##* }" = "$rev" ];then echo "$result"
elif [ "$op" = check ];then echo 'Master reachable · run a sync'
else exit 1;fi
