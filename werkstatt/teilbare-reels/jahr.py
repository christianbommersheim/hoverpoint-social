# Post „Dein Drohnenjahr 2026“: python3 jahr.py -> out/Hoverpoint-Post-Drohnenjahr-<n>.jpg, Übersicht /tmp/l/jahr.jpg
from playwright.sync_api import sync_playwright as P
from PIL import Image
with P() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=1080,height=1350));g.goto('http://localhost:8123/jahr.html')
    g.evaluate('document.fonts.ready');g.wait_for_timeout(900)
    n=[f'Hoverpoint-Post-Drohnenjahr-{i}' for i in range(1,5)]
    for x,f in zip(g.query_selector_all('.p'),n):x.screenshot(path=f'out/{f}.jpg',type='jpeg',quality=94)
c=Image.new('RGB',(1840,575))
for i,f in enumerate(n):c.paste(Image.open(f'out/{f}.jpg').resize((456,570)),(i*460,0))
c.save('/tmp/l/jahr.jpg')
