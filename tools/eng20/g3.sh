# g3.sh name from to json  -> two processes
cd /tmp/e22; m=$(( ($2+$3)/2 )); (node g3.js "${4:-{\}}" $2,$m >$1.1 2>&1)& (node g3.js "${4:-{\}}" $m,$3 >$1.2 2>&1)& wait; cat $1.1 $1.2 >$1.txt; echo "== $1"; python3 g3sum.py $1.txt
