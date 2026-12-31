# Hoverpoint-Drohne (3D-Modell, 31.12.2026)
Eigenes Modell einer klappbaren Kameradrohne. **Kein Nachbau eines Herstellermodells** und kein fremdes Logo: Christian wünscht maximale Glaubwürdigkeit ohne Marken- oder Designrechte zu verletzen. Bitte nicht an ein bestimmtes DJI-Modell annähern. Bild: `Hoverpoint-Drohne_Modell.jpg`.

- **Blender/Cycles:** `../drehteller/drohne.py`, `g,props,gimbal=drohne()`. Breite rund 1, Nase nach +y. `props` = Liste (Objekt, Drehsinn).
- **three.js, Simulator, andere Reels:** `hoverpoint-drohne.glb` (rund 80.000 Dreiecke, 2,3 MB; Logo und Schriftzug enthalten). Knoten `propeller_vorn_links`, `_vorn_rechts`, `_hinten_links`, `_hinten_rechts` um die Hochachse drehen (Drehsinn in `userData.drehsinn`), `gimbal` kippen. Nase zeigt in three.js nach −z, oben ist +y. Umgebungslicht mit Reflexen nötig (`../filmbild/kino.js`, `umgebung()`), sonst wirken Lack und Glas flach.
- Neu erzeugen: `python export_glb.py ziel.glb` im Ordner `drehteller`.
- Keine Anbauten ergänzen (Regel: an klassifizierten Drohnen wird nichts verändert).
