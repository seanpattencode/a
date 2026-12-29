set -eu
cd "${A_SDIR:-$HOME/a}/adata/primary/git"
git add -fA -- notes
git diff --cached --quiet -- notes || git commit -qm Notes -- notes
