# Reel „Kitzrettung“ auf der Grafikkarte

Welt: Foto-Sonnenaufgang mit Bodennebel (Poly Haven `spruit_sunrise`, CC0, Stromleitungen herausgenommen), Gras aus gescannten Vorlagen (Poly Haven, CC0). Kitz, Anna und Traktor aus `werkstatt/kitz3d/meter/`, Drohne aus `drohne-modell/`.

- `film.py probe 0.5,5.9,…` einzelne Sekunden, `film.py alle` ganzer Film, `film.py schnitt` Rohfilm. `LEICHT=1 HIMMEL=4k W=360 SP=16` für kleine Tests ohne Grafikkarte.
- `kitz_film.py` Handlung, Kameras, Kiste, Tablet; `wiese.py` Gras; `licht.py` Welt und Licht; `rechnen.py` Rechnen und Entwickeln; `kitz_waerme.py` Wärmebild (Bilder 248 bis 307, läuft ohne Grafikkarte).
- Auftrag: `render-auftraege/2026-12-31-kitz-12-start.json` als Vorlage, Name `kitz`.
- Gemessen bei SP 112, RAUSCH 0.03: 16 bis 21 s je Bild, Aufbau 30 bis 65 s je Einstellung und Karte. 884 Bilder.
- Texte und Ton: `titel-ton/`.
