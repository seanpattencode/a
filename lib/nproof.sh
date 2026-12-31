set -eu
cd "${A_SDIR:-$HOME/a}/adata/primary/git/notes"
grep -q N ../.source
d=../../../local/notes.git
g(){ git --git-dir=$d "$@"; }
n(){ a notesync "$@" 2>&1|sed '/^[0-9]*us$/d'|tail -1; }
s=$(n check)
case $s in *sync)s=$(n);;esac
echo "${s:-Master unconfirmed}"
pwd
g config notes.primary||echo
echo "$(a sync show 2>/dev/null|sed -n 's/^notes=//p')"
cat $d/synced 2>/dev/null||echo
r=$(g rev-parse -q --verify refs/confirmed)||{ echo -;exit; }
echo "$r"
[ $# = 0 ]||g ls-tree "$r" -- "$@"|while read -r m t id f;do
 if [ -f "$f" ]&&[ "$id" = "$(g hash-object -- "$f")" ];then echo "$f";fi
done
