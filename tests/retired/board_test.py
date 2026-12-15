import os
# Set-piece board, team plays and drag-and-drop on the team sheet, then the saved plan carries them.
import asyncio, subprocess, time, json, sys
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'full_online_test.py')).read(); MOCK=src.split('MOCK = r"""')[1].split('"""')[0]
from playwright.async_api import async_playwright
import _settle
res=[]
def ck(n,ok,x=''): res.append(bool(ok)); print(('PASS' if ok else 'FAIL'),n,x,flush=True)
async def main():
    port=sys.argv[1] if len(sys.argv)>1 else "8802"
    srv=subprocess.Popen(["python3","-m","http.server",port,"--directory",os.path.dirname(os.path.dirname(os.path.abspath(__file__)))],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch()
            for W,H,tag in [(1440,900,"desk"),(390,844,"phone")]:
                ctx=await b.new_context(viewport={'width':W,'height':H}, has_touch=(tag=="phone")); await ctx.add_init_script(MOCK); A=await ctx.new_page(); errs=[]; A.on('pageerror',lambda e:None if 'wch.track' in str(e) else errs.append(str(e)))
                await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname","T"); await A.click("[data-o=create] >> visible=true"); await A.wait_for_timeout(300)
                await A.click("[data-o=pick][data-i='2'] >> visible=true"); await A.wait_for_timeout(300); await A.evaluate("()=>document.querySelector('[data-o=start]').click()"); await A.wait_for_timeout(600)
                await A.evaluate("()=>document.querySelector('[data-o=sheet]').click()"); await A.wait_for_timeout(600)
                ck(f'{tag}: board shown', await A.locator('.spb .spsvg').count()==1)
                async def drag(sel, dx, dy, steps=8):
                    box=await A.locator(sel).first.bounding_box(); x,y=box['x']+box['width']/2, box['y']+box['height']/2
                    await A.mouse.move(x,y); await A.mouse.down(); await A.mouse.move(x+dx,y+dy,steps=steps); await A.mouse.up()
                await A.locator('.spb').scroll_into_view_if_needed()
                await drag('.spsvg [data-h="0"]', 40, 30); await A.wait_for_timeout(200)
                c=await A.evaluate("()=>JSON.stringify(window.__online.state ? null : null)")
                await A.click('[data-o=sptab][data-k=fk]'); await A.click('[data-o=spfk][data-v=cross]'); await A.wait_for_timeout(200)
                await drag('.spsvg [data-h="4"]', -50, 20); await A.wait_for_timeout(200)
                await A.click('[data-o=sptab][data-k=plays]'); await A.wait_for_timeout(200)
                await A.locator('.spsvg [data-slot="9"]').first.dispatch_event('pointerdown',{'pointerId':1,'pointerType':'mouse','bubbles':True}); await A.wait_for_timeout(300)
                ck(f'{tag}: tapping a player adds a run', await A.locator('.sppl button').count()==1)
                await drag('.spsvg [data-h="0"]', -60, -40); await A.wait_for_timeout(200)
                await A.screenshot(path=f"/tmp/board_{tag}.png", full_page=False)
                # drag and drop: bench player (row 11) onto starter row 0
                before=await A.evaluate("()=>[...document.querySelectorAll('.txrow[data-i]')].map(r=>r.querySelector('.fn').innerText.split(' ').slice(0,2).join(' '))")
                await A.locator('.txrow[data-i="11"]').scroll_into_view_if_needed()
                src_=A.locator('.txrow[data-i="11"] .dh' if tag=="phone" else '.txrow[data-i="11"]'); sb=await src_.bounding_box(); tb=await A.locator('.txrow[data-i="9"]').bounding_box()
                await A.mouse.move(sb['x']+sb['width']/2, sb['y']+sb['height']/2); await A.mouse.down(); await A.mouse.move(tb['x']+tb['width']/2, tb['y']+tb['height']/2, steps=12); await A.mouse.up(); await A.wait_for_timeout(400)
                after=await A.evaluate("()=>[...document.querySelectorAll('.txrow[data-i]')].map(r=>r.querySelector('.fn').innerText.split(' ').slice(0,2).join(' '))")
                ck(f'{tag}: drag a substitute onto a starter swaps them', after[9]==before[11] and after[11]==before[9], f"{before[9]}/{before[11]} -> {after[9]}/{after[11]}")
                ck(f'{tag}: no leftover drag ghost', await A.locator('.dndg').count()==0)
                await A.evaluate("()=>document.querySelector('[data-o=savesheet]').click()"); await A.wait_for_timeout(800)
                plan=await A.evaluate("()=>{const r=JSON.parse(localStorage.getItem('mockdb')).filter(x=>x.data.type==='plan').pop();return r&&r.data}")
                t=plan and plan.get('tactic',{})
                ck(f'{tag}: saved plan has the corner routine (runner 1 moved)', t and t.get('corner',{}).get('runs',[[5,-3]])[0]!=[5,-3], str(t.get('corner') if t else None))
                ck(f'{tag}: saved plan has the crossed free kick', t and t.get('fk',{}).get('mode')=='cross' and t['fk']['aim']!=[8,0], str(t.get('fk') if t else None))
                ck(f'{tag}: saved plan has the team play', t and len(t.get('plays',[]))==1 and t['plays'][0]['slot']==9, str(t.get('plays') if t else None))
                ck(f'{tag}: no page errors', not errs, str(errs[:2]))
                await ctx.close()
            await b.close()
    finally: srv.terminate()
    print(f"{sum(res)}/{len(res)} passed"); sys.exit(0 if all(res) else 1)
asyncio.run(main())
