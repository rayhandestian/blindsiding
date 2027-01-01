#!/bin/sh
# Build the external verifier, run it on its embedded list, then compare it
# with this repository's Rust restricted solver and with the session's
# independent checker program on subsets of the list.
# Usage: sh review/external-verifier/run.sh   (from the repository root, after `make build`)
set -e
here=review/external-verifier
tmp=$(mktemp -d)
g++ -O3 -std=c++17 $here/check-blindsiding.cpp -o $tmp/check
g++ -O2 -std=c++17 review/checker/game.cpp -o $tmp/game
$tmp/check
mkdir $tmp/subsets
python3 $here/make_subsets.py data/families/k3_l0_n14.txt $tmp/subsets
cp data/families/k3_l0_n14_min.txt $tmp/subsets/zz_shrunk_list.txt
bad=0
for f in $tmp/subsets/*.txt; do
  c=$($tmp/check --stdin < $f | grep "One blind" | awk '{print $NF}')
  if solver/target/release/family 3 0 $f | grep -q "no sorter sorts them all"; then r=NO; else r=YES; fi
  if $tmp/game R 3 0 $f | grep -q "NO SORTER SORTS ALL"; then g=NO; else g=YES; fi
  printf "%-24s %5s trains   external %-3s  rust %-3s  checker %-3s\n" $(basename $f .txt) $(wc -l < $f) $c $r $g
  [ "$c" = "$r" ] && [ "$c" = "$g" ] || bad=1
done
rm -rf $tmp
if [ $bad = 0 ]; then echo "the three programs agree on every list"; else echo "MISMATCH"; exit 1; fi
