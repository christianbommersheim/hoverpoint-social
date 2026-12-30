# 3D-Reel „Kein Signal“ (Rückkehrhöhe), gerendert am 30.12.2026
- `signal_kino.py`: Fassung nach `werkstatt/kino3d/BAUPLAN.md` (Blender/Cycles, 24 Bilder/s, gibt lineare EXR aus). `signal3d.py` ist die alte Fassung.
- `entwickeln/entw.py`: schickt die EXR durch `werkstatt/kino3d/filmbild/kino.js` (Farblook, Lichtschein, Korn) und vergrößert auf 1080x1920. `nm` = Verweis auf node_modules mit three.
- Vorschau: `P=34 N=8 Q=FAST PF=FAST python3 signal_kino.py prev 0.5,15` und `P=34 python3 entwickeln/entw.py 0.5,15`.
- Fragekarte: echte Komponente `TaskQuestion` der Web-App, Aufgabe `signal` im Probeflug (35 m Wald, 20/60/130 m), aufgenommen mit `sig2.py`.
- Musik: „Hoverpoint 2027 C Spannung“ ab 18,51 s (`signal3d_ton.py`), Datei liegt nicht im Repo.
- Film: `N=4 Q=FAST PF=ACCURATE python3 signal_kino.py render 1 975` (2 Kerne, rund 5 Stunden, setzt fort), dann `entwickeln/alle.py outsk outsk_j` (in Paketen zu 60, sonst werden Bilder schwarz), `fertig24.sh signal3d_k signal3d <Ziel>.mp4`.
- Gelernt: Dunst im Material braucht `emission_sampling='NONE'`, sonst gilt jeder Grashalm als Lampe (25 s Leerlauf je Bild). Gras und fernen Wald mit `buendeln()` zusammenfassen.
