#!/bin/bash
# kontakt.sh BREITE SAMPLES ORDNER bilder
for m in tisch innen0 innen1 innen2;do /home/claude/bv/bin/python "$(dirname "$0")/film.py" $m "$1" "$2" "$3" "$4" 2>&1 | grep -E "BILD|Error|Trace|line|gebaut|sky";done
