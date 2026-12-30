# Filmklassiker mit Drohnie, Fassung 2 ohne Sprache (30.12.2026)
Vier Reels zu je 90 s (84 s Film + 6 s Schlussbild), 1080×1920, 24 Bilder/s, komplett im Fernseher der jeweiligen Zeit. Erzählt wird mit Handlung, Musik und Geräuschen, **keine Stimmen, keine Untertitel**.
- `reel_a.js` Lande langsam (80er-Action) · `reel_b.js` Allein im Hangar (90er, fünf Fallen) · `reel_c.js` Der 90. Start (Schwarz-Weiß) · `reel_d.js` Mashup (baut auf den anderen drei auf)
- Kulissen: `nacht.js` (Stadt), `hochhaus.js` (Büro, Aufzugschacht, Dach, Hubschrauber, Wach-Saugroboter), `haus.js`, `buehne.js`. Filmlook, Drohnie, Kamera: `kern.js`. Texte: `text.js`. `stadt.js` ist die alte Neonstadt aus Fassung 1.
## Ablauf
1. Ordner zusammen mit `werkstatt/teilbare-reels` nach `/home/claude/w` kopieren, `npm install`, dazu @fontsource bebas-neue, playfair-display, playfair-display-sc, limelight, chango. `python3 -m http.server 8123` starten.
2. Bilder: `python3 dreh.py a 1,10,20` = Probebilder, `python3 dreh.py a full 0 1008 _1` und `… 1008 2016 _2` = Film. Schlussbild: `python3 ende.py`.
3. Ton: `python3 ton2.py a b c d` (nutzt `ton.py`; Klangbibliothek FluidR3 GM als `fluid.sf2`, MIT; Geräusche aus `sfx/`).
4. Fernseher: `python3 tv.py 80|90|60 100 56` (Blender über `pip install bpy`), `python3 einbau.py a out/a_tv.mp4`, dann `bash kod.sh a <Titel>` (unter 25 MB).
## Musik und Geräusche: Rechte
- Melodien gemeinfrei, eigene Bearbeitung: Beethoven „Ode an die Freude“ (1824), Leontowytsch „Schtschedryk“ (1916), Pierpont „Jingle Bells“ (1857), Rossini „Wilhelm Tell“ (1829), Gruber „Stille Nacht“ (1818). Übrige Musik selbst komponiert.
- Geräusche von freesound.org, alle CC0: 383207, 371562, 376006 (Kinoton) · 187678 (qubodup) · 613670 (unfa) · 587198 (derplayer) · 517637 (SamuelGremaud) · 514385 (SieuAmThanh) · 401706 (tbone1999) · 196632 (FuriousGinger) · 626516 (biphelps).
## Regeln
Nur Anspielungen auf Filmgattungen: keine echten Filmtitel, Figuren, Zitate, Bilder oder Originalmusik verwenden, auch nicht in Captions und Hashtags.
