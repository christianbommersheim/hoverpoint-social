# 3D-Reel „Kein Signal“ (Rückkehrhöhe), Stand 30.12.2026: Vergleichsbilder, noch nicht gerendert
- `signal_kino.py`: Fassung nach `werkstatt/kino3d/BAUPLAN.md` (Blender/Cycles, 24 Bilder/s, gibt lineare EXR aus). `signal3d.py` ist die alte Fassung.
- `entwickeln/entw.py`: schickt die EXR durch `werkstatt/kino3d/filmbild/kino.js` (Farblook, Lichtschein, Korn) und vergrößert auf 1080x1920. `nm` = Verweis auf node_modules mit three.
- Vorschau: `P=34 N=8 Q=FAST PF=FAST python3 signal_kino.py prev 0.5,15` und `P=34 python3 entwickeln/entw.py 0.5,15`.
- Fragekarte: echte Komponente `TaskQuestion` der Web-App, Aufgabe `signal` im Probeflug (35 m Wald, 20/60/130 m), aufgenommen mit `sig2.py`.
- Musik: „Hoverpoint 2027 C Spannung“ ab 18,51 s (`signal3d_ton.py`), Datei liegt nicht im Repo.
