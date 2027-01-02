# Reel 12 „Die Sanduhr“ (Blender, Grafikkarte, Probebilder 02.01.2027)
Schnitte auf 116,2 BPM wie Reel 03 bis 11 (719 Bilder). Name in der Automatik: `die-sanduhr`.
- `s12.py A,B,C,D,E,F|alle|schnitt`, baut nur auf `b6.py`, `film6.py`, `look.py` (Reel 06) auf. `holen.sh` lädt die Vorlagen (Poly Haven, CC0) und `scikit-image`. Vollständiger Auftrag: `render-auftraege/2027-01-02-die-sanduhr-5-start.json`.
- Klein im Chat: `HD=2k AUFL=1k bash holen.sh`, dann `W=270 SP=16 NEU=1 AUS=/tmp/k NUR=50 python3 s12.py A`, braucht `/home/claude/sanduhr` und `runden` als Verweise und `bpy==5.3.1`.
- A Drohne in der Sanduhr, B drei Kärtchen versinken, C der Sand geht aus, D Handy erinnert, Frist wird abgehakt, E die Sanduhr dreht sich, die Drohne schwebt darin waagerecht, F der Deckel ist offen, sie steigt heraus.
- Wiederverwendbar: `halle` (altes Saal-Foto, der Boden wird daraus auf eine echte Fläche projiziert und nimmt Schatten an), `uhr`, `Sandbett` (ruhender Sand), `Sandfluss` (bewegter Sand, Menge bleibt erhalten), `Strahl` (Rieseln mit Spritzern), `Koerner`, `haube` (Sand bleibt auf Gegenständen liegen), `karte12`.
- Der Dunst-Quader darf nicht genau auf dem Boden liegen: Auf der Karte gab das Streifen im Parkett (im Chat nicht zu sehen).
- Abstand der Drohne zum Glas beim Drehen gerechnet: mindestens 2,3 cm. Bei Änderungen an `sd()` oder der Drehung neu prüfen.
- Handybild `schirm12.html` nach der App (`deadlines_tab.dart`, `permits_de.i18n.json`, Push-Wortlaut `functions/main.py`, 02.01.2027), Beispieldaten, gekürzt (Karte „Nachweis-QR“ und PDF-Knopf fehlen). Gezeigt wird Dienstag, 25. Mai. Bei anderem Termin Bilder neu aufnehmen und Szene D neu rechnen.
- Kärtchen `papiere.html`: erfundene Muster. „Gültig bis“ steht darauf, das Datum liegt im Sand.
- Gemessen bei 1080x1920, 160 Strahlen: A 27, B 20, C 36, D 28, E 24, F 20 s je Bild.
