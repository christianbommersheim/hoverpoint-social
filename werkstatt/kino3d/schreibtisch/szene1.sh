cd /home/claude/geo; P=/home/claude/bv/bin/python; O=/home/claude/s1; mkdir -p $O
SZ1=0:240 AZ=215 EL=34 EX=0 BW=1 $P flughafen.py zuerich 800 14 $O/welt >> $O/log.txt 2>&1
SZ1=0:240 $P tisch.py 800 16 $O/tisch "(0,0,1)" "(0,1,0)" 25 "(0,1,0)" >> $O/log.txt 2>&1
echo FERTIG >> $O/log.txt
