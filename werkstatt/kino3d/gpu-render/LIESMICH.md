# Rendern auf der Google-Grafikkarte (Cloud Run Job, NVIDIA L4)
Für alle 3D-Chats mit Blender/Cycles (`bpy`). Projekt `hoverpoint-backend`, Region `europe-west4`, Bucket `gs://hoverpoint-backend-render` (im Container `/daten`).

## Gemessen (31.12.2026)
1080x1920, 192 Strahlen: 1,6 bis 6,9 s je Bild (gleiche Szene wiederholt). Hier ohne Karte: 720x1280 mit 80 Strahlen 2 bis 3,5 Minuten. Bilder von Karte und Prozessor sind praktisch gleich. Ganzer Film mit Bewegung: noch nicht gemessen.

## So nutzt ein Chat den Weg
1. Paket bauen: ZIP mit Pfaden ab `/home/claude` (z. B. `mein-film/…`), nach `gs://hoverpoint-backend-render/pakete/NAME.zip`.
2. Das Image `render-gpu:2` bleibt gleich. Nur diese Variablen je Lauf: `PAKET`, `ORDNER`, `BEFEHL`, `ZIEL=/daten/film-NAME`. Fehlende Python-Pakete oder Vorlagen im `BEFEHL` nachladen (`pip install …`, `/home/claude/ph/hol.py` für Poly Haven).
3. Im eigenen Skript nötig (Vorbild `../reel-uhr/uhr.py` `karte()` und `film.py` `rechne()`):
   - Karte einschalten: OptiX, sonst CUDA; ohne Karte abbrechen.
   - Bilder nach `CLOUD_RUN_TASK_INDEX` und `CLOUD_RUN_TASK_COUNT` aufteilen.
   - Jedes fertige Bild sofort nach `ZIEL` kopieren und vorhandene überspringen.
   - `render.use_persistent_data=True`, dann nur einmal laden.
4. Aufgaben so teilen, dass jede unter 1 Stunde bleibt. Höchstens 3 Karten gleichzeitig (Standardkontingent).
Starten muss Christian (Cloud Shell), Claude hat keinen Zugang zu Google Cloud. Immer den kompletten Befehlsblock geben. Nicht an der `odm-worker`-Einrichtung ändern.

## Was man mit der Zeit anfangen kann
Volle Auflösung statt Hochrechnen, 200 bis 500 Strahlen, 4k- bis 8k-Texturen, echte Grasfelder und Haare, Dunst als Volumen, 16k-Himmel. Speicher der Karte: 24 GB. Schlechte Modelle macht mehr Rechenzeit nicht besser: echte Fotolandschaften, gescannte Vorlagen und keine Gesichter bringen am meisten.
