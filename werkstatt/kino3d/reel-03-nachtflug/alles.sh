cd /home/claude/w/r03
python3 go.py 720 1280 0:99:1 20 fr; python3 go.py 720 1280 248:372:1 20 fr
cd ../v4; python3 go4.py n 720 1280 100:248:1 0 fn; python3 go4.py n 720 1280 372:496:1 0 fn; python3 go4.py n 720 1280 620:719:1 0 fn; [ -f fn/n0099.jpg ] || python3 go4.py n 720 1280 4.155 0 fn
cd ../r03; python3 go.py 720 1280 496:620:1 28 fr; echo FERTIG
