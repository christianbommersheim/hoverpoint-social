#!/usr/bin/env python3
"""Instagram-Wochen-Karussell aus den Du-und-Du-Bildern einer Woche.

Aufruf:  python3 karussell.py woche.json <Ausgabeordner>
woche.json: {"titel": "...", "zeile": "...", "pose": "winkt",
             "schluss": "...", "bilder": ["../../posts/<Datum>/post139_....jpg", ...]}
Ergebnis: karussell_01.jpg (Titelbild), die Wochenbilder, letztes Bild = Frage + Folgen.
Braucht: playwright (Chromium), Poppins und Inter Black als Systemschrift.
"""
import base64, html, json, pathlib, shutil, sys
from playwright.sync_api import sync_playwright

HIER = pathlib.Path(__file__).resolve().parent
IMG = HIER.parent / "teilbare-reels" / "img"
b64 = lambda p: "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()

CSS = """*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;overflow:hidden;color:#fff;position:relative;
font-family:Poppins,'Noto Color Emoji';background:radial-gradient(circle at 76% 82%,#28495f 0 26%,#22425a 26.1% 38%,#1c364c 38.1% 52%,#13263a 72%,#0f1d2f 100%)}
.b{position:absolute;left:96px;border:3px solid #34d399;border-radius:40px;background:#0d1a2a;padding:16px 34px;font-weight:700;font-size:25px;letter-spacing:.05em}
h1{position:absolute;left:96px;right:96px;top:176px;font-family:Inter;font-weight:900;line-height:1.06;letter-spacing:-.02em;white-space:pre-line}
.z{position:absolute;left:96px;border:3px solid #38bdf8;border-radius:40px;background:#0d1a2a;padding:16px 34px;font-weight:700;font-size:27px}
.p{position:absolute;right:50px;bottom:150px;width:590px}
.l{position:absolute;left:96px;bottom:64px;display:flex;align-items:center;gap:22px}.l span{border:3px solid #34d399;border-radius:18px;background:#0d1a2a;width:96px;height:96px;display:grid;place-items:center}
.l img{width:74px}.l b{font-size:34px;letter-spacing:.14em;display:block}.l i{font-style:normal;color:#7dc4f5;font-weight:600;font-size:23px}"""

def seite(badge, titel, zeile, pose, gr):
    e = html.escape
    return f"""<meta charset=utf-8><style>{CSS}</style><div class=b style="top:60px">{e(badge)}</div>
<h1 style="font-size:{gr}px">{e(titel)}</h1><div class=z id=z>{e(zeile)}</div><img class=p src="{b64(IMG/(pose+'.png'))}">
<div class=l><span><img src="{b64(IMG/'logo1.png')}"></span><div><b>HOVERPOINT</b><i>@hoverpoint_app</i></div></div>
<script>z.style.top=(document.querySelector('h1').getBoundingClientRect().bottom+44)+'px'</script>"""

def main():
    cfg = json.loads(pathlib.Path(sys.argv[1]).read_text())
    out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    basis = pathlib.Path(sys.argv[1]).resolve().parent
    n = len(cfg["bilder"])
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport=dict(width=1080, height=1350))
        def foto(ziel, *a):
            pg.set_content(seite(*a)); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
            pg.screenshot(path=str(out / ziel), type="jpeg", quality=92)
        foto("karussell_01.jpg", "🚁 MIT DEINEM ENTWICKLER AUF DU UND DU", cfg["titel"], cfg["zeile"], cfg.get("pose", "winkt"), 88)
        for i, q in enumerate(cfg["bilder"], 2):
            shutil.copy(basis / q, out / f"karussell_{i:02d}.jpg")
        foto(f"karussell_{n+2:02d}.jpg", "🚁 JETZT DU", cfg["schluss"], "Folg mir für den nächsten Tipp", cfg.get("pose_schluss", "daumen"), 88)
        b.close()

main()
