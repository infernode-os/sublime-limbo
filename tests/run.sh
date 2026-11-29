#!/bin/sh
# tests/run.sh [vscode-limbo [infernode]] - the package checked as Sublime
# Text's syntax engine reads it (syntect, built here): the syntaxes are
# what gen.py makes from vscode-limbo's grammars; the syntax tests
# (syntax_test_*, Sublime's own format) pass; and with an InferNode tree,
# every Limbo, mk and Inferno shell file Sublime would give a syntax of
# this package to loads and ends with nothing left open.
set -e
here=$(cd "$(dirname "$0")" && pwd)
top=$(dirname "$here")
vsc=${1:-$top/../vscode-limbo}
tree=${2:-}
python3 "$top/gen.py" -c "$vsc"
python3 "$here/mktests.py"
git -C "$top" diff --quiet -- tests/syntax_test_* 2>/dev/null || { echo "tests/syntax_test_* are not what mktests.py writes"; exit 1; }
(cd "$here/tool" && cargo build -q --release)
pk=$(mktemp -d)
trap 'rm -rf "$pk"' EXIT
mkdir "$pk/Packages"
ln -s "$top" "$pk/Packages/Limbo"
"$here/tool/target/release/syntest" "$here" "$pk/Packages" | grep -E 'Testing|Assertion|Ok\(|exiting'
if [ -n "$tree" ]; then
	"$here/tool/target/release/check" "$pk/Packages" "$tree"
else
	echo "SKIP: no InferNode tree given: the tree's files not loaded"
fi
