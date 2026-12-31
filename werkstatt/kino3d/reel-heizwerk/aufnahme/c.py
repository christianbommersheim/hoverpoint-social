import asyncio,datetime
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(channel='chrome',args=['--no-sandbox'])
    pg=await b.new_page(viewport=dict(width=1700,height=1500),device_scale_factor=3,locale='de-DE',timezone_id='Europe/Berlin')
    await pg.clock.install(time=datetime.datetime(2027,3,15,18,40))
    await pg.goto('https://web.hoverpoint.info/de/demo?art=firma',wait_until='domcontentloaded',timeout=90000)
    await pg.wait_for_timeout(9000)
    try: await pg.get_by_role('button',name='Ablehnen').first.click(timeout=3000)
    except Exception: print('kein Cookie')
    await pg.keyboard.press('Escape');await pg.wait_for_timeout(500)
    await pg.evaluate("""()=>{let e=[...document.querySelectorAll('*')].find(x=>x.children.length==0&&x.textContent.trim()=='Luftbild Rheinfeld GmbH');
      while(!(e.className+'').includes('@container'))e=e.parentElement;e.id='PORTAL';const g=e.parentElement;g.lastElementChild.id='SIDE';
      g.style.gridTemplateColumns='960px 460px';g.style.display='grid';e.style.width='960px';e.style.minHeight='540px'}""")
    await pg.wait_for_timeout(500)
    P=pg.locator('#PORTAL')
    async def snap(n):
      await pg.evaluate("document.querySelectorAll('#PORTAL *').forEach(e=>{if(e.children.length<3&&e.textContent.trim()=='rechts im Bild')e.style.visibility='hidden'})")
      await pg.evaluate("document.querySelectorAll('#PORTAL input[type=date]').forEach(e=>{const v=e.value;const c=e.cloneNode();c.type='text';c.value=v.split('-').reverse().join('.');e.style.display='none';e.after(c)})") if n=='piloten' else None
      if n.startswith('phone'):await pg.evaluate("(()=>{const e=[...document.querySelectorAll('#SIDE *')].filter(e=>e.textContent.includes('Tippen zum Öffnen')&&e.textContent.length<140);e.forEach(x=>x.style.display='none')})()")
      await pg.wait_for_timeout(600);await P.screenshot(path=f'n_{n}.png');await pg.locator('#SIDE').screenshot(path=f'h_{n}.png');print(n,await P.bounding_box())
    async def tab(n,root='#PORTAL'):
      print(n,await pg.evaluate("([r,n])=>{const x=[...document.querySelectorAll(r+' button')].filter(b=>b.textContent.trim().startsWith(n)&&!b.disabled);x[0]&&x[0].click();return x.length}",[root,n]));await pg.wait_for_timeout(500)
    await tab('Cockpit');await snap('cockpit')
    await tab('Piloten');await snap('piloten')
    await tab('Einsätze');await snap('einsaetze')
    await tab('Dachinspektion');await snap('detail')
    for x in await P.locator('select').all():
      o=await x.inner_text()
      if 'Jana' in o: await x.select_option(label=[l for l in o.split('\n') if 'Jana' in l][0].strip(),force=True)
    await snap('d2')
    await tab('An Pilot schicken');await pg.wait_for_timeout(700);await snap('sent')
    await pg.wait_for_timeout(5000)
    await tab('Dachinspektion','#SIDE');await snap('phone2');await tab('Annehmen','#SIDE');await snap('phone3')
    await b.close()
asyncio.run(main())
