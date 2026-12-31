# „Kein Signal“ in echten Maßen (31.12.2026)
1 Einheit = 1 m. Pilot 1,79 m, Drohne rund 37 cm Diagonale, Wald bis 35 m, Strecke 150 m.
- `pilot.py` → `kleid.py` → `fertig.py` ergeben `pilot.blend` (Körper MakeHuman, CC0; Griff an der Fernsteuerung per Optimierung, Kleidung mit Stoffsimulation). `drohne.py` ergibt `drohne.blend`, ohne Markenvorbild.
- `signal_m.py`: elf Einstellungen A bis K, `EINST=A python3 signal_m.py film`; Vorschau `./vs.sh A:0.5,3 C:10`. Holt Bausteine aus `signal_kino.py`. Rückspulen (19,7 bis 21,6 s) wird aus fertigen Bildern zusammengesetzt.
- Blickrichtung des Piloten im eigenen Modell: -y. Antennen der Fernsteuerung zeigen von ihm weg.
- Griff nach Fotovorbild: Hände von den unteren Ecken, Daumen lang nach vorn auf die Knüppel, übrige Finger hinter dem Gehäuse. `mess.py` misst den Abstand Daumen zu Knüppel.
