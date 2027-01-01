#!/bin/bash
# Laedt Landschaften (swisstopo) und Modelle (Poly Haven). Danach liegt alles als Archiv im Bucket und wird nur noch entpackt.
set -e
PY=${PY:-python3}; A=${ARCHIV:-/daten/teaser-daten-2.tar}
$PY -m pip install -q --root-user-action=ignore rasterio pyproj scipy soundfile librosa 2>&1 | tail -1 || true
# Lungernsee und Laubbaeume (01.01.2027), eigenes Archiv
see(){ A3=${A%/*}/teaser-daten-3.tar; if [ -f "$A3" ]; then tar xf "$A3" -C /home/claude; echo "Lungernsee aus Archiv"; return; fi
  cd /home/claude/geo; GROSS=2655-1182,2654-1182,2655-1183,2654-1183 $PY hol.py lungern 2646 2663 1162 1189 2653 2657 1180 1185
  cd /home/claude/ph; cp /home/claude/geo/hol_ph.py hol_t.py; for x in tree_small_02 island_tree_02; do $PY hol_t.py model $x 1k; done
  cd /home/claude/geo; for x in tree_small_02 island_tree_02; do $PY schlank.py $x ${x}_LOD1 /home/claude/geo/$x.blend | grep OK; rm -f /home/claude/ph/$x/$x.blend; done
  tar cf /tmp/d3.tar -C /home/claude geo/lungern geo/tree_small_02.blend geo/island_tree_02.blend ph/tree_small_02 ph/island_tree_02; cp /tmp/d3.tar "$A3.$$"; mv "$A3.$$" "$A3"; rm -f /tmp/d3.tar; }
if [ -f "$A" ]; then tar xf "$A" -C /home/claude; echo "Daten aus Archiv"; see; exit 0; fi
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
see
