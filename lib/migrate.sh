set -eu
umask 077
s=${0%.sh}
d=${A_SDIR:-$HOME/a}/adata/primary/git
case "$*" in
backup|export)exec bash "${s}_$1.sh";;
check) cd "$d";test -d .git;test -s .source;test -s common/prompts/default.txt
git fsck --connectivity-only --no-dangling;exec git log -1 --format='Verified local Git · %h';;
txt|index) . "${0%/*}/_migratetest.sh";;
ssh\ *) shift;exec python3 "${s}_ssh.py" "$@";;
table|table\ *) k=${2-};;
docs|'docs --copy') k=DP;;
*) echo 'a migrate backup|export|table|check|docs [--copy]|ssh NAME KEY [--copy]';exit 2;;esac
cd "${d%/primary/git}"
case $k in
E)bash "${s}_export.sh"||echo "Export failed. Check origin and Downloads.";exit;;
B|A|O)
 case $k in B)set --;;A)set -- daily;;O)set -- off;;esac
 a backup "$@"||echo "Backup failed";exit;;
G|L|R)
 case $k in R)set -- sync;;G)set -- notesync drive;;L)set -- notesync local;;esac
 a "$@" >/dev/null&&msg=Synced||msg="Sync failed"
 k=;;
DP|[dnspDNSP])
 test -d "$d/.git"||git init -qb docs "$d"
 exec 9>"$d/.git/save";a sync lock
 test "$(git -C "$d" branch --show-current)$(git -C "$d" remote)" = docs;;
'');;*)exit 2;;esac
m=$d/.source;v=;[ ! -f "$m" ]||read -r v <"$m"||:
case $v in 'TEST COPY ONLY') v=dp;;Local)v=DP;;esac
if [ "$k" ];then
 if n=$(python3 "${s}_store.py" "$k" "${s}_backup.sh");then
  . "${0%/*}/_migrate_set.sh"
 else case $? in 2)msg="Copies differ";;3)msg="Bad copy";;*)msg="Copy failed";;esac
  msg="$msg. Master unchanged.";fi
fi
echo "${msg-}"
case $k in DP)test "${msg%% *}" = Verified;exit;;esac
python3 "${s}_table.py" "$v"
