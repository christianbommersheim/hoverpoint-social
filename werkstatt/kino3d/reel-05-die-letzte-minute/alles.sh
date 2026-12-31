cd /home/claude/w/r05
[ -f fr/0099.jpg ] || python3 go.py 720 1280 4.155 20 fr
for r in 100:248:1 372:496:1 496:620:1; do python3 go.py 720 1280 $r 20 fr; done
cd ../v4; python3 go6.py m 720 1280 0:99:1 0 fm
python3 go6.py m 720 1280 620:719:1 0 fm; echo FERTIG
