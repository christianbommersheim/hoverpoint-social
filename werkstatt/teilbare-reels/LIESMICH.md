# Werkstatt für teilbare Reels

Jede HTML-Seite (1080×1920) hat eine Funktion `draw(t)` und eine Länge `DUR`. `shot.py` fotografiert 30 Bilder je Sekunde und baut daraus ein Video, `audio.py` erzeugt den Ton selbst (keine Fremdmusik).

## Start
1. Ordner an einen Arbeitsplatz außerhalb des Repos kopieren, dort `npm install` und `mkdir -p out /tmp/l`.
2. `python3 -m http.server 8123` im Ordner im Hintergrund starten. Python braucht playwright (Chromium), numpy, scipy, pillow; dazu ffmpeg.
3. Vorschau: `python3 shot.py <seite> 0,5,12` ergibt `/tmp/l/<seite>.jpg`. Immer erst ansehen.
4. Video: `python3 shot.py <seite> full`, Ton: `python3 audio.py` (baut alle; für ein neues Reel einen eigenen Abschnitt schreiben), dann `bash mux.sh <seite> <Titel>`.
5. Posts 4:5: `posts.html` und `posts.py`.

## Seiten
- `chat.html` (zweite Folge über `?v=2`, in shot.py als `chat2`): Chat mit Drohnie. Neue Folge = neue Nachrichtenliste.
- `quiz.html`: drei Fragen mit Countdown. `typen.html`: Sammelkarten. `geschenk.html`: Weihnachtspaket. `hoehe.html`: Größenvergleich. `signal.html` und `sicht.html`: 3D-Szenen mit three.js.
- `warp.json`: streckt einzelne Abschnitte (Zeit in der Seite → Zeit im Video).
- `img/`: Drohnie-Posen (lacht, zwinkert, cool, daumen, herz, schreck, traurig, schlaf, griff, winkt, froh) und Logos (logo0 für helle, logo1 für dunkle Flächen).

## Gestaltung
- Erstes Bild trägt die ganze Aussage. Ein Gedanke je Reel, am Ende ein Grund zum Weiterschicken. Hoverpoint nur im Schlussbild.
- Lesetempo großzügig: 25–50 Sekunden, jede Karte oder Aussage mindestens 3 Sekunden fertig sichtbar stehen lassen.
- Text zwischen y=220 und y=1560, rechts 110 px frei (Bedienelemente der Plattformen).
- Archivo 900, kräftige Flächen, jedes Reel mit eigener Farbwelt. Dateien unter 25 MB.

## Schlussbild (seit 13.12.2026 Pflicht)
Christian, 13.12.2026: Im End-Screen Hoverpoint mit Kontakt-/Downloadmöglichkeiten stärker hervorheben.
- `endcard.html` (6 s): Logo + Name, Claim, App Store, Google Play, web.hoverpoint.info, QR-Code (hoverpoint.info), info@hoverpoint.info, @hoverpoint_app.
- Rendern: `python3 shot.py endcard full`, Ton: `python3 audio_shop.py` (erzeugt auch out/endcard_n.wav).
- Anhängen: `python3 splice.py <reel_mit_ton.mp4> <schnitt_s> <ziel.mp4>` – Reel bis Schnitt, Ton blendet aus, dann Schlussbild mit eigenem Ton.
- Jedes neue Reel bekommt dieses Schlussbild; die eigene Schlussfrage (Kommentar/Weiterschicken) bleibt davor ca. 3 s stehen.

## Shop-Reels
`shop.html?v=a|b|c` (a Geschenkideen, b Ugly-Sweater-Abstimmung, c Kinder-Shirts). Produktbilder sind eigene Mockups aus den Merch-Motiven (merch/…), Farben beispielhaft. Preise vom 13.12.2026 (hoverpoint.myspreadshop.de) – vor Wiederverwendung prüfen.

## Karton-Check (seit 15.12.2026)
Karussells 4:5 nach dem Muster des Revell-Warnposts: `karton.html?k=k1…k6` und `python3 karton.py [k1 …]` (Ausgabe `out/Hoverpoint-Karton-Check-<Thema>-<n>.jpg`, Übersicht `/tmp/l/<k>.jpg`). Neue Folge = neuer Eintrag in `S` (Folienarten: cover, heisst, rows, check, falle, step, end). Logo und Name stehen auf jeder Folie. Herstellerangaben nur von der Herstellerseite, Regeln nur aus amtlichen Quellen; Fußzeile `DISH` bei Folgen mit Produktnamen.

