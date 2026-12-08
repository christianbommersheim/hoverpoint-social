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
