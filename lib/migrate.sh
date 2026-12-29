set -eu
umask 077
s=${0%.sh}
b=${s}_backup.sh
d=${A_SDIR:-$HOME/a}/adata/primary/git
case "$*" in
backup|export)exec bash "${s}_$1.sh";;
check) cd "$d";test -d .git;test -s .source;test -s common/prompts/default.txt
git fsck --connectivity-only --no-dangling;exec git log -1 --format='Verified local Git · %h';;
txt|index) . "${0%/*}/_migratetest.sh";;
ssh\ *) shift;exec python3 "${s}_ssh.py" "$@";;
table|table\ *) k=${2-}
 case $k in
 E)a migrate export||echo "Export failed. Check origin and Downloads.";exit;;
 B|A|O)
  case $k in B)set --;;A)set -- daily;;O)set -- off;;esac
  a backup "$@"||echo "Backup failed"
  exit;;esac;;
docs|'docs --copy') k=DP;;
*) echo 'a migrate backup|export|table|check|docs [--copy]|ssh NAME KEY [--copy]';exit 2;;esac
f=${0%/*}
. "$f/_migrate.sh"
