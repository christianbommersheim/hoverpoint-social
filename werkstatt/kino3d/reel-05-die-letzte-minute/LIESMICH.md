# Reel 05 „Die letzte Minute“ (fertig 31.12.2026)
Schnitte auf 116,2 BPM wie Reel 03 und 04: 0 / 4,13 / 10,33 / 15,49 / 20,65 / 25,82 / 29,95 s. Die Zeit friert bei rund 2,05 s ein und läuft ab 23,65 s wieder.
- Wiese (Szenen 0, 2, 5): `m.js`, gebaut mit `minute.py` im Ordner von `../landschaft` (braucht `nacht.py`, `biene.js`, `hund.glb`, `pilot.glb` aus reel-03 und `hoverpoint-drohne.glb`). Start `python3 go6.py m 720 1280 0:99:1 0 fm`. `f.zeit` hält Gras und Licht an.
- Nahszenen 1 (Haarriss), 3 (Checkliste), 4 (Propellertausch): `m5.js` mit `kino.js` und `modelle.js` aus reel-01/02. Szene 4 mit mindestens 20 Teilbildern, sonst flimmern die Propeller.
- Neue Modelle, wiederverwendbar: `biene.js` (Honigbiene und Fell-Funktion), Golden Retriever `hund2.py` (Blender 5, `pip install bpy`; `python3 hund2.py modell`, dann `python3 hund2.py bild hund.exr 1500 56 360000`, rund 10 min), `hund_png.py` → `hund_bild.png`, `hund_glb.py` → `hund.glb`.
- Hund in der Szene: Bildfläche mit echtem Haar, genau aus der Blickrichtung bei 14,7 s gerechnet. Andere Kamera heißt neu rechnen. Schatten kommt vom unsichtbaren 3D-Körper. `nd` im Nachbearbeitungs-Shader (`minute.py`) dämpft den Sonnendunst vor nahen Motiven, sonst werden Auge und Nase grau.
- Ton: `ton.py` (Musik bricht beim Einfrieren ab und setzt bei 23,65 s wieder ein). Alles rechnen: `alles.sh`.
- Checkliste: `schirm05.html`, Wortlaut am 31.12.2026 von web.hoverpoint.info/checklisten/standard übernommen (11 Punkte), `schirm.py` nimmt 48 Bilder auf (Ordner `sch/`).

- **31.12.: Hund verworfen** (Christian: wirkt wie ein Comic-Hund). In Szene 2 steht jetzt ein eingefrorener Fußball mit Tautropfen und Halmen (`ballV` in `m.js`, ganz im Shader, keine Bilddateien). Die Fassung mit Hund liegt als `m_hund.js` daneben, `hund.glb` und `hund_bild.png` braucht nur sie. Szene 2 rechnen: `python3 go6.py m 720 1280 248:372:1 0 fm`.
- Fußball von Christian am 31.12. bestätigt. Film: `reels/2027-04-27-die-letzte-minute-3d/`.
