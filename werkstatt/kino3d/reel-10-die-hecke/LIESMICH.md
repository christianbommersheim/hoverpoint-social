# Reel 10 „Die Hecke“ (Blender, Grafikkarte, Probebilder 01.01.2027)
Schnitte auf 116,2 BPM wie Reel 03 bis 09 (719 Bilder). Name in der Automatik: `die-hecke`.
- `h10.py A,B,C,D,E,F|alle|schnitt`, baut auf `b6.py`, `film6.py` (Reel 06), `k7.py` (07), `t8.py`, `stadt.py` (08), `n9.py`, `ort.py`, `springer.py` (09) auf. `holen.sh` lädt die Vorlagen (Poly Haven, CC0).
- Klein im Chat: `HD=1k WALD=2500 W=324 SP=16 NEU=1 AUS=/tmp/k NUR=70 python3 h10.py A`, braucht `/home/claude/hecke`, `nacht`, `tueren`, `klartext`, `runden` als Verweise und `bpy==5.3.1`.
- A Drohne vor der Hecke, B Kamera steigt allein darüber, Grenze leuchtet auf, C Drohne dreht ab und landet, D Handy mit Einverständniserklärung, E Nachbar öffnet die Tür, F beide am Zaun, Drohne über dem Garten.
- Wiederverwendbar (`garten.py`): `hecke` (Hainbuche, einzelne Blätter), `pool`, `liege`, `schirm`, `haus` (Gartenseite), `zaun`, `haustuer` (Milchglas, Flur, Klingel), `grenze` (Licht über der Hecke), `tex` (Poly-Haven-Oberfläche). In `h10.py`: `nachbar` (zweite Person), `klemmbrett`.
- Handybild `schirm10.html` und Papier `blatt.html` nach der Web-App (`OwnerConsentSheet.tsx`, `Permits.ownerConsent` in `de.json`, 01.01.2027), Beispieldaten, auf dem Handy gekürzt. Die Vorlage ist in App und Web-App Pro.
- Regel geprüft am 01.01.2027: § 21h Abs. 3 Nr. 7 LuftVO (gesetze-im-internet.de).
- Gemessen bei 1080x1920, 128 Strahlen: B 24 bis 28, C 29, D 25, E 12 bis 17, F 24 bis 32 s je Bild, das erste Bild je Aufgabe rund 4 Minuten (Anlauf). Hochgerechnet für den ganzen Film rund 6 Kartenstunden, gut 2 Stunden Wartezeit mit 3 Karten.
- Offen vor dem Film: Christians OK, Schnittstellen und Bewegung prüfen (Anfang und Ende jeder Szene), danach Ton.
- Film gestartet am 01.01.2027, 21:42 Uhr (9 Aufgaben). Danach: `h10.py schnitt` über die Automatik, Titel `titel.py ORDNER full`, Ton `ton.py Weitblick.mp3`, Zusammenbau `../reel-06-zehntausend-runden/film.sh` mit `../end-screen/End-Screen-3D.mp4`.
