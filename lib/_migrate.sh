cd "${d%/primary/git}"
case $k in G|L|R)
 case $k in R)set -- sync;;G)set -- notesync drive;;L)set -- notesync local;;esac
 a "$@" >/dev/null&&msg=Synced||msg="Sync failed"
 k=;;esac
case $k in DP|[dnspDNSP])
 test -d "$d/.git"||git init -qb docs "$d"
 exec 9>"$d/.git/save";flock 9
 test "$(git -C "$d" branch --show-current)$(git -C "$d" remote)" = docs;;
'');;*)exit 2;;esac
m=$d/.source;v=$(cat "$m" 2>/dev/null||:)
case $v in 'TEST COPY ONLY') v=dp;;Local)v=DP;;esac
if [ "$k" ];then
 if n=$(python3 "${s}_store.py" "$k" "$b");then
  . "$f/_migrate_set.sh"
 else case $? in 2)msg="Copies differ";;3)msg="Bad copy";;*)msg="Copy failed";;esac
  msg="$msg. Master unchanged.";fi
fi
echo "${msg-}"
if [ "$k" = DP ];then test "${msg%% *}" = Verified;exit;fi
python3 "${s}_table.py" "$v"
