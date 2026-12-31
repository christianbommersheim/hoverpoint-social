cd /home/claude/w/v4
python3 go5.py f 720 1280 0:99:1 0 ff; python3 go5.py f 720 1280 100:372:1 0 ff; python3 go5.py f 720 1280 496:719:1 0 ff; [ -f ff/f0099.jpg ] || python3 go5.py f 720 1280 4.155 0 ff
cd ../r04; python3 go.py 720 1280 0:124:1 18 fr; echo FERTIG
