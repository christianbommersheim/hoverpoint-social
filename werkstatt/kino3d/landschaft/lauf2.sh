cd /home/claude/w/v4
for x in "b 706" "d 713" "a 668"; do set -- $x; for n in 1 2 3 4 5 6; do python3 go2.py $1 720 1280 0:$2:1 0 fr/$1 && break; sleep 3; done; done