## ProFlyCenter-Reels (16.12.2026)
`pfc.html?v=a|b|c|d` (a Ablaufdatum, b Gleiche Drohne – andere Regeln, c A2-Quiz, d Drohnen-Level), gemeinsames Schlussbild `pfcend.html` (7 s, beide Logos, Kontakt beider Firmen, Provisionshinweis). Ton `audio_pfc.py`. Anhängen: `python3 splice.py <reel.mp4> <schnitt> <ziel.mp4> pfcend`. Logos weiß/schwarz: img/pfc_w.png, img/pfc_k.png. Ecke oben: beide Logos + „WERBUNG“.

## BVCP-Reels (17.12.2026)
`bvcp.html?v=a|b|c|d` (a Wer redet mit, b 5 Vorteile, c Video geklaut, d 1.800 Stimmen), Schlussbild `bvcpend.html` (BVCP-Grün #A3D41E, Schwarz). Logos von bvcp.de (img/bvcp_w.png, img/bvcp_k.png). Musik mit `audio_schnitt.py` auf die Schnitte gelegt, Schlussbild per `splice.py … bvcpend` angehängt, Ton danach ersetzt.

## Wochenpaket 22.–27.12.2026 (gebaut 18.12.2026)
- `woche.html?v=a|b` (in shot.py als `wochea`/`wocheb`): a „Siehst du sie noch?“ (Sichtweite, Münzvergleich, Probeflug), b „Chat mit Drohnie – Tag 2“ (Chat im Handy, danach Wetter-Check). Szenen-System wie pfc.html; Szene 0 ist ab dem ersten Bild fertig (data-a=-1). Logo + Name oben links durchgehend (#top).
- Ton: `python3 audio_woche.py` (Bausteine aus audio.py), dann `bash mux.sh wochea Sichtweite` und `python3 splice.py out/Hoverpoint-Reel-Sichtweite.mp4 35 <ziel>.mp4` (b: Schnitt 34.5).
- Post „Dein Drohnenjahr 2026“: `jahr.html`, `python3 jahr.py` (4 Seiten 4:5, Logo + Name auf jeder Seite).
- Achtung SVG in Vorlagen: unquotierte Attribute vor `/>` (z. B. `fill=none/>`) brechen das SVG – Werte in Anführungszeichen setzen.

## Uhr-App-Reels (21.12.2026, vorbereitet, Starttermin offen – bestimmt Google)
- `uhr.html?v=a|b|c|d|e` (shot.py: `uhra`…`uhre`): a „10 Dinge“ (80 s + Schlussbild), b Nachweis-Kontrolle mit A/B/C-Frage, c Chat mit Drohnie, d Golden Hour, e Hubschrauber/ADS-B. Uhr-Rahmen `watch()`, echte Uhr-Bildschirme aus den Wear-StoreShots in `img/uhr/`, nachgebaute in `S` (vib, rueck, buch, kp, radar, sun, dusk). Ablauf je Uhr in `WD` (Wischen `sw`, Tippen `tap`, Brummen `sh`).
- Ton `python3 audio_uhr.py`, dann `bash mux.sh uhra A`, `python3 splice.py out/Hoverpoint-Reel-A.mp4 80 <ziel>` (b 52, c 44, d 36, e 42), danach Musik −6 dB (≈ −20 LUFS wie Werbewelle 18.12.).
- Karussell `uhrpost.html?s=0…8`, `python3 uhrpost.py` (9 Bilder 4:5).
- Apple Watch ist seit Ende Dezember 2026 live: „Hoverpoint für Wear OS und Apple Watch“ schreiben (nicht mehr „folgt“).
- 21.12. abends: drei weitere Reels (f Polarlichter/Kp, g „Ich fliege hier“, h Handy gegen Uhr). Uhr jetzt als echtes Foto: `watchP(id,n,da[,cx,cy,K])` mit Unsplash-Fotos `img/uhr/foto{3,9,0}.jpg` (Unsplash-Lizenz, frei nutzbar; IDs photo-1722153105551-cfea928e80de, photo-1722152845711-be94a0751c8c, photo-1787834964347-33cf5c999ca6). Bildschirm-Ellipse und Drehwinkel je Foto in `FP` (−13°, −20°, −2°). `frame.png`/`genwatch2.py` = gezeichnete Uhr, nicht mehr in Gebrauch.
- 22.12.: Musik neu (Christian: „muss dynamischer sein“) – `audio_uhr.py` baut jetzt einen House-/Future-Pop-Groove (118–128 BPM): Treffer (Crash + Sub) auf jedem Schnitt, Aufbau davor (Snare-Wirbel, Riser, Kick in Vierteln), volle Abschnitte im Wechsel mit kurzen Breakdowns, Sidechain-Pumpen, Ducking unter Brummen/Tipps. Weiche Abschnittswechsel ohne Treffer über `soft` (Chat-Reel). Ablauf danach unverändert (mux, splice, −6 dB).
- 21.12. 20 Uhr: i Business-Kitzrettung, j Business-Einsatz (Uhr 1.3, Branch claude/uhr-business, StoreShots v13_*). Dynamische Uhr-Elemente über Q(id) je Uhr (doppelte IDs behoben).

## Teilbares Reel 25.12.2026 (ab 22.12. nur noch 1 Reel pro Woche)
- `wind.html` (shot.py: `wind`): „Hinflug: 15 s. Rückflug: 75 s.“ – Rückflug gegen den Wind; Auflösung „Gegenwind“ erst ab 18 s (Christian, 25.12.: nicht vorher verraten, Leute am Reel halten) (Rechenbeispiel 12 m/s Drohne, 8 m/s Wind, 300 m), Zeitraffer-Karte, Rechnung, nachgebauter Wetter-Check mit Wind in Flughöhe, drei Tipps, Kommentarfrage. Farbwelt Petrol, Hervorhebung #F5B23E.
- Ton `python3 audio_wind.py`, dann Musik −6 dB: `ffmpeg -i out/wind_n.wav -af volume=-6dB …` (zurück nach out/wind_n.wav), `bash mux.sh wind Rueckflug`.
- Leise Schlussbild-Variante `endcardq`: `cp out/endcard.mp4 out/endcardq.mp4`, `ffmpeg -i out/endcard_n.wav -af volume=-6dB out/endcardq_n.wav`, dann `python3 splice.py out/Hoverpoint-Reel-Rueckflug.mp4 41.5 <ziel>.mp4 endcardq`. Ergebnis 47,5 s, ca. −20 LUFS.

## Business-Reel „Morgen, 9 Uhr. Wer fliegt?“ (29.12.2026)
- `cockpit.html` (shot.py: `cockpit`): Chat, Zettel und Excel fliegen los und werden zu den Karten im Cockpit; danach Lücke, Piloten, Zuteilung, Pilotenhandy, Lücke zu, Frage. Schnitte 5,5 / 13 / 17,5 / 23 / 29 / 36 / 40, Länge 44 s + Schlussbild.
- Bildschirme sind echte Aufnahmen der Business-Demo (`python3 cockpit_aufnahme.py 560`, Ausgabe p_*.png und s_*.png nach `img/cockpit/`). Die Uhr der Aufnahme steht auf Mo 15.03.2027, der Einsatz ist Di 16.03.; für einen Termin nach dem 16.03. neu aufnehmen.
- Ton `bash cockpit_ton.sh` (nach `endcard full` und `audio_shop.py`), dann `bash mux.sh cockpit Cockpit` und `python3 splice.py out/Hoverpoint-Reel-Cockpit.mp4 44 <ziel>.mp4 endcardq`.

## Business-Reel 29.12.2026: „Dach messen ohne Leiter?“ (Entwurf)
- `dach.html` (shot.py: `dach`, three.js): Schätzfrage A/B/C → Rasterflug mit Fotozähler → Punktwolke wird Modell → Draufsicht 102 m² → echte Dachfläche 125 m² → Hoverpoint Business in vier Schritten → Frage. 42,5 s plus Schlussbild.
- Das Haus ist ein eigenes Modell, die Zahlen folgen aus seinen Maßen: Traufe 12,00 m, Sparrenlänge 5,20 m, 35°. Draufsicht 12,00 × 8,52 = 102,2 m², Dach 2 × 62,4 = 124,8 m². Maße oben im Skript ändern, dann stimmen Bild und Schilder; die Überschriften und die Tafel von Hand anpassen.
- Ton neu am 29.12. (Christian: andere Musik; erste Fassung hatte Glockentöne und Flächen, gegen die Vorgabe): `python3 audio_dach.py` baut zwei Fassungen über die ganzen 48,5 s inklusive Schlussbild, `out/dach_A.wav` (House, Melodie) und `out/dach_B.wav` (Tech-House, laufender Bass, ohne Melodie), 120 BPM, −20 LUFS. Bild: `python3 splice.py … 42.5 … endcardq`, auf rund 3,6 Mbit/s verkleinern, dann den Ton ersetzen (`-map 0:v -map 1:a -c:v copy`). **Christian hat am 29.12. Fassung B gewählt.**

## Retro-Reel „Wenn Hoverpoint 1985 erschienen wäre“ (29.12.2026)
- `retro.html` (Canvas plus WebGL-Röhrenfilter), `de.js` (Umriss Deutschland aus world-atlas), Ton `python3 audio_retro.py` (80 BPM, eigene Musik, schon auf −20 LUFS).
- Rendern in zwei Teilen parallel: `python3 shot.py retro full 0 630 _1` und `python3 shot.py retro full 630 1305 _2`, dann mit `out/endcard.mp4` per concat zusammenfügen (Schlussbild-Ton −6 dB), Zielrate ca. 3300 kbit/s.
- `shot.py <seite> full <von> <bis> <Endung>` rendert jetzt auch Teilstücke.

## Jahrzehnte-Reels 1995, 2005, 2015 (29.12.2026)
- `dekaden.html?v=95|05|15` (shot.py: `d95`, `d05`, `d15`), gleicher Ablauf wie `retro.html`. Je Jahrzehnt ein Block `E['95']` usw. mit Hintergründen, Zeichnungen `M`, Logos `L`, Flug-Check `C`, Finale `H`.
- Ton `python3 audio_dek.py` (Eurodance 140, Electro mit Klingelton 120, Tropical House 120), schon auf −20 LUFS.
- 1995 hat Bandrauschen: vor dem Endkodieren `hqdn3d=2:1.5:3:3`, Zielrate 3650 kbit/s, sonst über 25 MB.
- Standbilder aus den Videos mit `scale=in_color_matrix=bt709` ziehen, sonst grünstichig.
- **2025** (`?v=25`, `d25`, Ton `python3 audio_dek.py 25`): Glas-Optik, Chatbot als Flug-Check, am Ende Abstimmung über alle fünf Jahrzehnte (`img/jz/`). Zielrate 3400 kbit/s.

## Zeitreise-Reels 1975, 1965, 1955, 40er und 30er (Hollywood), 1927 (29.12.2026)
- `dekaden.html?v=75|65|55|40|30|27` (shot.py: `d75` usw.). 30er und 40er bewusst als Hollywood-Zeitreise ohne Deutschlandkarte.
- Musik aus Suno („Hoverpoint 1975 Disco“ usw., MP3 unter Downloads auf dem Laptop). `suno_schnitt.py` legt sie auf die Szenenschnitte: Dateien nach `musik/`, braucht librosa und ffmpeg mit rubberband. Das Finale ist das echte Ende des Stücks.
- Filmkorn: vor dem Endkodieren `hqdn3d=1.5:1.2:2.5:2.5`, Zielrate 3650 kbit/s.

## Zeitreise-Reels 1910, 1905, 1895 (29.12.2026)
- `dekaden.html?v=10|05x|1895` (shot.py: `d10`, `d05x`, `d1895`; `05` ist 2005). 1910 statt 1915, damit niemand an den Ersten Weltkrieg denkt.
- Musik selbst erzeugt: `audio_kaiser.py 10|05|1895` (Ragtime-Klavier, Spieluhr-Walzer, Drehorgel-Polka), schreibt `out/dXX_n.wav`.

## Zeitsprung-Reels: Urzeit und Zukunft (30.12.2026)
- `dekaden.html?v=1527|2127|2527|1489|1027|0080|v2560|hoehle|dino|erde` (shot.py: `d` davor, z. B. `ddino`).
- Musik selbst erzeugt: `audio_sprung.py 1527|2127|2527`, `audio_urzeit.py 1489|1027|0080|v2560|hoehle|dino|erde`, schreibt `out/dXX_n.wav`.

## Länder-Reels der 70er und 80er (30.12.2026)
- `dekaden.html?v=us85|gb77|fr85|es85|se75` (shot.py: `d` davor). Umrisse in `laender.js` (Natural Earth, erzeugt mit `laender_umrisse.js`).
- Nur Länder, deren Geozonen in Hoverpoint live sind. Musik: `audio_laender.py us85|gb77|fr85|es85|se75`; danach Bass abgesenkt (`bass=g=-4|-6|-3:f=130` bei us85, gb77, fr85).
