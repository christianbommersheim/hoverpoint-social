cd /home/claude/ph
for a in "hdri workshop 8k" "hdri meadow_2 8k" "hdri autumn_meadow 8k" "hdri horn-koppe_snow 8k" "tex wood_planks_dirt 4k" "model bench_vice_01 4k" "model combination_wrench 4k" "model screwdrivers_02 4k" "model small_oil_can_01 4k" "model metal_toolbox 4k"; do python3 hol.py $a & done; wait
