#!/bin/bash
# Rechnet fehlende Bilder der Zusatzszenen Waldjagd und Sturm. szenen.sh ORDNER
P=/home/claude/bv/bin/python; cd "$(dirname "$0")"; mkdir -p $1/jagd $1/sturm
SZENE=sturm $P film.py innen1 960 10 $1/sturm 0:150 >> $1/log.txt 2>&1
SZENE=jagd $P film.py innen2 960 10 $1/jagd 0:180 >> $1/log.txt 2>&1
echo FERTIG >> $1/log.txt
