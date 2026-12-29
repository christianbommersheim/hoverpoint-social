# Rundflug in 3D (hoverpoint.info/rundflug/)

- `plugin/hoverpoint-rundflug/seite.html`: Texte und Aufbau. `szene.js`: Drohne, Landschaft und Kamerafahrt (Array `BUCH`).
- Alles liegt auf dem eigenen Server: three.js 0.160.0 (MIT) und Schriften (OFL) unter `a/`. Keine fremden Server einbinden.
- Hochladen: `hoverpoint-rundflug.zip` über WordPress › Plugins › Plugin hochladen. Bei Änderungen an `szene.js` das `?v=` in `seite.html` hochzählen.
- **Vorschau:** Solange `HPRF_VORSCHAU` in der PHP-Datei `true` ist, bleibt die Seite für Suchmaschinen gesperrt. Zum Start auf `false`.
- Preise und Länderzahl stehen fest in `seite.html` und `szene.js`, bei Änderungen nachziehen.
