# Reel 04 „Der Faden“ (Probebilder 31.12.2026)
Schnitte auf 116,2 BPM wie Reel 03: 0 / 4,13 / 10,33 / 15,49 / 20,65 / 25,82 / 29,95 s.
- Landschaft (Szenen 0, 1, 2, 4, 5): `f.js`, gebaut mit `faden.py` im Ordner von `../landschaft` (braucht `nacht.py` daneben, erzeugt film5.js, world5.js, sky5.js). Start `python3 go5.py f 720 1280 0:372:1 0 ff`. Neu: Burgruine (`ruine()`), Hügel, Leuchtfaden (`faden()`), Wegpunkt-Schilder (`punkt()`).
- Handy (Szene 3): `handyszene.js` mit `kino.js`, `modelle.js` aus reel-01/02. `schirm.py` nimmt 17 Bildschirme auf (Ordner `sch/`), Punkt 4 wird aus der Zone gezogen. Zeit läuft ab 0, also Bilder 0:124 entsprechen Film 372 bis 495.
- Bildschirm: Wegpunkt-Editor nach dem alten Reel, im Design „Morgenlicht“, Beispielkarte.
- Alles rechnen: `alles.sh` (rund 95 Minuten, vorhandene Bilder werden übersprungen), Bilder nach `voll/` zusammenführen, `ton.py`, `titel.py tv full`, `film.sh`.
