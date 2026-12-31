#!/bin/bash
# rendert alle Einstellungen, überspringt Vorhandenes; nach Abbruch einfach neu starten
cd /home/claude/b3
for r in 1 2 3; do for x in C:4 K:5 A:5 G:5 H:5 F:4 B:4 D:5 J:4 I:5 E:4; do
 EINST=${x%%:*} P=67 N=${x#*:} MB=2 Q=BALANCED PF=ACCURATE AUS=outsm python3 signal_m.py film >> /tmp/m_${x%%:*}.log 2>&1
done; done; touch /tmp/m_fertig
