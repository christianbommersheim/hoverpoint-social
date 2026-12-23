# Instagram-Wochen-Karussell

Seit 23.12.2026 erscheinen die Du-und-Du-Bilder auf Instagram nicht mehr täglich einzeln, sondern einmal pro Woche als Karussell (Entscheidung Christian). Facebook und TikTok bleiben täglich.

1. `woche.json` nach dem Muster von `2026-12-28.json` schreiben: Titel als Aufhänger, den auch jemand versteht, der Hoverpoint nicht kennt; höchstens 8 Bilder, das für Einsteiger stärkste zuerst; Schlussbild mit einem Grund zum Weiterschicken. Zeilenumbruch mit `\n`.
2. `python3 karussell.py woche.json ../../posts/<Datum>-karussell`
3. Alle Bilder ansehen, dann committen und in Metricool als Instagram-POST mit allen Bildern in der Reihenfolge einplanen (nur `instagram`).
