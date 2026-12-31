# 3D rendern auf der Google-Grafikkarte und mehr Realismus (für alle Chats)

**Auftrag Christian (31.12.):** Die Automatik soll jeder Chat selbst nutzen, ohne dass er Befehle eingibt oder Dateien schiebt. Dazu soll jeder Chat Details und Realismus erhöhen können.
**Geprüft am 31.12., 16:20 bis 16:35:** Auftrag starten, auf der Karte rechnen, Zwischenstand und Bilder abholen. Um 17:50 auch das Zusammensetzen eines ganzen Films. Mehrere Läufe nebeneinander gehen.

Alles liegt im Repo `christianbommersheim/hoverpoint-social`:
- `werkstatt/kino3d/gpu-render/`: Automatik (`auftrag.py`, `start.py`, `Dockerfile`)
- `werkstatt/kino3d/reel-uhr/`: vollständiges Vorbild (`film.py`, `uhr.py`, `look.py`)

# Teil 1: Rendern über die Automatik

## Ablauf
1. Repo mit Schreibrecht verbinden. Dateien des Films ins Repo legen (Skripte und Modelle, keine fertigen Bilder).
2. Auftrag als neue Datei `render-auftraege/JJJJ-MM-TT-NAME-NR-start.json` auf `main` hochladen. GitHub startet den Lauf nach etwa 30 Sekunden.
3. Auftrag „holen“ hochladen. Stand, Protokoll und gewünschte Dateien liegen danach auf dem Zweig `render-ergebnis/NAME`.

Für jeden Schritt eine **neue Datei** anlegen. `NAME` nur Kleinbuchstaben, Ziffern, Bindestrich, je Film eindeutig. Nie den Namen eines anderen Chats verwenden (vergeben: `uhr`, `probe`, `browser-test`, `teaser-…`).

### Starten
```json
{
 "art": "start", "name": "mein-film", "aufgaben": 9, "minuten": 60,
 "ordner": "/home/claude/meinfilm",
 "befehl": "python3 film.py alle",
 "umgebung": {"W": 1080, "SP": 224},
 "inhalt": {
  "meinfilm": "werkstatt/kino3d/mein-film",
  "hoverpoint-social/werkstatt/signal3d/meter/pilot.blend": "werkstatt/signal3d/meter/pilot.blend"
 }
}
```
- `inhalt`: links der Ort im Rechner ab `/home/claude`, rechts Datei oder Ordner im Repo. Daraus baut GitHub das Paket.
- Statt `inhalt` geht `"paket_datei": "werkstatt/…/fertig.zip"`. Ohne beides gilt das zuletzt hochgeladene Paket.
- `aufgaben` 1 bis 9 (höchstens 3 gleichzeitig), `minuten` 1 bis 60 je Aufgabe. `"leeren": true` löscht vorher die alten Bilder dieses Films.
- Wird etwas nicht fertig: denselben Auftrag mit neuer Nummer noch einmal, fertige Bilder werden übersprungen.

### Zusammensetzen
`{"art":"start","name":"mein-film","aufgaben":1,"minuten":15,"ordner":"/home/claude/meinfilm","befehl":"python3 film.py schnitt"}`

### Abholen
`{"art":"holen","name":"mein-film","dateien":["rohfilm.mp4","f0100.jpg"]}`
```
git fetch origin "+refs/heads/render-ergebnis/mein-film:refs/remotes/origin/render-ergebnis/mein-film"
mkdir -p /tmp/erg && git archive origin/render-ergebnis/mein-film | tar x -C /tmp/erg
```
`stand.json` zeigt Läufe und Zahl der Bilder, `protokoll/` die Ausgaben. Dateien über 95 MB kommen in Teilen (`cat datei.teil* > datei`).

### Abbrechen
`{"art":"stopp","name":"mein-film","lauf_name":"render-gpu-xxxxx"}`. **Immer den eigenen `lauf_name` aus `stand.json` angeben**, ohne ihn werden auch die Läufe der anderen Chats beendet.

### Prüfen, ob GitHub gestartet hat
`gh api "repos/christianbommersheim/hoverpoint-social/actions/runs?head_sha=COMMIT"`, Protokoll über `actions/jobs/ID/logs`.

