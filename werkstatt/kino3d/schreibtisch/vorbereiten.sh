#!/bin/bash
# Laedt Landschaften (swisstopo) und Modelle (Poly Haven). Danach liegt alles als Archiv im Bucket und wird nur noch entpackt.
set -e
PY=${PY:-python3}; A=${ARCHIV:-/daten/teaser-daten-2.tar}
$PY -m pip install -q --root-user-action=ignore rasterio pyproj scipy soundfile librosa 2>&1 | tail -1 || true
if [ -f "$A" ]; then tar xf "$A" -C /home/claude; echo "Daten aus Archiv"; exit 0; fi
mkdir -p /home/claude/ph; cd /home/claude/geo
GROSS=2683-1255,2683-1256,2684-1256 $PY hol.py zuerich 2678 2689 1252 1263 2682 2686 1255 1259
$PY -c 'import sys;sys.path.insert(0,".");import retusche;retusche.machen("zuerich")'
$PY hol.py windpark 2563 2575 1219 1230 2567 2571 1223 1226
$PY hol.py oeschinen 2619 2628 1144 1153 2620 2624 1148 1151
cp /home/claude/geo/hol_ph.py /home/claude/ph/hol_t.py; cd /home/claude/ph
for x in "model desk_lamp_arm_01 2k" "model potted_plant_04 2k" "model binder_notebook 2k" "model Camera_01 2k" "tex american_walnut_veneer 4k" "tex beige_wall_001 2k" "tex leather_white 2k" "tex cliff_side 4k" "tex rock_face_03 4k" "hdri kloofendal_48d_partly_cloudy_puresky 4k" "hdri dresden_station_night 1k" "model fir_tree_01 1k" "model fir_sapling_medium 1k";do $PY hol_t.py $x;done
cd /home/claude/geo; $PY schlank.py fir_tree_01 fir_tree_01_LOD1 /home/claude/geo/fir_tree_01.blend | grep OK; $PY schlank.py fir_sapling_medium fir_sapling_medium_LOD1 /home/claude/geo/fir_sapling_medium.blend | grep OK
rm -f /home/claude/ph/fir_tree_01/fir_tree_01.blend /home/claude/ph/fir_sapling_medium/fir_sapling_medium.blend
D=$(dirname "$A"); if [ -d "$D" ]; then tar cf /tmp/d.tar -C /home/claude ph geo/zuerich geo/windpark geo/oeschinen geo/fir_tree_01.blend geo/fir_sapling_medium.blend; cp /tmp/d.tar "$A.$$"; mv "$A.$$" "$A"; rm -f /tmp/d.tar; fi
echo "Daten geladen"
