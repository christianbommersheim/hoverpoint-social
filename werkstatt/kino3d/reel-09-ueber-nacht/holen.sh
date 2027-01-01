# Vorlagen von Poly Haven (CC0)
mkdir -p /home/claude/ph; cd /home/claude/ph
for a in "hdri qwantani_sunset_puresky ${HD:-8k}" "hdri qwantani_dusk_2_puresky ${HD:-8k}" "hdri qwantani_night_puresky ${HD:-8k}" "hdri qwantani_dawn_puresky ${HD:-8k}" "hdri qwantani_morning_puresky ${HD:-8k}" "model grass_medium_01 2k" "model grass_medium_02 2k" "model dandelion_01 2k" "model painted_wooden_bench ${AUFL:-4k}" "model modified_thermos 2k" "model fir_tree_01 1k" "model tree_small_02 2k"; do python3 hol.py $a & done; wait
