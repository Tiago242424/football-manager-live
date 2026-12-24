# The frame (js/frame.js, js/clubtheme.js, css/frame.css): club colours always readable, one navigation, nothing on top of anything, everything still reachable. python3 tests/frame_test.py [port ignored]
import asyncio, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _open import game
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x if not c else '', flush=True)
PAIRS = [("#1f5fbf","#ffffff"),("#c8102e","#ffffff"),("#ffffff","#c8102e"),("#111111","#ffffff"),("#ffffff","#111111"),("#000000","#000000"),("#ffffff","#ffffff"),("#0b1f4b","#f5c542"),("#ffd200","#0b1f4b"),("#0a7d3b","#ffffff"),
  ("#5b1a8b","#ffffff"),("#7a0c2e","#8fc7e8"),("#ff6a00","#111111"),("#f59e0b","#1a1a1a"),("#888888","#777777"),("#76b7e5","#ffffff"),("#ff5fa2","#222222"),("#1abc9c","#111111"),("#7ac943","#111111"),("#3a0a0a","#c0a060"),
  ("#00ff00","#ff00ff"),("#0000ff","#ffff00"),("#ff0000","#00ffff"),("#212b3f","#111725"),("#b5651d","#f5deb3"),("#4b0082","#ffa500"),("#808000","#ffffff"),("#004d40","#ffab40"),("#e0e0e0","#9e9e9e"),("#123456","#654321")]
# every page a manager could open before, with the button that must still exist for it somewhere in the bar
PAGES = ["overview","inbox","calendar","office","cpmap","mkmsg","fllobby","pro","squad","dynamics","sheet","training","skills","mkacad","stats","lobby","cup","ctcup","world","finances","fpfin","fpspons","fpstad","grounds","kits","snhist","bzworld"]
COL = """L=>{const T=ClubTheme,S=T.surfaces,d=(a,b)=>{const p=T.hexOklch(a),q=T.hexOklch(b);return Math.hypot(p.l-q.l,p.c*Math.cos(p.h)-q.c*Math.cos(q.h),p.c*Math.sin(p.h)-q.c*Math.sin(q.h))},bad=[],near=[];
 for(const [a,b] of L){const t=T.make(a,b),c=T.contrast,C={accentOnRaised:c(t.color,S.RAISED),accentOnPanel:c(t.color,S.PANEL),onAccent:c(t.ink,t.color),onPaint:c(t.deepInk,t.deep),onFill:c(t.fillInk,t.fill),second:c(t.two,S.RAISED),onSelected:c('#f3f3ec',t.dim),good:c(t.good,S.RAISED),care:c(t.care,S.RAISED),poor:c(t.poor,S.RAISED)};
  for(const k in C) if(!(C[k]>=4.5)) bad.push(a+'/'+b+' '+k+' '+C[k].toFixed(2)); for(const k of ['good','care','poor']) if(Math.min(d(t[k],t.color),d(t[k],t.fill))<.09) near.push(a+'/'+b+' '+k)} return [bad,near]}"""
# siblings that overlap, text cut by the window, anything under the footer that cannot be scrolled clear
GEO = """()=>{const f=document.getElementById('front'),q=s=>[...f.querySelectorAll(s)].filter(e=>e.getClientRects().length&&getComputedStyle(e).visibility!=='hidden'),B=e=>e.getBoundingClientRect(),hit=(a,b)=>Math.min(a.right,b.right)-Math.max(a.left,b.left)>1.5&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1.5,out=[];
 const groups=[['.frclub','.wsnav','.wssec button','.wsq','.frtools > button'],['.frclub','.fpsubs button','.frfact'],['.frfoot .fldock','.frfoot .fmticker']];
 for(const g of groups){const E=g.flatMap(q);for(let i=0;i<E.length;i++)for(let j=i+1;j<E.length;j++)if(!E[i].contains(E[j])&&!E[j].contains(E[i])&&hit(B(E[i]),B(E[j])))out.push('over: '+(E[i].textContent.trim()||E[i].className).slice(0,20)+' / '+(E[j].textContent.trim()||E[j].className).slice(0,20))}
 for(const e of q('.frbar button, .frbar .frfact'))if(B(e).right>innerWidth+1||B(e).left<-1)out.push('outside: '+e.textContent.trim().slice(0,20));
 const foot=B(q('.frfoot')[0]); if(Math.abs(foot.bottom-innerHeight)>1)out.push('footer not at the bottom'); const bar=B(q('.frbar')[0]); if(Math.abs(bar.top)>1||bar.right-bar.left<innerWidth-20)out.push('bar not at the top');
 const x=q('.frx, .mnpage')[0]; if(x){const y=f.scrollTop; f.scrollTop=1e6; const last=B(x).bottom; if(last>foot.top+2)out.push('content ends under the footer by '+Math.round(last-foot.top)); f.scrollTop=y} return out}"""
