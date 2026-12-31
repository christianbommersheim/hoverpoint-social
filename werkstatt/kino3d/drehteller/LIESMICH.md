# Teaser „Drehteller“ (31.12.2026)
30 s, 1920×1080 mit Kinobalken (2,39:1), 24 Bilder/s, Musik „Hoverpoint 2027 B Weitblick“, keine Stimme. Gedacht als Einstieg für Präsentationen. Vorbild für Tempo und Übergänge: Rückblick-Reel von keanu.visuals (eigene Idee, eigene Bilder).

**Der Trick:** Die Miniatur auf dem Tisch und die Welt im Inneren benutzen dieselben Höhenfunktionen, Bäume und Bauten (`film.py`: h0/h1/h2, bau0/1/2). `lage(t)` liefert einen einzigen Kameraweg, dessen Abstand logarithmisch schrumpft. Im Umschaltbereich (`anteil(t)`) werden beide Fassungen gerechnet und überblendet, darüber liegt die Wolkenschicht aus `schnitt.py`.

1. Einmalig: `python3 -m venv --system-site-packages /home/claude/bv` und dort `pip install bpy opencv-python-headless` (Blender 5.3, läuft ohne Grafikkarte).
2. `python3 tafeln.py` (Matte und Leuchttafeln). `karte.png` ist ein echter Bildschirm von web.hoverpoint.info/geozonen (31.12.2026).
3. Probe: `./kontakt.sh 640 12 ORDNER 55,130,300,430,590`. Film: `./alles.sh ORDNER` (rund 4 Stunden auf 2 Kernen, vorhandene Bilder werden übersprungen).
4. `schnitt.py ORDNER AUSGABE 0:720` (Titel, Wolken, Korn, End-Bild; Schriften `fett.ttf`/`mittel.ttf` aus @fontsource-variable/archivo erzeugen), dann `ton.py MUSIK.mp3` und ffmpeg.
5. 15-Sekunden-Fassung aus denselben Bildern: `python3 kurz.py SCHNITTORDNER MUSIK.mp3 AUSGABE.mp4`, danach auf unter 25 MB bringen.

Zeitachse in Schlägen (116,2 BPM): Sturz bei 6/17/29, heraus bei 13/25/41, Handy ab 42,8, End-Bild ab 48,5. Die Drohne bleibt an Flughafen und Küste nachweislich außerhalb der Zone.

**Flug durch das Objektiv** (Wunsch Christian, 31.12., 01:12): Bei Schlag 28 schnellt die Drohne herum, die Kamera fliegt in ihre Linse. `linse.py` rechnet das Innere mit durchsichtigem Hintergrund, `objektiv()` in `schnitt.py` setzt die Innenwelt ins Sensorfenster, das mitwächst, bis es das Bild füllt (Schlag 30 bis 33). Lässt sich mit jeder Szene als Ziel wiederverwenden.

## Fassung mit App (31.12., gültige Richtung)
Christian zu den ersten Fassungen: „noch so nichtssagend, da muss auch die App gezeigt werden“. Seitdem: Jede Welt stellt eine Frage, Hoverpoint antwortet auf dem Handy.
1. `REIN=1 schnitt.py BILD REIN 0:545` (Bilder ohne Titel).
2. `./handy_alles.sh HANDY` rechnet die vier App-Momente (`handy.py`, durchsichtiger Hintergrund, rund 80 Minuten). Bildschirme liegen in `app/`; neue Aufnahmen gleicher Größe (1280×2856) einfach ersetzen, dann Ausschnitte in `KA` prüfen.
3. `appfilm.py REIN HANDY FERTIG MUSIK.mp3 AUSGABE.mp4` baut Halt, Unschärfe, Texte, Ton und End-Bild. `ton.py` muss vorher gelaufen sein.

## Action-Fassung, 61 s (31.12.)
Christian: „Mehr Landschaft, mehr Action, mehr 3D“. Zwei neue Szenen auf vorhandenen Welten, eigene Zeitachse ab 0, eingeschaltet über `SZENE`:
- `SZENE=jagd` (Welt 2): Verfolgungsflug durch den Bergwald, über den Grat, Sturzflug, Steigflug. Bilder 0 bis 48 sind der Auftakt, 48 bis 179 der Höhepunkt.
- `SZENE=sturm` (Welt 1): bewegter Seegang, Böen bei 2,15 und 4,6 s, Blitze, drehendes Leuchtfeuer. Regen und Wolkenfetzen kommen erst in `szenen_schnitt.py` dazu. Die Drohne steigt aus der Gischt bis weit über Leuchtturm und Zone, bevor „Und der Wind da oben?“ erscheint (Christian, 31.12.: Text und Flughöhe müssen zusammenpassen).
- Weg je Szene: Punktliste `PK` in `film.py` (x, y, Höhe über Grund). Neue Actionszene = neue Punktliste.
1. `./szenen.sh BILD2` (330 Bilder, 960 px, 10 Samples, rund 20 bis 25 s je Bild, gut 2 Stunden).
2. `szenen_schnitt.py BILD2 REIN2 sturm 0:150` und `… jagd 0:180`. `REIN2` muss `rein2` heißen und neben `REIN` liegen.
3. `appfilm.py` wie oben, baut jetzt diese Fassung. Die 49-s-Fassung steht im Stand b8f9d72. `/tmp/af` vorher leeren.
Blitze: höchstens zwei Aufhellungen je Sekunde, so lassen (Lichtempfindlichkeit, Präsentationen).
