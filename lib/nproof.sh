set -eu
cd "${A_SDIR:-$HOME/a}/adata/primary/git/notes"
grep -q N ../.source
g(){ git --git-dir=../../../local/notes.git "$@"; }
op=check;[ "$1" != 1 ]||op=
s=$(a notesync $op 2>&1|sed '/^[0-9]*us$/d'|tail -1)
echo "${s:-Master unconfirmed}"
{ r=$(g rev-parse -q --verify refs/confirmed)||{ echo -;exit; }
echo "$r";shift
[ $# -gt 0 ]||exit 0
g ls-tree "$r" -- "$@"|while read -r mode type id f;do
 if [ "$type" = blob ]&&[ -f "$f" ]&&[ "$id" = "$(g hash-object -- "$f")" ];then echo "$f";fi
done; }|{ pwd;g config notes.primary||echo
echo "$(a sync show 2>/dev/null|sed -n 's/^notes=//p')";cat; }
