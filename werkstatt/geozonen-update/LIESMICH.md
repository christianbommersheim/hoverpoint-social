# Bild „Geozonen-Update“ (4:5, 1080×1350)

Karte Europa + Welt: Länder mit amtlichen Geozonen (Türkis) und angefragte Länder (Gelb).

1. Ordner an einen Arbeitsplatz außerhalb des Repos kopieren, `npm install`, `logo1.png` aus `werkstatt/teilbare-reels/img/` danebenlegen.
2. In `build.mjs` die Listen `LIVE` und `REQ` (ISO-3166 numerisch, Kosovo über den Namen) sowie Zahlen, Datum und Regionenzeilen im HTML anpassen. Das Skript bricht ab, wenn die Anzahl nicht zu den Prüfzahlen passt (Stand 18.12.: 24/38) – die Prüfzahlen dort mitziehen.
3. `node build.mjs`, dann `python3 shot.py <ziel.jpg>` (Playwright/Chromium). Bild ansehen.

Live-Länder werden nur in und um Europa eingefärbt (keine Überseegebiete, kein Spitzbergen). Kartendaten: Natural Earth 1:50 Mio. (world-atlas).
