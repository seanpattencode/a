set -eu;umask 077
d=${A_SDIR:-$HOME/a}/adata
s=$d/primary/git
case $# in
2) s=$1;p=$2;;
0|1) case ${1-} in
daily|off)
 j=primary-$(cat "$d/local/.device")
 if [ "$1" = daily ];then
  a cron add "$j" 03:00 a backup
  [ ! -d /run/systemd/system ]||systemctl --user is-active -q "a-$j.timer"||{ a cron rm "$j";exit 1; }
 else test ! -e "$d/git/hub/$j.txt"||a cron rm "$j";fi
 exit;;esac
test -s "$s/.source"
p=${1:-$d/backup/primary}
exec 9>"$s/.git/save";flock 9;;
*)exit 2;;esac
s=$(cd "$s"&&pwd -P)
mkdir -p "$p"
p=$(cd "$p"&&pwd -P)
case "$p/" in "$s/"*|//*)exit 1;;esac
n=${s##*/};test -n "$n"
t=$(mktemp -d "$p/.copy.XXXXXXXX")
trap 'rm -rf "$t"' EXIT
cp -a "$s" "$t/$n"
diff -qr "$s" "$t/$n" >/dev/null
f=$p/$(date +%Y%m%d-%H%M%S)-${t##*.}
mv "$t" "$f"
echo "Verified $f/$n"
