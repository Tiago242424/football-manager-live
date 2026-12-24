# The teams come out: in 3D, from above, never late, never touching the match; the free camera; the line-ups fill the screen.
import asyncio, sys, os; sys.path.insert(0, os.path.dirname(__file__))
from _open import game
from _live import clock
ok = bad = 0
def check(n, v, x=""):
    global ok, bad; ok += bool(v); bad += not v; print(("ok   " if v else "FAIL ") + n, x if not v else "")
PL = "()=>JSON.stringify([__fm.m.time,__fm.m.tick||0,__fm.m.players.map(p=>[p.x,p.y,p.vx,p.vy])])"
async def enter(a, g, mins=2):
    r = await a.evaluate("()=>{const X=FMFeatX,M=Object.values(X.S().matches).filter(M=>M.ct).sort((a,b)=>a.kickoff-b.kickoff)[0];return [M.mid,M.kickoff-X.now()]}"); await clock(g, r[1] / 60000 - mins); await g.go("enter", 800, mid=r[0])
def opts(q, d3): return ["try{localStorage.setItem('fm-st3q','%s');localStorage.setItem('fm-st3d','%s');localStorage.setItem('fm-st3d-v','td')}catch(e){}" % (q, d3)]
async def main():
    for q, d3, name in (("med", "0", "2D view"), ("low", "1", "low quality")):
        async with game(1280, 720, gl=True, now="2026,11,24,15,0", init=opts(q, d3)) as g:
            a = g.A; await enter(a, g)
            await a.wait_for_function("()=>__walk2d.on", timeout=120000); b0 = await a.evaluate(PL)
            r = await a.evaluate("()=>{const x=__walk2d.x,f=__fm.m.players.map(p=>[p.x,p.y,0,0,p.team,p.num,p.off,p.role,0,p.name]),A=x.place(0,f),B=x.place(x.OUT-.5,f),C=x.place(x.DUR+1,f);return {out:A.every(q=>q[1]<0),line:B.every(q=>Math.abs(q[1]-8)<.01)&&new Set(B.map(q=>q[0].toFixed(2))).size===22,end:C.every((q,i)=>Math.hypot(q[0]-f[i][0],q[1]-f[i][1])<.01),same:f.every((q,i)=>q[0]===__fm.m.players[i].x),dur:x.DUR}}")
            check(name + ": all start in the tunnel", r["out"]); check(name + ": all stand in line", r["line"]); check(name + ": all end where the match starts", r["end"], r); check(name + ": short enough", r["dur"] < 32, r["dur"])
            await a.evaluate("()=>__walk2d.set(__walk2d.x.IN+3)"); await a.wait_for_timeout(1500); check(name + ": names on screen", await a.evaluate("()=>!!document.querySelector('#walkui .wup b')&&document.querySelector('#walkui .wup b').textContent.length>1"))
            check(name + ": the match is untouched", b0 == await a.evaluate(PL)); check(name + ": the line-ups wait", await a.evaluate("()=>!document.querySelector('#intro.on')"))
            await a.click("#st3skip"); await a.wait_for_timeout(1500); check(name + ": skip ends it for good", await a.evaluate("()=>!__walk2d.on&&!Stadium.walking&&!document.getElementById('walkui')"))
            await a.wait_for_function("()=>document.querySelector('#intro.on .lu-open')", timeout=60000); await a.wait_for_timeout(500); check(name + ": the line-ups fill the screen", await a.evaluate("()=>{const r=document.querySelector('.lu-open').getBoundingClientRect(),t=document.querySelector('.lu-team').getBoundingClientRect();return r.height===innerHeight&&t.top===0&&t.height===innerHeight}"))
            check(name + ": no errors", not g.errs, g.errs[:2])
    async with game(1280, 720, gl=True, now="2026,11,24,15,0", init=opts("med", "0")) as g:
        a = g.A; await enter(a, g, .3); await a.wait_for_timeout(5000); check("no walk-out just before kick-off", await a.evaluate("()=>!__walk2d.on"))
    async with game(1280, 720, gl=True, now="2026,11,24,15,0", init=opts("med", "1")) as g:
        a = g.A; await enter(a, g, 14); await a.wait_for_function("()=>Stadium._walk", timeout=300000); b0 = await a.evaluate(PL); check("3D: only one walk-out at a time", await a.evaluate("()=>!__walk2d.on"))
        await a.evaluate("()=>Stadium._walk.set(-3)"); await a.wait_for_timeout(3000); check("3D: fireworks at night", await a.evaluate("()=>{const d=Stadium._party&&Stadium._party.dbg();return !!d&&d.slot>1}"))
        await a.evaluate("()=>Stadium._walk.set(8)"); await a.wait_for_timeout(2500); check("3D: the match is untouched", b0 == await a.evaluate(PL))
        await a.click("#st3skip"); await a.wait_for_timeout(2500); check("3D: skip ends it, none from above after it", await a.evaluate("()=>!Stadium._walk&&!__walk2d.on"))
        await a.evaluate("()=>Stadium.free(true)"); await a.wait_for_function("()=>Stadium.camera.pos[1]<45", timeout=60000); c = await a.evaluate("()=>[Stadium.mode,Stadium.camera.pos]"); check("free camera is on and low", c[0] == "free" and c[1][1] < 45, c)
        await a.evaluate("()=>{const i=document.querySelector('#intro .iskip');i&&i.click()}"); await a.keyboard.press("Escape"); await a.wait_for_timeout(2500); check("Esc goes back to the roof", await a.evaluate("()=>!Stadium.freeOn&&Stadium.mode==='overhead'"))
        check("3D: no errors", not g.errs, g.errs[:2])
    print(f"{ok} passed, {bad} failed"); sys.exit(bad > 0)
asyncio.run(main())
