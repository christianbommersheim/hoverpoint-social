"""Karton-Check-Karussells (4:5) rendern: python3 karton.py [k1 k2 ...]
Braucht den lokalen Server aus LIESMICH.md (python3 -m http.server 8123)."""
import sys
from playwright.sync_api import sync_playwright as P
from PIL import Image

NAMES = {'k1': 'Karton-Deutsch', 'k2': 'DJI-Neo-2', 'k3': 'DJI-Lito-X1',
         'k4': 'Ausgepackt', 'k5': 'Ohne-C-Zeichen', 'k6': 'Drohne-fuers-Kind'}
sets = sys.argv[1:] or list(NAMES)
with P() as p:
    b = p.chromium.launch()
    for k in sets:
        g = b.new_page(viewport=dict(width=1080, height=1350))
        g.goto(f'http://localhost:8123/karton.html?k={k}')
        g.wait_for_timeout(900)
        files = []
        for i, e in enumerate(g.query_selector_all('.p')):
            f = f'out/Hoverpoint-Karton-Check-{NAMES[k]}-{i + 1}.jpg'
            e.screenshot(path=f, type='jpeg', quality=92)
            files.append(f)
        g.close()
        c = Image.new('RGB', (len(files) * 364, 450), 'white')
        for i, f in enumerate(files):
            c.paste(Image.open(f).resize((360, 450)), (i * 364, 0))
        c.save(f'/tmp/l/{k}.jpg', quality=88)
        print(k, len(files))
    b.close()
