# Vorlagen von Poly Haven (CC0). AUFL=4k fuer Proben im Chat
cd /home/claude/ph
for a in "hdri hilly_terrain_01 ${HD:-8k}" "model grass_medium_01 2k" "model grass_medium_02 2k" "model dandelion_01 2k" "model tree_stump_01 ${AUFL:-4k}"; do python3 hol.py $a & done; wait
