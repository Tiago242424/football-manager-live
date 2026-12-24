# The cup draw (js/draw.js): the film and the page show exactly the ties and groups the league's own rules drew, in the order they were drawn. python3 tests/draw_test.py
import asyncio, glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _open import game, ROOT
R = []
def ok(n, c, x=""): R.append(bool(c)); print("PASS" if c else "FAIL", n, str(x)[:500] if not c else "", flush=True)
MODEL = """()=>{const X=FMFeatX,M=CupDraw.model('cup',0),D=X.cupDraw(0),bad=[];const by=D.first.filter(p=>p[1]==null).map(p=>p[0]),ti=D.first.filter(p=>p[1]!=null);
 if(JSON.stringify(M.byes)!==JSON.stringify(by))bad.push('byes');M.ties.forEach((t,j)=>{const T=X.cupTie(0,0,t.i);if(T.h!==t.h||T.a!==t.a||ti[j][0]!==t.h||ti[j][1]!==t.a)bad.push('tie '+j)});
 const ids=M.steps.flatMap(s=>s.k==='byes'?s.ids:[s.id]);if(new Set(ids).size!==X.world().clubs.length||ids.length!==X.world().clubs.length)bad.push('clubs '+ids.length);
 const real=Object.values(X.S().matches).filter(m=>m.cup&&m.cup.n===0&&m.cup.r===0).map(m=>m.h+'-'+m.a).sort(),mine=M.ties.map(t=>t.h+'-'+t.a).sort();if(JSON.stringify(real)!==JSON.stringify(mine))bad.push('fixtures '+real.length+' '+mine.length);return [bad,M.ties.length,by.length,M.balls]}"""