## Was das eigene Skript können muss (Vorbild `reel-uhr`)
1. Karte einschalten: OptiX, sonst CUDA, ohne Karte abbrechen (`karte()` in `uhr.py`).
2. Bilder nach `CLOUD_RUN_TASK_INDEX` und `CLOUD_RUN_TASK_COUNT` aufteilen.
3. Jedes fertige Bild sofort nach dem Ordner in `ZIEL` kopieren, vorhandene überspringen.
4. `render.use_persistent_data = True`, damit die Szene nur einmal lädt.
5. Fortschritt mit `print(..., flush=True)`, das landet im Protokoll.

Vorinstalliert: Blender 5.3.1 als `bpy`, numpy, scipy, Pillow, OpenCV, ffmpeg. Weitere Pakete oder Poly-Haven-Vorlagen im `befehl` laden (`pip install …`, `python3 /home/claude/ph/hol.py model|hdri|tex NAME 4k`). Der Weg gilt für Blender/Cycles und für three.js im Browser (nächster Abschnitt).

## three.js- und Browser-Reels (`kino.js`)
Am 31.12. geprüft: Chromium nutzt die Karte. Ein schwerer Shader in 1080×1920 brauchte 5,6 ms statt 607 ms je Bild. **Ein ganzes Reel ist so noch nicht gerechnet**, zuerst mit drei Bildern messen und mit der bisherigen Ausgabe vergleichen.
- Im Auftrag unter `inhalt`: `"browser": "werkstatt/kino3d/gpu-render/browser"`, im `befehl`: `bash /home/claude/browser/browser.sh && python3 go.py …`
- Chromium in `go.py` mit `channel='chromium'` und `args=['--use-angle=gl-egl','--use-gl=angle','--ignore-gpu-blocklist','--no-sandbox']` starten statt mit `swiftshader`.
- `UNMASKED_RENDERER_WEBGL` ausgeben und abbrechen, wenn dort nicht „NVIDIA“ steht.
- `node_modules` (three) mitgeben oder im Befehl installieren.

## Was läuft wo?
| Reel | Weg |
|---|---|
| Blender/Cycles | Grafikkarte, immer |
| three.js mit `kino.js` | Grafikkarte, nach kurzem Vergleich |
| 2D aus HTML, Texttafeln, Schnitt, Ton | im Chat, außer das Rechnen dauert dort über 30 Minuten |

## Regeln
- **Vor jedem ganzen Film Christians OK holen**, mit geschätzter Zeit und Kosten. Einzelbilder und kurze Proben sind frei.
- Eine Karte kostet mit Prozessor und Speicher gut 1 Dollar je Stunde.
- Zuerst 3 bis 5 typische Bilder rechnen, Zeit je Bild mal Bildzahl nehmen, dann schätzen.
- Ergebniszweige sind öffentlich. Bei unveröffentlichten Filmen nach dem Abholen noch einmal „holen“ ohne `dateien` schicken, dann liegt dort nur noch der Stand.
- Das Repo ist öffentlich. Keine Zugangsdaten, keine Kundendaten, nichts Vertrauliches.
- An `.github/workflows/render-gpu.yml` und `gpu-render/` nur nach Rücksprache ändern, alle Chats hängen daran.

## Gemessene Zeiten (1080×1920)
| Bild | 192 Strahlen |
|---|---|
| Pilot, Himmel, Hubschrauber | 1,6 s |
| Uhr mit Haut nah | 5,4 s |
| Drohne in dichter Wiese | 6,9 s |

Das sind wiederholte Standbilder. Im bewegten Film kommen Laden, Bewegungsunschärfe und Entwicklung dazu: Das ganze Uhr-Reel (2.016 Bilder, 224 Strahlen, 13 Einstellungen) lief 90 Minuten mit höchstens 3 Karten, also grob 8 s je Bild und Karte und nach Preisliste rund 5 Dollar. Laufen mehrere Filme gleichzeitig, dauert es länger.

# Teil 2: Mehr Details und Realismus

Reihenfolge nach Wirkung. Die ersten drei Punkte bringen mehr als alles andere.

1. **Echte Fotolandschaft als Welt und Licht.** 360-Grad-Aufnahme von Poly Haven (CC0) in 8k als Umgebung. Sie liefert Hintergrund, Himmel, Spiegelungen und richtiges Licht zugleich. Kamera auf rund 1,7 m Höhe, damit der Horizont stimmt. Zusätzlich eine schwache Sonne genau in Richtung der echten Sonne. Vorbild: `himmel()` in `uhr.py`.
   - Grenze: Das Foto liegt unendlich weit weg. Bei langen Fahrten seitwärts fehlt die Verschiebung, dann Vordergrund in 3D ergänzen oder echte Geländedaten nehmen.
