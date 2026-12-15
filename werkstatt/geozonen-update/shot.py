import sys
from playwright.sync_api import sync_playwright as P

out = sys.argv[1] if len(sys.argv) > 1 else 'out.jpg'
with P() as p:
    b = p.chromium.launch()
    g = b.new_page(viewport=dict(width=1080, height=1350))
    g.goto('file://' + __import__('os').path.abspath('index.html') + '')
    g.evaluate('document.fonts.ready')
    g.wait_for_timeout(600)
    ok = g.evaluate("['800 80px Arch','600 24px Plex','500 22px Mono'].map(f=>document.fonts.check(f))")
    print('fonts', ok)
    g.screenshot(path=out, type='jpeg', quality=93)
    b.close()
