# Film auf der Startseite (hoverpoint.info)

- Plugin „Hoverpoint Film“: setzt das Kinoband `#film` auf der deutschen Startseite (Seite 18) vor `#vergleich` ein. Der Seiteninhalt und Snippet 8 bleiben unverändert.
- Abschalten: WordPress › Plugins › „Hoverpoint Film“ deaktivieren, danach WP Fastest Cache samt Minify leeren.
- Hochladen: `hoverpoint-film.zip` über Plugins › Plugin hochladen. Bei Änderungen `HPFILM_V` und die Version im Kopf hochzählen.
- Videos in `a/`: stumme Schleife (3,2 MB, Handy 1 MB), ganzer Film 1080p (25 MB) und 720p (11 MB, Handy). Der Film lädt erst nach Klick. Bei Datensparmodus oder reduzierter Bewegung bleibt das Standbild.
- Der Film hat deutsche Schrift, deshalb fehlt das Band auf EN, FR und NL. Gebaut in `werkstatt/kino3d/schreibtisch/`.
- Die Videos liegen nur in `hoverpoint-film.zip` (Ordner `a/`), nicht noch einmal einzeln im Repo.
