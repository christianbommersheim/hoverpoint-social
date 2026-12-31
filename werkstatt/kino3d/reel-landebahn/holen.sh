# Vorlagen von Poly Haven (CC0). hol.py liegt auf der Karte schon in /home/claude/ph
mkdir -p /home/claude/ph;cd /home/claude/ph
for a in "hdri rural_winter_roadside ${HD:-8k}" "hdri small_harbour_sunset ${HD:-8k}" "model grass_medium_01 2k" "model grass_medium_02 2k" "tex damp_beach_sand 4k" "tex brown_mud_leaves_01 4k" "tex concrete_floor_worn_001 4k" "tex asphalt_02 4k"; do python3 hol.py $a & done; wait
