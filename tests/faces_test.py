# Face folder: images picked on this device show as faces for matching real names. Test images are plain coloured squares, not photos.
import asyncio, subprocess, time, os, sys, zlib, struct
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = ROOT + "/tests"
MOCK = open(T + "/full_online_test.py").read().split('MOCK = r"""')[1].split('"""')[0]; PIN = open(T + "/fair_test.py").read().split('PIN = "')[1].split('"\n')[0]
from playwright.async_api import async_playwright
def png(path, rgb):
    raw = b"".join(b"\0" + bytes(rgb) * 8 for _ in range(8)); ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", 8, 8, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw)) + ch(b"IEND", b""))
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
async def main():
    srv = subprocess.Popen(["python3", "-m", "http.server", "8851", "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2); await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN)
        A = await ctx.new_page(); errs = []; A.on("pageerror", lambda e: errs.append(str(e))); u = "http://localhost:8851/index.html"
        await A.goto(u); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago")
        await A.set_input_files("#omod", ROOT + "/mods/realnames.json"); await A.wait_for_timeout(500)
        await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500); await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
        names = await A.evaluate("()=>{const O=window.__online,E=O.econ(Date.now()),c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira'); return E.squads[c].slice(0,6).map(id=>E.players[id].name)}")
        d = "/tmp/facesdir"; os.makedirs(d, exist_ok=True)
        for i, n in enumerate(names): png(os.path.join(d, n + ".png"), [(40 * i) % 255, 120, 200])
        await A.goto(u); await A.click("[data-o=open] >> visible=true"); await A.set_input_files("#ofaces", d); await A.wait_for_timeout(1200)
        ok("faces counted on this device", await A.evaluate("()=>window.FMMod.faceCount()") == len(names), str(await A.evaluate("()=>window.FMMod.faceCount()")))
        await A.click("[data-o=resume] >> visible=true"); await A.wait_for_timeout(2500)
        await A.get_by_role("button", name="Squad").first.click(); await A.wait_for_timeout(1500)
        n = await A.locator("img.rface").count(); ok("squad shows the folder's faces", n >= len(names), str(n)); await A.screenshot(path="/tmp/f_squad.png")
        await A.reload(); await A.wait_for_timeout(1500)
        ok("faces survive a reload", await A.evaluate("()=>window.FMMod.faceCount()") == len(names))
        ok("no page errors", not [e for e in errs if "track is not a function" not in e], "; ".join(errs[:2]))
        await b.close()
    srv.kill(); print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
