from playwright.sync_api import sync_playwright as P
import os;os.makedirs('d',exist_ok=True)
with P() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=1080,height=1350),device_scale_factor=2)
    for k in ['d1','d2','d3p','d3u','d3f','d4','d5']:
        g.goto(f'file:///home/claude/tv/l_{k}.html');g.evaluate('document.fonts.ready');g.wait_for_timeout(400)
        g.screenshot(path=f'd/{k}.png',omit_background=True)
    b.close()