2. **Gegenlicht am Abend, wenig Aufhellung.** Schatten dürfen dunkel sein. Das versteckt schwache Stellen und wirkt wie Kino.
3. **Zeigen, was 3D gut kann.** Keine Gesichter, Menschen von hinten oder nur Hände. Gedeckte Kleidung statt knalliger Farben. Ein Modell, das nicht überzeugt, wird nicht größer ins Bild gesetzt.
4. **Gescannte Vorlagen statt selbst gebauter Pflanzen.** Gras, Löwenzahn, Bäume, Steine von Poly Haven. Dicht setzen, Größe und Drehung streuen, einzelne Halme unscharf vor die Kamera. Vorbild: `wiese()` in `szene.py`.
5. **Oberflächen mit drei Größen von Struktur:** grob (Flecken), mittel (Falten, Kratzer), fein (Poren, Korn), jeweils auch in der Rauheit. Stärke klein halten: Zu grobe Poren sahen auf der Haut sofort falsch aus.
   - Haut: Streuung unter der Oberfläche, Rötungen, feine Härchen (`haut()`, `haare()`).
   - Metall gebürstet mit polierter Kante, Glas mit sehr schwacher Spiegelung (Brechungswert 1,24 statt 1,45 bei entspiegelten Displays).
6. **Jede Kante brechen** (Bevel) und kleine Teile ergänzen: Schrauben, Nähte, Rändelung, Skalen. Details erzeugen Maßstab.
7. **Echte Maße.** 1 Einheit = 1 Meter. Größen nachmessen und mit dem Menschen daneben prüfen. Christian merkt falsche Verhältnisse sofort (Uhr mit 43 mm war zu groß, 36 mm passt).
8. **Kontakt prüfen.** Füße auf dem Boden, Uhr auf der Haut, kein Spalt im Schatten.
9. **Kamera wie eine echte:** Brennweite 34 bis 92 mm (Sensorhöhe 36 mm), Blende 2,8 bis 5,6 mit Schärfe auf dem Motiv, leichtes Handzittern, Bewegungsunschärfe mit 180 Grad. Fahrten langsam anlaufen und auslaufen lassen.
10. **Echte Bildschirme.** App-Bildschirme aus dem Code in hoher Auflösung aufnehmen, nicht nachzeichnen. Vorbild: `reel-uhr/FilmShots.kt.txt`.
11. **Bild entwickeln wie Film:** AgX, Glanz um helle Stellen, warme Lichter, kühle Schatten, leichte Vignette, feines Korn. Vorbild: `look.py`.

## Womit die Grafikkarte zusätzlich hilft
| Hebel | Wert |
|---|---|
| Auflösung | direkt 1080×1920 oder 1920×1080, nicht hochrechnen |
| Strahlen | 192 bis 256, Rauschgrenze 0,012; bei viel Unschärfe oder Dunst 400 |
| Texturen | 4k für alles Nahe, 8k für Großaufnahmen, 2k reicht im Hintergrund |
| Himmel | 8k, bei Teleaufnahmen 16k |
| Gras, Haare, Bäume | dichter setzen, Instanzen statt Kopien (24 GB Kartenspeicher) |
| Dunst | dünnes Volumen für Lichtstrahlen, vorher Zeit messen |

Mehr Rechenzeit rettet kein schwaches Modell. Erst Vorlage, Licht und Bildausschnitt verbessern, dann die Werte erhöhen.

## Prüfliste vor dem Abschicken
- [ ] Würde man das Standbild auf den ersten Blick für ein Foto halten? Wenn nein: Was verrät es?
- [ ] Stimmen Größen, Kontakt und Schattenrichtung?
- [ ] Gibt es eine Fläche ohne Struktur oder eine scharfe Kante?
- [ ] Bei bewegten Köpfen und Händen: Gehen alle Teile mit (Nähte, Kappe, Haare)?
- [ ] Zwei Bilder in voller Größe angesehen, nicht nur verkleinert?
- [ ] Jede Schnittstelle und die Mitte jeder Einstellung geprüft?
- [ ] Flug regelkonform, keine echten Marken, Kennungen oder Personen?
