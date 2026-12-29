v=$(echo "$v"|tr -d "$k$(echo "$k"|tr a-zA-Z A-Za-z)")
case $k in [A-Z]*) v=$v$k;to=Local;;*)to=a-git;;esac
if [ "$*" = 'docs --copy' ];then v=${v%DP}dp;to='Local test';fi
test -f "$m"||echo /.source >>"$d/.git/info/exclude"
echo "$v" >"$d/.git/roots";mv "$d/.git/roots" "$m"
case $k in *[Pp]) p=common/prompts/default.txt;l=$HOME/.codex/AGENTS.md
 r=$PWD/git;case $k in *P)r=$d;;esac
 case $(readlink "$l") in "$d/$p"|"$PWD/git/$p")ln -sfn "$r/$p" "$l";;esac;;esac
msg="Verified $n files · $to active"
