from playwright.sync_api import sync_playwright
from PIL import Image
import pathlib
h=pathlib.Path(__file__).parent.resolve()
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':1080,'height':1350});g.goto((h/'bild.html').as_uri());g.evaluate('document.fonts.ready');g.wait_for_timeout(500);g.screenshot(path='/tmp/nj.png');b.close()
Image.open('/tmp/nj.png').convert('RGB').save(h.parents[1]/'posts/2027-01-01-neujahr/neujahr_2027.jpg',quality=92)
