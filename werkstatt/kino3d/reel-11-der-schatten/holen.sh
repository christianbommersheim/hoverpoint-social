# Vorlagen von Poly Haven (CC0)
mkdir -p /home/claude/ph; cd /home/claude/ph
for a in "hdri qwantani_sunset_puresky ${HD:-8k}" "model grass_medium_01 2k" "model grass_medium_02 2k" "model dandelion_01 2k" "model wooden_picnic_table ${AUFL:-4k}" "model modified_thermos 2k" "model fir_tree_01 1k" "model rubber_boots 4k" "tex dirt_floor 4k" "model tree_small_02 2k"; do python3 hol.py $a & done; wait
