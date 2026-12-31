# Reel „Kitzrettung“ auf der Grafikkarte

Welt: Foto-Sonnenaufgang mit Bodennebel (Poly Haven `spruit_sunrise`, CC0, Stromleitungen herausgenommen), Gras aus gescannten Vorlagen (Poly Haven, CC0). Kitz, Anna und Traktor aus `werkstatt/kitz3d/meter/`, Drohne aus `drohne-modell/`.

- `film.py probe 0.5,5.9,…` einzelne Sekunden, `film.py alle` ganzer Film, `film.py schnitt` Rohfilm. `LEICHT=1 HIMMEL=4k W=360 SP=16` für kleine Tests ohne Grafikkarte.
- `kitz_film.py` Handlung, Kameras, Kiste, Tablet; `wiese.py` Gras; `licht.py` Welt und Licht; `rechnen.py` Rechnen und Entwickeln; `kitz_waerme.py` Wärmebild (Bilder 248 bis 307, läuft ohne Grafikkarte).
- Auftrag: `render-auftraege/2026-12-31-kitz-12-start.json` als Vorlage, Name `kitz`.
- Gemessen bei SP 112, RAUSCH 0.03: 16 bis 21 s je Bild, Aufbau 30 bis 65 s je Einstellung und Karte. 884 Bilder.
- Texte und Ton: `titel-ton/`.

## Ganzer Film (31.12.2026)
- Auftrag 19, 8 Aufgaben: Start 19:14, Ende gegen 21:10. Jede Karte bekommt zusammenhängende Bilder, dadurch nur zwei bis drei Aufbauten je Karte.
- `film.py schnitt` macht `roh1.mp4` (Bilder 1 bis 247) und `roh2.mp4` (308 bis 944). Lokal in JPG zerlegen, Wärmebilder 248 bis 307 dazulegen, dann `titel-ton/fertig24.sh`.
- `hilfe/ab.sh` schickt einen Auftrag, `hilfe/hol.sh` holt Dateien ab.
- Himmel: `himmel_putzen()` nimmt Leitungen und Masten heraus. Die Sonnenscheibe muss unverändert bleiben, sonst verliert die Wiese ihr goldenes Licht.
- Überschriften auf hellem Himmel: Verlauf mit `mix-blend-mode:multiply` in dunklem Blau.
