# Vorlagen von Poly Haven (CC0), Reliefs zeichnen, Stadtbild einmal rechnen
cd /home/claude/ph
for a in "hdri grasslands_sunset ${HD:-8k}" "model grass_medium_01 2k" "model grass_medium_02 2k" "model dandelion_01 2k" "model wooden_stool_01 4k" "tex oak_veneer_01 4k" "tex rough_concrete 4k"; do python3 hol.py $a & done; wait
cd /home/claude/tueren; python3 relief.py
[ -f stadt.jpg ] || { W=1600 SP=256 python3 stadt.py; [ -n "$ZIEL" ] && mkdir -p "$ZIEL" && cp stadt.jpg "$ZIEL/"; }
