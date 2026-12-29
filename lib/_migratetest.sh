cd "${d%/primary/git}/local"
t=$(mktemp -d drive.XXXXXXXXXXXX);trap 'rm -r "$t"' EXIT
if [ "$1" = txt ];then f=test.txt;echo "TEST COPY ONLY $t" >"$t/src"
else f=index.txt.enc;a sync --fetch >"$t/src";fi
r=a-gdrive2:a-$t-$f;rclone copyto --immutable "$t/src" "$r"
trap 'rm -r "$t";rclone deletefile "$r" || exit 1' EXIT
rclone copyto "$r" "$t/back";cmp "$t/src" "$t/back"
echo "Verified $f · $(wc -c <"$t/back") bytes identical";exit
