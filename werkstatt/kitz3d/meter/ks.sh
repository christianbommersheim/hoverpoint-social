al=""
for x in "$@"; do e=${x%%:*}; t=${x#*:}; EINST=$e P=${P:-50} N=${N:-10} MB=${MB:-3} Q=HIGH PF=ACCURATE python3 kitz_m.py prev $t 2>&1 | grep "Error\|line [0-9]\|^t " ; al="$al,$t"; done
al=${al#,}; P=${P:-50} python3 kino/entw.py $al; python3 sh.py $al ${SP:-2}