CT = """()=>{const M=CupDraw.model('ct',0),I=FMCt.info(0).C,bad=[];if(JSON.stringify(M.steps.map(s=>[s.pot,s.id,s.g]))!==JSON.stringify(I.D.seq.map(s=>[s.pot,s.id,s.g])))bad.push('order');M.steps.forEach(s=>{if(I.groups[s.g].ids[s.pot]!==s.id||!I.F.pots[s.pot].includes(s.id))bad.push(s.id)});return [bad,M.steps.length]}"""
SIDE = """()=>[...document.querySelectorAll('.dr-l li')].map(l=>[...l.querySelectorAll('.dr-t:not(.wait) b')].map(b=>b.textContent))"""
async def main():
    size = sum(os.path.getsize(f) for f in glob.glob(os.path.join(ROOT, "media/place/draw-*.webp")) + glob.glob(os.path.join(ROOT, "media/place/trophy*.webp"))); ok("all pictures of the draw under 5 MB", 0 < size < 5e6, size)
    async with game(now="2026,11,22,21,0") as g:
        A = g.A; r = await A.evaluate(MODEL); ok(f"league cup: {r[1]} ties and {r[2]} byes are the league's own, home and away the right way round, every club once, and the same as the fixtures", not r[0] and r[1] * 2 == r[3], r)
        r = await A.evaluate(CT); ok(f"continental cup: all {r[1]} balls in the league's order, each in its own pot and group", not r[0] and r[1] >= 16, r)
        await g.go("cup", 700); t = await A.evaluate("()=>document.querySelector('[data-o=mgdraw]').textContent"); ok("the cup page says a draw is waiting", "watch it" in t, t)
        await A.evaluate("()=>document.querySelector('[data-o=mgdraw]').click()"); await A.wait_for_selector(".dr-cv"); await A.wait_for_timeout(1500); s = await A.evaluate("()=>CupDraw.state"); ok("its button opens the film, already running", s["on"] and s["k"] == "cup", s)
        px = await A.evaluate("()=>{const c=document.querySelector('.dr-cv'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;const s=new Set();for(let i=0;i<d.length;i+=4096){s.add(d[i]>>4)}return s.size}"); ok("there is a picture on the canvas", px > 6, px)
        await A.evaluate("()=>{document.querySelector('[data-o=ff-drsp][data-v=\"5\"]').click();CupDraw._jump(1);document.querySelector('[data-o=ff-drplay]').click()}")
        for _ in range(40):
            await A.wait_for_timeout(400); s = await A.evaluate("()=>CupDraw.state")
            if s["shown"] >= 8: break
        await A.evaluate("()=>document.querySelector('[data-o=ff-drplay]').click()"); s = await A.evaluate("()=>CupDraw.state"); ok("5x runs on by itself and Pause stops it", s["shown"] >= 8 and not s["on"], s)
        side = await A.evaluate(SIDE); want = await A.evaluate("n=>{const X=FMFeatX,M=CupDraw.model('cup',0),N=c=>X.world().clubs[c].name;return M.ties.map((t,i)=>[t.h,t.a].filter((c,k)=>1+2*i+k<n).map(N)).filter(x=>x.length)}", s["shown"]); ok("the list beside it holds what has been drawn and nothing more", side == want and len(side) >= 3, [side[-2:], want[-2:]])
        await A.evaluate("()=>document.querySelector('[data-o=ff-drme]').click()"); await A.wait_for_timeout(300); s = await A.evaluate("()=>{const M=CupDraw.model('cup',0),i=M.steps.findIndex(s=>s.ids?s.ids.includes(M.me):s.id===M.me);return [CupDraw.state,i,M.steps[i].side,M.steps[i].k]}")
        at = s[1] - (1 if s[2] == 1 else 0); ok("Jump to my club goes to its tie, from the first ball", s[3] == "byes" or s[0]["st"] == at, s)
        await A.evaluate("()=>document.querySelector('[data-o=ff-drres]').click()"); await A.wait_for_timeout(500)
        r = await A.evaluate("()=>{const M=CupDraw.model('cup',0),L=[...document.querySelectorAll('.dr-all li[data-h]')].map(l=>[+l.dataset.h,+l.dataset.a]),B=[...document.querySelectorAll('.dr-all.by [data-c]')].map(b=>+b.dataset.c),X=FMFeatX,txt=[...document.querySelectorAll('.dr-all li[data-h]')].every(l=>{const n=[...l.querySelectorAll('.dr-t b')].map(b=>b.textContent);return n[0]===X.world().clubs[+l.dataset.h].name&&n[1]===X.world().clubs[+l.dataset.a].name});return [JSON.stringify(L)===JSON.stringify(M.ties.map(t=>[t.h,t.a])),JSON.stringify(B)===JSON.stringify(M.byes),txt,document.querySelectorAll('.dr-all li.me').length,document.querySelector('.dr-h').textContent]}")
        ok("the page afterwards lists every tie and bye by name", r[0] and r[1] and r[2], r)
        await g.go("cup", 600); t = await A.evaluate("()=>document.querySelector('[data-o=mgdraw]').textContent"); ok("once seen, the cup page no longer calls for it", t == "The draw", t)
        await A.evaluate("()=>CupDraw.open('ct',0,'result')"); await A.wait_for_timeout(500); r = await A.evaluate("()=>{const G=FMCt.info(0).C.groups.map(g=>g.ids);return JSON.stringify([...document.querySelectorAll('.dr-all.gr [data-g]')].map(s=>[...s.querySelectorAll('[data-c]')].map(c=>+c.dataset.c)))===JSON.stringify(G)}"); ok("the groups on the page are the league's groups", r)
        L = await A.evaluate("()=>{const c=FMFeatX.myClub();return FMFeat.inbox(c).filter(i=>i.go==='ff-cupdraw').length}"); ok("the inbox tells of the cup draw once a season", L == 1, L)
        ok("no page errors", not g.errs, g.errs)
    print(f"{sum(R)}/{len(R)} passed"); raise SystemExit(0 if all(R) else 1)
asyncio.run(main())
