set -eu
cd "${A_SDIR:-$HOME/a}/adata/primary/git/notes"
grep -q N ../.source
d=../../../local/notes.git
g(){ git --git-dir=$d "$@"; }
n(){ s=$(a notesync $1 2>&1|sed '/^[0-9]*us$/d'|tail -1); }
n check
case $s in *sync)n "";;esac
l=$(cat $d/synced 2>/dev/null||:)
echo "${s:-Master unconfirmed}"
{ r=$(g rev-parse -q --verify refs/confirmed)||{ echo -;exit; }
echo "$r"
[ $# -gt 0 ]||exit 0
g ls-tree "$r" -- "$@"|while read -r mode type id f;do
 if [ "$type" = blob ]&&[ -f "$f" ]&&[ "$id" = "$(g hash-object -- "$f")" ];then echo "$f";fi
done; }|{ pwd;g config notes.primary||echo
echo "$(a sync show 2>/dev/null|sed -n 's/^notes=//p')";echo "$l";cat; }
