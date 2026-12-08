from playwright.sync_api import sync_playwright as P
from PIL import Image
with P() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=1080,height=1350));g.goto('http://localhost:8123/posts.html');g.wait_for_timeout(800)
    e=g.query_selector_all('.p');n=['Hoverpoint-Post-Drohnen-Bingo']+[f'Hoverpoint-Post-Weihnachts-Saetze-{i}' for i in range(1,8)]
    for x,f in zip(e,n):x.screenshot(path=f'out/{f}.jpg',type='jpeg',quality=94)
c=Image.new('RGB',(1840,1150))
for i,f in enumerate(n):c.paste(Image.open(f'out/{f}.jpg').resize((456,570)),(i%4*460,i//4*575))
c.save('/tmp/l/posts.jpg')
