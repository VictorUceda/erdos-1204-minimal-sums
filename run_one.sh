#!/bin/sh
# run_one.sh k : exact S(k) (UB = greedy prefix sum) and A(k) (UB = OEIS A008407(k)+1; a witness must be found)
k=$1
cd "$(dirname "$0")"
mkdir -p data/raw
S=$(awk -v k=$k '$1==k{print $3}' greedy.txt)
./bb $k sum $S > data/raw/sum_$k.txt
H=$(awk -v k=$k '$1==k{print $2}' data/b008407.txt)
if [ -n "$H" ] && [ "${MAXMODE:-1}" = 1 ]; then ./bb $k max $((H+1)) > data/raw/max_$k.txt; fi
