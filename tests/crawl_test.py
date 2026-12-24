# A robot player: opens every page and presses every visible button once, looking for errors, blank pages and presses that do nothing at all.
import asyncio, sys, time, json; from _open import game
S = ["overview","inbox","calendar","office","cpmap","mkmsg","fllobby","pro","squad","dynamics","sheet","training","skills","mkacad","stats","lobby","cup","ctcup","world","market","finances","fpfin","fpspons","grounds","stadium","kits","snhist","bzworld","club"]
SKIP = {"quit","leave","logout","resign","reset","wipe","mute","full","newworld","delacc"}
LIST = """()=>{const seen={},o=[];for(const b of document.querySelectorAll('#front .fw button,#front .fw [data-o],#front .fw a[href]')){if(!b.offsetParent||b.disabled||b.hidden)continue;const r=b.getBoundingClientRect();if(r.width<4||r.height<4)continue;const d=b.dataset,k=[d.o,d.k,d.v,d.tr,d.dy,d.dk,d.tab,d.ff,(b.className+'').split(' ')[0]].map(x=>x==null?'':x).join('|'),g=[d.o,d.tr,d.dy,(b.className+'').split(' ')[0]].join('|');seen[g]=(seen[g]||0)+1;if(seen[g]>6||o.some(x=>x[0]===k))continue;o.push([k,(b.innerText||b.getAttribute('aria-label')||'').trim().slice(0,40).replace(/\\n/g,' ')]);}return o}"""
HIT = """k=>{for(const b of document.querySelectorAll('#front .fw button,#front .fw [data-o],#front .fw a[href]')){if(!b.offsetParent||b.disabled||b.hidden)continue;const d=b.dataset;if([d.o,d.k,d.v,d.tr,d.dy,d.dk,d.tab,d.ff,(b.className+'').split(' ')[0]].map(x=>x==null?'':x).join('|')===k){b.scrollIntoView({block:'center'});b.click();return true}}return false}"""
async def main():
    bad = []; n = 0; t0 = time.time(); part = sys.argv[1:] or S
    async with game(1470, 900) as g:
        a = g.A; await a.evaluate("()=>{window.confirm=()=>false;window.alert=()=>{};window.prompt=()=>null;window.open=()=>null;HTMLInputElement.prototype.click=function(){if(this.type!=='file')HTMLElement.prototype.click.call(this)}}")
        for s in part:
            try: await g.go(s, 700)
            except Exception as e: bad.append([s, "open", str(e)[:120]]); continue
            tx = await a.evaluate("()=>(document.querySelector('#front .fw')||{innerText:''}).innerText.length+document.querySelectorAll('#front .fw canvas,#front .fw svg').length*20"); e0 = len(g.errs)
            if tx < 60: bad.append([s, "blank", tx])
            L = [x for x in await a.evaluate(LIST) if x[0].split("|")[0] not in SKIP]
            for k, name in L:
                n0 = len(g.errs)
                try:
                    if not await a.evaluate(HIT, k):
                        await a.keyboard.press("Escape"); await g.go(s, 300)
                        if not await a.evaluate(HIT, k): continue
                    n += 1; await a.wait_for_timeout(170)
                    st = await a.evaluate("()=>[document.body.classList.contains('inmatch'),(document.querySelector('#front .fw')||{innerText:''}).innerText.length+document.querySelectorAll('#front canvas,#front svg,body>*:not(#front)').length,[...document.querySelectorAll('#front .fw')].some(e=>/\\bundefined\\b|\\bNaN\\b|\\[object /.test(e.innerText))]")
                    if len(g.errs) > n0: bad.append([s, name or k, "ERR " + str(g.errs[-1])[:200]])
                    if st[1] < 40 and not st[0]: bad.append([s, name or k, "blank page"])
                    if st[2]: bad.append([s, name or k, "broken text (undefined/NaN)"])
                    for _ in range(2): await a.keyboard.press("Escape")
                    if st[0]: await a.evaluate("()=>{const b=document.querySelector('[data-o=exit],#oback,#omenu');b&&b.click()}")
                except Exception as e: bad.append([s, name or k, "EXC " + str(e)[:140]])
            print(s, len(L), "buttons,", round(time.time() - t0), "s", flush=True)
    seen = set()
    for b in bad:
        if tuple(map(str, b)) not in seen: seen.add(tuple(map(str, b))); print("FAIL", *b)
    print(f"{n} presses on {len(part)} pages, {len(seen)} problems: {'passed' if not seen else 'failed'}")
asyncio.run(main())
