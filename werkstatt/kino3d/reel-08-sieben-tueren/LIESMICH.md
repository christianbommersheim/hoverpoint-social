# Reel 08 „Sieben Türen“ (Blender, Grafikkarte, Probebilder 01.01.2027)
Schnitte auf 116,2 BPM wie Reel 03 bis 07: 0 / 4,13 / 10,33 / 15,49 / 20,65 / 25,82 / 29,95 s (719 Bilder). Name in der Automatik: `sieben-tueren`.
- `t8.py A,B,C,D,E,F|alle|schnitt`, baut auf `b6.py`, `film6.py` (Reel 06) und `k7.py` (Reel 07, Wiese) auf. `holen.sh` lädt die Vorlagen (Poly Haven, CC0) und zeichnet die Reliefs. Vollständiger Auftrag samt `inhalt`: `render-auftraege/2027-01-01-sieben-tueren-4-start.json`.
- Klein im Chat: `AUS=/tmp/k W=324 SP=14 RS=5 NEU=1 NUR=150 python3 t8.py B`, braucht `/home/claude/tueren`, `klartext`, `runden` als Verweise und `bpy==5.3.1`. `RS` ist die Rasterweite der Reliefs (2 fein, 5 Probe).
- A sieben Türen und Drohne auf dem Landeplatz, B Fahrt an Gleis, Fluss, Turm, Klinik vorbei, C Handy am Briefstapel, dahinter geht unter den Türen Licht an, D Umschläge gleiten unter den Türen durch, E eine Tür öffnet sich zur Stadt, F Drohne wartet.
- Blick nach -y, +x liegt im Bild links. Himmel `grasslands_sunset`, Sonne streift die Türen von links (Azimut 14 Grad).
- Wiederverwendbar: `Tuer` (Kassettentür mit Relief, Klopfer, Licht im Spalt), `relief.py` (sieben eigene Reliefs als Höhenkarten: turm, gleis, fluss, klinik, natur, strom, haus), `portal` (Blick durch die Tür auf ein Bild mit richtiger Verschiebung), `brief`, `matte` (Landeplatz), `stadt.py` (eigene Kleinstadt am Abend, Beispielort, Ergebnis `stadt.jpg`).
- Handybild `schirm08.html` nach der Web-App (`ApplicationDetail.tsx`, `Applications` und `Workflow` in `de.json`, 31.12.2026), Beispieldaten. Dass die Zeilen nacheinander erscheinen, ist nur im Film so.
- Gemessen bei 1080x1920, 128 Strahlen, Rauschgrenze 0,02: A rund 17 (bei 192 Strahlen), B 14, C 15, D 14, E 16, F 25 s je Bild, dazu rund 5 Minuten Anlauf je Aufgabe. Zusammen rund 4 Kartenstunden.
- Ton fehlt noch. Der ganze Film ist noch nicht gerechnet (wartet auf Christians OK).