async def main():
    for w, h in ((1470, 920), (1920, 1080), (1280, 800)):
        async with game(w=w, h=h) as g:
            A = g.A; await A.evaluate("()=>{const r=document.getElementById('rvl'); r&&r.remove()}")
            if w == 1470:
                bad, near = await A.evaluate(COL, PAIRS); ok(f"text on and in the club's colours is 4.5:1 or better for {len(PAIRS)} colour pairs", not bad, bad[:6]); ok("good, careful and bad never look like the club's colour", not near, near[:6])
                k = await A.evaluate("()=>{const s=getComputedStyle(document.documentElement),K=window.__online._world().clubs[window.__online.scan.myClub()].kit;return [s.getPropertyValue('--club-deep').trim(),K.a,ClubTheme.color===s.getPropertyValue('--club').trim()]}"); ok("the paint is the club's own first shirt colour", k[0] == k[1].lower() and k[2], k)
            seen = set()
            for sec, scr in (("overview", "overview"), ("office", "fllobby"), ("squad", "squad"), ("lobby", "lobby"), ("market", "market"), ("club", "finances")):
                await A.evaluate("s=>document.querySelector(`#front .wssec [data-o=${s}]`).click()", sec); await A.wait_for_timeout(700)
                seen |= set(await A.evaluate("()=>[...document.querySelectorAll('.wssec button, .fpsubs button, .frtools button, .frclub')].filter(b=>!b.disabled).map(b=>b.dataset.o)"))
                if scr != sec: await g.go(scr, 600)
                r = await A.evaluate(GEO); ok(f"{w}x{h} {scr}: nothing overlaps, nothing is cut off, the page clears the footer", not r, r[:5])
                n = await A.evaluate("()=>[[...document.querySelectorAll('#front nav, #front [role=navigation]')].filter(e=>e.getClientRects().length&&!e.matches('.frmails')).length,document.querySelectorAll('.wssec .on').length,document.querySelectorAll('.fpsubs [aria-current=page]').length]"); ok(f"{w}x{h} {scr}: one navigation, one open section, one open page", n == [1, 1, 1], n)
            miss = [p for p in PAGES if p not in seen]; ok(f"{w}x{h}: every page is one press from its section", not miss and "wsset0" in seen, miss)
            if w == 1470:
                await g.go("inbox", 700); r = await A.evaluate(GEO); ok("inbox: nothing overlaps", not r, r[:4]); ok("inbox: the letter and the list fill the page", await A.evaluate("()=>{const p=document.querySelector('.frpost').getBoundingClientRect();return Math.abs(p.bottom-(innerHeight-34))<3}"))
                await g.go("market", 700); n0 = await A.evaluate("()=>[+document.querySelector('.frcount b').textContent,document.querySelectorAll('.frlist tr[data-pid]').length]"); await A.evaluate("()=>{const l=document.querySelector('.frlist'); l.scrollTop=l.scrollHeight}"); await A.wait_for_timeout(300)
                last = await A.evaluate("()=>{const r=[...document.querySelectorAll('.frlist tr[data-pid]')].pop(); return r.getBoundingClientRect().bottom<=document.querySelector('.frlist').getBoundingClientRect().bottom+2}"); ok("market: the list holds every player but draws only what is in view", n0[0] > n0[1] and n0[1] < 60 and last, n0)
                t = await A.evaluate("()=>{const L=[];for(const o of ['overview','squad','market','inbox']){const b=document.createElement('button');b.dataset.o=o;b.hidden=true;document.getElementById('front').prepend(b);const s=performance.now();Frame.after(document.getElementById('front').dataset.scr);L.push(performance.now()-s);b.remove()}return Math.max(...L)}"); ok("the frame's own work after a page change stays under 100 ms here", t < 100, t)
                hero = await A.evaluate("()=>{const o=document.createElement('button');o.dataset.o='overview';o.hidden=true;document.getElementById('front').prepend(o);o.click();o.remove();return !!document.querySelector('.mnhome-extra')&&getComputedStyle(document.querySelector('.mnhome-extra')).display==='none'}"); ok("home keeps a slot for other parts, folded away while empty", hero)
            ok(f"{w}x{h}: no page errors", not g.errs, g.errs[:3])
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
