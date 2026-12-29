set -eo pipefail
umask 077
d=${A_SDIR:-$HOME/a}/adata
cd "$d/local/agitdrive"
for t in *.tar;do
 if (( $# )) && [[ -s $t.verified ]] && tar cf - -C "$d" git|cmp -s - "$t";then echo "$PWD/$t";exit;fi
done
f=a-git-$(hostname)-$(date +%Y%m%dT%H%M%S.%N).tar
k=$HOME/.ssh/a-air2-1
r=a-gdrive2:a-git-backup/$f.age
test ! -e "$f"
tar cf "$f" -C "$d" git
tar df "$f" -C "$d" >&2
age -R "$k.pub" -R mac.pub -o "$f.age" "$f"
age -d -i "$k" "$f.age"|cmp - "$f"
echo "Uploading $r" >&2
rclone copyto --immutable --drive-chunk-size 64M "$f.age" "$r"
rclone cat "$r"|cmp - "$f.age" >&2
sha256sum "$f" "$f.age" >"$f.sha256"
echo "$r" >"$f.verified"
printf 'Legacy a-git verified · %s\n%s\n' "$(date -Iseconds)" "$r" >../storage.txt
echo "Verified $r" >&2
echo "$PWD/$f"
