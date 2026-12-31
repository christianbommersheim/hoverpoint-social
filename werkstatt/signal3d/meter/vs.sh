# vs.sh A:0.5,3 B:4,6.5 …  -> /tmp/l/sheet.jpg
al=""
for x in "$@"; do e=${x%%:*}; t=${x#*:}; EINST=$e P=${P:-34} N=${N:-6} Q=FAST PF=FAST python3 signal_m.py prev $t 2>&1 | grep "Error\|line \|^t \|Wald" ; al="$al,$t"; done
al=${al#,}; P=${P:-34} python3 kino/entw.py $al; python3 sh.py $al ${SP:-5}
