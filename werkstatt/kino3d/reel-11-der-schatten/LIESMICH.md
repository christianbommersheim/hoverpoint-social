# Reel 11 „Der Schatten“ (Blender, Grafikkarte, Probebilder 02.01.2027)
Schnitte auf 116,2 BPM wie Reel 03 bis 10 (719 Bilder). Name in der Automatik: `der-schatten`.
- `s11.py A,B,C,D,E,F|alle|schnitt`, baut auf `gehen.py`, `h10.py`, `garten.py` (Reel 10), `n9.py`, `ort.py` (09), `t8.py`, `stadt.py` (08), `k7.py` (07), `b6.py`, `film6.py` (06) auf. `holen.sh` lädt die Vorlagen (Poly Haven, CC0). Vollständiger Auftrag: `render-auftraege/2027-01-02-der-schatten-1-start.json`.
- Klein im Chat: `HD=1k WALD=2500 W=324 SP=16 NEU=1 AUS=/tmp/k NUR=80 python3 s11.py A`, braucht `/home/claude/schatten`, `hecke`, `nacht`, `tueren`, `klartext`, `runden` als Verweise und `bpy==5.3.1`.
- A Schatten fällt auf den Landeplatz, B Stiefel bleiben stehen, C beide schauen zu, die Drohne landet, D vier Unterlagen legen sich auf den Tisch, E Handy erzeugt den Nachweis-QR, danach gibt der Schatten das Licht frei, F der Prüfer geht und hebt die Hand.
- Wiederverwendbar (`gehen.py`): `Pruefer`, zweite Person mit Skelett. `setz(Start, Richtung, Weg, Gesamtweg, Bild, Gruß, Winken)` lässt sie ohne rutschende Füße gehen, stehen bleiben und grüßen. Dunkle Kleidung ohne Abzeichen, schwarze Stiefel. Gesamtweg so wählen, dass er ein Vielfaches von 0,60 m plus 0,2 ist, dann stehen beide Füße fast nebeneinander.
- Wiederverwendbar (`s11.py`): `feldweg`, `karte_` (Karte oder graviertes Schild), `bogen` (gefaltetes Papier).
- `ort.welt` legt zwei Sonnen an. Bei nur einer Tageszeit scheint die zweite senkrecht von oben und macht lange Schatten unsichtbar, deshalb schaltet `platz()` sie ab.
- Alte Gewichte in `pilot.blend` müssen vor dem eigenen Skelett gelöscht werden (`leer()`).
- Handybild `schirm11.html` nach der App (`proof_share_screen.dart`, `proof_share_qr_screen.dart`, `proofshare_de.i18n.json`, 01.01.2027), Beispieldaten, gekürzt. Der QR-Code führt auf https://hoverpoint.info. Die Funktion ist kostenlos.
- Unterlagen `papiere.html` sind frei erfundene Muster ohne amtliche Gestaltung.
- Gemessen bei 1080x1920, 128 Strahlen: A 27, B 19 bis 24, C 25, D 23, E 19 bis 25, F 25 s je Bild.
- Anatomie (Hinweis Christian, 02.01.2027: winkender Arm sah falsch aus): Die Gewichte an Achsel und Ellbogen werden auf dem Stoffnetz glatt berechnet (`harmonisch`), der Ellbogen beugt nur in seinem Scharnier, die Hand hat einen eigenen Knochen. `ruecken_glatt` lässt die Jacke hinten glatt fallen. Bei neuen Posen zuerst die Figur groß aus drei Richtungen ansehen, nicht nur im fertigen Bildausschnitt.
- Film gerechnet am 02.01.2027: 719 Bilder, 9 Aufgaben, 88 Minuten, höchstens 3 Karten (also höchstens 4,4 Kartenstunden). Kein Flackern gefunden. Zusammenbau: `s11.py schnitt`, `titel.py ORDNER full`, `ton.py Weitblick.mp3`, `../reel-06-zehntausend-runden/film.sh` mit `../end-screen/End-Screen-3D.mp4`.
