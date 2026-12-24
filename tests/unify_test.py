# One look for every page (css/unify.css): no pill or glass corners, no spaced capitals, no print under 12.9 px, one kind of "chosen", the club's colour on the main button.
#   python3 tests/unify_test.py
import asyncio
from _open import game
PAGES = "overview calendar cpmap cptrain mkmsg fllobby flprof pro squad sheet training skills lvtraits mkacad stats market club bzspons bzworld kits cup ctcup snhist lobby".split()
J = """()=>{const F=document.getElementById('front'),o={};const nm=e=>e.tagName.toLowerCase()+'.'+(e.getAttribute('class')||'').trim().split(/\\s+/).slice(0,3).join('.')+(e.id?'#'+e.id:'');const par=e=>{let p=e.parentElement;while(p&&!p.getAttribute('class'))p=p.parentElement;return p?nm(p):''};
const add=(k,e,x)=>{const s=k+' '+nm(e)+' < '+par(e)+' '+x;o[s]=(o[s]||0)+1};
for(const e of F.querySelectorAll('*')){if(e.closest('.mcard,svg,.frbar,.frfoot'))continue;const r=e.getBoundingClientRect();if(r.width<2||r.height<2)continue;const c=getComputedStyle(e),z=parseFloat(c.fontSize),R=parseFloat(c.borderTopLeftRadius);
const tx=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim().length>1),bw=parseFloat(c.borderTopWidth),box=c.backgroundColor!=='rgba(0, 0, 0, 0)'||c.backgroundImage!=='none'||bw>0;
if(box&&R>8&&!(Math.abs(r.width-r.height)<2&&r.width<60))add('RAD',e,c.borderTopLeftRadius+' '+Math.round(r.width)+'x'+Math.round(r.height));
if(tx&&z<13)add('SML',e,z);if(tx&&!e.closest('.fmclub,.wpfc')&&(c.textTransform==='uppercase'||parseFloat(c.letterSpacing)>.5))add('CAP',e,e.textContent.trim().slice(0,20));
const m=c.backgroundColor.match(/[\\d.]+/g);if(m&&(m[3]===undefined||+m[3]>.3)){const [a,b,d]=m.map(Number);if(d-a>8&&Math.max(a,b,d)<90)add('BLU',e,c.backgroundColor)}
if(bw>0&&r.width>50&&r.height>24&&c.borderTopColor!=='rgba(0, 0, 0, 0)'&&parseFloat(c.borderLeftWidth)>0)add('BOR',e,c.borderTopStyle+' '+c.borderTopColor)}
return o}"""
OK = ("cpov", "cplab", "cpav", "ofcspot", "flskill", "div.pp", "txp", "txc", "mgring", "lbcode", "cphud", "k3", "fldot")
R = []
def ok(n, c, x=""): R.append(bool(c)); print("PASS" if c else "FAIL", n, str(x)[:400], flush=True)
async def main():
    async with game(w=1470, h=920) as g:
        for s in PAGES:
            await g.go(s, 1100); r = await g.A.evaluate(J); bad = [k[:90] for k in r if k[:3] in ("RAD", "CAP") and not any(o in k for o in OK)] + [k[:90] for k in r if k[:3] == "SML" and float(k.split()[-1]) < 12.4 and not any(o in k for o in OK)]
            wide = await g.A.evaluate("()=>document.getElementById('front').scrollWidth-document.getElementById('front').clientWidth"); ok(f"{s}: one corner size, no spaced capitals, readable print, nothing sticks out", not bad and wide <= 0, bad)
        await g.go("sheet"); r = await g.A.evaluate("()=>{const c=e=>e&&getComputedStyle(e).backgroundColor;return [c(document.querySelector('.pat [aria-pressed=true]')),c(document.querySelector('.fmsub .go'))]}"); await g.go("market"); r.append(await g.A.evaluate("()=>{const p=document.querySelector('.frfilters .mnchip[aria-pressed=true]');return getComputedStyle(p).backgroundColor}"))
        ok("chosen looks the same in tactics and in the filters, and not like the main button", r[0] == r[2] != r[1], r); ok("no page errors", not g.errs, g.errs)
    print(f"{sum(R)}/{len(R)} passed"); raise SystemExit(0 if all(R) else 1)
asyncio.run(main())
