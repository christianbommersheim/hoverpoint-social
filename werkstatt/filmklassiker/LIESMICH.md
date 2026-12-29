# Filmklassiker mit Drohnie (29.12.2026)
Vier Reels zu je 90 s (84 s Film + 6 s Schlussbild), 1080×1920, 24 Bilder/s, komplett im Fernseher der jeweiligen Zeit.
- `reel_a.js` Lande langsam (80er) · `reel_b.js` Allein im Hangar (frühe 90er) · `reel_c.js` Der 90. Start (Schwarz-Weiß) · `reel_d.js` Mashup
- Kulissen: `stadt.js`, `haus.js` (Haus, Wohnzimmer, Akku-Einbrecher, Speicherkarte), `buehne.js` (Tafel, Sir Kopter). Filmlook, Drohnie und Kamera: `kern.js`. Titel, Untertitel, Handy: `text.js`.
## Ablauf
1. Inhalt dieses Ordners zusammen mit `werkstatt/teilbare-reels` in einen Arbeitsordner `/home/claude/w` kopieren, `npm install`, dazu @fontsource bebas-neue, playfair-display, playfair-display-sc, limelight, chango. `python3 -m http.server 8123` starten.
2. Dialoge: Texte und Zeiten in `lines_neu.py` → `vo.py` (Piper-Stimmen thorsten high als `th.onnx` und thorsten_emotional medium als `em.onnx`, beide CC0) → `best.py` (nimmt je Satz die verständlichste Fassung, Whisper small in `wh/`) → `check.py` (schreibt `daten.js`).
3. Bilder: `python3 dreh.py a 1,10,20` = Probebilder, `python3 dreh.py a full 0 1008 _1` und `… 1008 2016 _2` = Film. Rund 9 Minuten je Reel bei zwei Läufen.
4. Ton: `python3 ton.py` (eigene Musik und Geräusche; Klangbibliothek FluidR3 GM als `fluid.sf2`, MIT), −18 LUFS.
5. Fernseher: `python3 tv.py 80|90|60 100 56` (Blender über `pip install bpy`), `python3 einbau.py a out/a_tv.mp4`, dann `bash kod.sh a <Titel>` (unter 25 MB). Bei a sind zwei nachgerechnete Abschnitte in `TEILE` eingetragen; nach komplettem Neurechnen die Sonderzeile für a löschen.
## Regeln
Nur Anspielungen auf Filmgattungen: keine echten Filmtitel, Figuren, Zitate, Bilder oder Filmmusik verwenden, auch nicht in Captions und Hashtags.
