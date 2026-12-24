# A manager's own pictures: JPG club badge and shirt sponsors, from the file to the 3D shirt, saved in the league and safe to read back.
import asyncio, os, sys, tempfile
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _open import game
OUT = os.environ.get("SHOT", tempfile.mkdtemp()); os.makedirs(OUT, exist_ok=True); R = []
def ok(n, c, x=""): R.append(bool(c)); print("PASS" if c else "FAIL", n, x, flush=True)
def files():
    d = tempfile.mkdtemp(); a = Image.new("RGB", (900, 900), "white"); g = ImageDraw.Draw(a); g.ellipse((80, 80, 820, 820), fill="#0b5d3b"); g.ellipse((150, 150, 750, 750), fill="white"); g.polygon([(450, 190), (640, 690), (260, 690)], fill="#d62828")
    ex = Image.Exif(); ex[0x010F] = "SECRETCAM"; a.save(d + "/badge.jpg", quality=88, exif=ex)
    b = Image.new("RGB", (1400, 420), "white"); g = ImageDraw.Draw(b); g.rounded_rectangle((60, 80, 380, 340), 50, fill="#f77f00"); g.rectangle((440, 150, 1330, 270), fill="#0a2a66"); b.save(d + "/sponsor.jpg", quality=88)
    Image.effect_noise((1600, 1200), 90).convert("RGB").save(d + "/photo.jpg", quality=95); b.save(d + "/sponsor.png"); open(d + "/bad.jpg", "w").write("not a picture"); return d
