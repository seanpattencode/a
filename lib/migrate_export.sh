set -eo pipefail;umask 077
cd "${A_SDIR:-$HOME/a}/adata/git"
test -d .git
GIT_TERMINAL_PROMPT=0 git fetch -q --no-tags --no-write-fetch-head origin main:refs/remotes/origin/main
r=$(git rev-parse --short origin/main)
mkdir -p "$HOME/Downloads"
p=$(mktemp -d "$HOME/Downloads/a-git-$r.XXXXXX")
trap 'rm -rf "$p"' ERR
git archive "$r"|tar -x -C "$p"
echo "Exported $p"
