import asyncio,json,datetime,sys
from playwright.async_api import async_playwright
W=int(sys.argv[1]) if len(sys.argv)>1 else 560
R=[]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    pg=await b.new_page(viewport=dict(width=1440,height=1300),device_scale_factor=3,locale='de-DE',timezone_id='Europe/Berlin')
    await pg.clock.install(time=datetime.datetime(2027,3,15,8,5))
    await pg.goto('https://web.hoverpoint.info/de/demo?art=firma',wait_until='domcontentloaded',timeout=90000)
    await pg.wait_for_timeout(8000)
    for n in['Ablehnen','✕']:
      try: await pg.get_by_role('button',name=n).first.click(timeout=3000)
      except Exception: print('nicht da',n)
    await pg.wait_for_timeout(600)
    await pg.evaluate("""(W)=>{let e=[...document.querySelectorAll('*')].find(x=>x.children.length==0&&x.textContent.trim()=='Luftbild Rheinfeld GmbH');
      while(!(e.className+'').includes('@container'))e=e.parentElement;e.id='PORTAL';e.style.width=W+'px';
      const g=e.parentElement;g.lastElementChild.id='SIDE'}""",W)
    await pg.keyboard.press('Escape');await pg.wait_for_timeout(500)
    print('tour:',await pg.evaluate("document.body.innerText.includes('SCHRITT 1')"))
    await pg.add_style_tag(content='#PORTAL *{scrollbar-width:none}');
    P=pg.locator('#PORTAL');k=0
    async def snap(n):
      await pg.evaluate("document.querySelectorAll('#PORTAL input[type=date]').forEach(e=>{const v=e.value;const c=e.cloneNode();c.type='text';c.value=v.split('-').reverse().join('.');e.style.display='none';e.after(c)})") if n=='piloten' else None
      await pg.evaluate("document.querySelectorAll('#PORTAL *').forEach(e=>{if(e.children.length<3&&e.textContent.trim()=='rechts im Bild')e.style.visibility='hidden'})")
      nonlocal k
      await pg.wait_for_timeout(500);await P.screenshot(path=f'p_{n}.png');await pg.locator('#SIDE').screenshot(path=f's_{n}.png')
      r=await pg.evaluate("""()=>{const P=document.getElementById('PORTAL'),o=P.getBoundingClientRect();return [...P.querySelectorAll('*')].map(e=>{const r=e.getBoundingClientRect();return [e.tagName,Math.round(r.x-o.x),Math.round(r.y-o.y),Math.round(r.width),Math.round(r.height),e.children.length,(e.innerText||'').slice(0,50).replace(/\\n+/g,' | ')]}).filter(r=>r[3]>8&&r[4]>8)}""")
      json.dump(r,open(f'r_{n}.json','w'),ensure_ascii=False)
    async def tab(n):
      print(n,await pg.evaluate("(n)=>{const x=[...document.querySelectorAll('#PORTAL button')].filter(b=>b.textContent.trim().startsWith(n));x[0]&&x[0].click();return x.length}",n))
    await tab('Cockpit');await snap('cockpit')
    await tab('Flotte');await snap('flotte')
    await tab('Piloten');await snap('piloten')
    await tab('Einsätze');await snap('einsaetze')
    await tab('Dachinspektion');await snap('detail')
    async def clk(t,root='#PORTAL',i=0):
      print('klick',t,await pg.evaluate("([r,n,i])=>{const x=[...document.querySelectorAll(r+' button')].filter(b=>b.textContent.trim().startsWith(n)&&!b.disabled);x[i]&&x[i].click();return x.length}",[root,t,i]));await pg.wait_for_timeout(400)
    sel=await P.locator('select').all()
    for x in sel:
      o=await x.inner_text()
      if 'Jana' in o: await x.select_option(label=[l for l in o.split('\n') if 'Jana' in l][0].strip(),force=True)
    await snap('d2')
    await clk('An Pilot schicken');await pg.wait_for_timeout(700);await snap('sent')
    print((await pg.locator('#SIDE').inner_text()))
    await pg.wait_for_timeout(5000)
    await pg.evaluate("[...document.querySelectorAll('#SIDE *')].filter(e=>e.textContent.includes('Tippen zum Öffnen')&&e.textContent.length<120).forEach(e=>e.style.visibility='hidden')");await clk('Dachinspektion','#SIDE');await snap('phone2');print('----',await pg.locator('#SIDE').inner_text())
    await clk('Annehmen','#SIDE');await snap('phone3');print('----',await pg.locator('#SIDE').inner_text())
    await tab('✕');await tab('Einsätze');await snap('einsaetze2');await tab('Cockpit');await snap('cockpit2')
    await b.close()
asyncio.run(main())
