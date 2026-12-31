#!/bin/bash
# Rechnet alle fehlenden Bilder. alles.sh ORDNER
P=/home/claude/bv/bin/python; cd "$(dirname "$0")"
for i in 1 2; do for m in innen0 innen1 innen2 tisch; do $P film.py $m 1120 12 $1 0:607 >> $1/log.txt 2>&1; done; $P linse.py 1120 32 $1 0:607 >> $1/log.txt 2>&1; done; echo FERTIG >> $1/log.txt
