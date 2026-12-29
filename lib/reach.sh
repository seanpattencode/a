d=/dev/null;case $1 in ui) cd "$(dirname "$0")"&&cat reach.html reach_drive.html reach_help.html reach_test.html reach_upload.html;;
drive) { a driveprobe||{ test $? = 2&&rclone about a-gdrive2: >$d&&a driveprobe; }; } 2>$d||echo 'Check login or retry.';;
rclone) a migrate txt >$d 2>&1&&echo 'Drive matched. File trashed.'||echo 'Check a-gdrive2 and cleanup.';;
*) s=$(a sync status)||exit;case $s in *'Local copy.'*) p=$(echo "$s"|sed -n '4s/:.*//p')
 ssh -nToBatchMode=yes -oStrictHostKeyChecking=yes -oConnectTimeout=4 -- "$p" '~/.local/bin/a sync --fetch' >$d 2>&1&&echo 'Reached primary.'||echo 'Primary unavailable.';;
*) (ss -lnt||netstat -an) 2>$d|grep -Eq '^LISTEN.*:22 |^tcp.*[.:]22 .*LISTEN'&&echo 'Port 22 open. Test on a peer.'||echo 'Check port 22.';;esac;;esac