OPEN = "()=>{const t=document.createElement('button');t.dataset.o='kits';t.hidden=true;document.getElementById('front').prepend(t);t.click();t.remove()}"
async def main():
    d = files()
    async with game(1470, 900, gl=True) as g:
        A = g.A; ev = A.evaluate
        async def put(slot, f):
            async with A.expect_file_chooser() as c: await A.click(f"button[data-pic=pick][data-slot={slot}]")
            await ev("()=>window.dispatchEvent(new Event('resize'))"); await (await c.value).set_files(f)
        await ev(OPEN); await A.wait_for_timeout(2500)
        await A.click("[data-o=ksel][data-k=crest]"); await A.click(".ktabs [data-k=picture]"); await put("crest", d + "/badge.jpg"); await A.wait_for_timeout(1500)
        r = await ev("()=>{const i=document.querySelector('.picth img');return [i&&i.src.slice(0,23),i&&i.src.length,document.querySelector('[data-o=ksave]').disabled,atob(i.src.split(',')[1]).includes('SECRETCAM')]}")
        ok("a JPG becomes the badge: small, redrawn, its camera data gone, waiting to be saved", r[0].startswith("data:image/") and r[1] <= 16000 and not r[2] and not r[3], str(r))
        r = await ev("async()=>{const i=document.querySelector('.picth img');const c=document.createElement('canvas');c.width=i.naturalWidth;c.height=i.naturalHeight;const x=c.getContext('2d');x.drawImage(i,0,0);const a=(u,v)=>x.getImageData(Math.floor(u*(c.width-1)),Math.floor(v*(c.height-1)),1,1).data;return [a(.01,.01)[3],[...a(.5,.13)],[...a(.5,.55)],c.width/c.height]}")
        ok("the white round the logo goes, the white inside it stays", r[0] == 0 and r[1][3] == 255 and min(r[1][:3]) > 200 and r[2][0] > 170 and abs(r[3] - 1) < .03, str(r))
        await A.wait_for_timeout(9000); await A.screenshot(path=f"{OUT}/badge.png")
        await A.click("[data-o=ksel][data-k=home]"); await A.click(".ktabs [data-k=number]"); await A.wait_for_timeout(500)
        for s in ("chest", "back", "sleeve"): await put(s, d + ("/sponsor.png" if s == "back" else "/sponsor.jpg")); await A.wait_for_timeout(900)
        ok("front, back and sleeve sponsors all take a picture (JPG and PNG)", await A.locator(".picf .picth img").count() == 3)
        await A.click("[data-k3=view][data-v=front]"); await A.wait_for_function("()=>KitsUI.ready", timeout=120000); await A.wait_for_timeout(2500); await A.screenshot(path=f"{OUT}/shirt-front.png")
        r = await ev("()=>{let n=0,w=0;KitsUI.stage.scene.traverse(x=>{if(x.isMesh&&x.material&&x.material.map&&x.material.map.image&&x.material.map.image.width===1536){n++;const c=x.material.map.image,g=c.getContext('2d'),p=g.getImageData(0,0,c.width,c.height).data;let o=0;for(let i=0;i<p.length;i+=16)if(p[i+3]>200&&p[i]>220&&p[i+1]>100&&p[i+1]<150&&p[i+2]<40)o++;if(o>500)w++}});return [n,w]}")
        ok("the pictures are printed on the 3D shirt itself: three prints, all with the picture's orange", r[0] == 3 and r[1] == 3, str(r))
        await A.click("[data-k3=view][data-v=back]"); await A.wait_for_timeout(3000); await A.screenshot(path=f"{OUT}/shirt-back.png")
        await put("chest", d + "/bad.jpg"); await A.wait_for_timeout(700); ok("a broken file changes nothing and says why", await A.locator(".picf .picth img").count() == 3 and "could not be read" in await ev("()=>document.body.innerText"))
        await put("chest", d + "/photo.jpg"); await A.wait_for_timeout(2500); n = await ev("()=>document.querySelector('.picf[data-slot=chest] img').src.length"); ok("even a noisy 2-megapixel photo is brought under the limit", n <= 14000, str(n))
        await put("chest", d + "/sponsor.jpg"); await A.wait_for_timeout(900); a0 = await ev("()=>document.querySelector('.picf[data-slot=chest] img').src"); await A.click("button[data-pic=cut][data-slot=chest]"); await A.wait_for_timeout(700); a1 = await ev("()=>document.querySelector('.picf[data-slot=chest] img').src"); await A.click("button[data-pic=cut][data-slot=chest]"); await A.wait_for_timeout(700); ok("the background can be put back and taken away again", a0 != a1 and a0 == await ev("()=>document.querySelector('.picf[data-slot=chest] img').src"))
        await A.click("[data-o=ksave]"); await A.wait_for_timeout(2500); await ev("()=>document.querySelectorAll('.k3skip').forEach(b=>b.click())"); await A.wait_for_timeout(1200)
        r = await ev("()=>{const s=__online.state.soc;s.cache=null;const e=s.ev.filter(x=>x.act==='pic');return [e.length,Math.max(...e.map(x=>JSON.stringify(x).length)),Object.keys(__online._events?{}:{}).length]}"); ok("saved as four league events, each far below the server's 60 kB", r[0] == 4 and r[1] < 17000, str(r))
        c = await ev("()=>__online.scan.myClub()"); r = await ev("c=>{const L=__kitLook(c,'home');return [/data:image/.test(L.crest),ClubPics.is(L.sponsor),ClubPics.is(L.back),ClubPics.is(L.sleeve),!!document.querySelector('.fmtop .upic, #fmbar .upic, header .upic, .upic')]}", c); ok("read back from the league: badge everywhere, sponsors on every shirt", all(r), str(r))
        # a forged event cannot put anything but a small picture on a page
        r = await ev("""c=>{const s=__online.state.soc,u=s.ev.find(x=>x.act==='pic').uid,base=s.ev.slice(),t=s.ev[s.ev.length-1].at+1,was=__kitLook(c,'home').crest,out=[];for(const d of ['data:image/svg+xml;base64,PHN2Zz4=','javascript:alert(1)','data:image/png;base64,AAAA" onerror="x','data:image/png;base64,'+'A'.repeat(20000),7,null,{}]){s.ev=base.concat([{id:'x'+out.length,uid:u,type:'soc',act:'pic',slot:'crest',d,at:t}]);s.cache=null;out.push(__kitLook(c,'home').crest===was)}s.ev=base.concat([{id:'y',uid:u,type:'soc',act:'pic',slot:'constructor',d:'',at:t}]);s.cache=null;out.push(__kitLook(c,'home').crest===was);s.ev=base;s.cache=null;return out}""", c); ok("forged pictures are ignored: scripts, SVG, broken quotes, oversize, wrong place", len(r) == 8 and all(r), str(r))
        await ev(OPEN); await A.wait_for_timeout(900); await A.click("[data-o=ksel][data-k=home]"); await A.click(".ktabs [data-k=number]"); await A.click("button[data-pic=off][data-slot=chest]"); await A.wait_for_timeout(500); await A.click("[data-o=ksave]"); await A.wait_for_timeout(1500); ok("removing it brings the signed sponsor's place back", not await ev("c=>ClubPics.is(__kitLook(c,'home').sponsor)", c))
        ok("no page errors", not g.errs, str(g.errs[:3]))
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
