cd /home/claude/w/v4
for r in 0:99:1 248:372:1 620:719:1; do python3 go6.py m 720 1280 $r 0 fm; done
cd ../r05
[ -f fr/0099.jpg ] || python3 go.py 720 1280 4.155 20 fr
for r in 100:248:1 372:496:1 496:620:1; do python3 go.py 720 1280 $r 20 fr; done
echo FERTIG
