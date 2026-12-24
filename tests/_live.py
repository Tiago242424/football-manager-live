# A live match for the tests: found a club before tonight's round, enter the match, move the clock on. from _live import live, clock
from _open import game
SHIFT = "ms=>{const d=Date.now;Date.now=()=>d.call(Date)+ms}"
async def clock(g, minutes): await g.A.evaluate(SHIFT, int(minutes * 60000))
async def enter(g):   # sits in the dugout for the club's next match, a minute before kick-off; returns its id
    r = await g.A.evaluate("""()=>{const X=FMFeatX,c=X.myClub(),M=Object.values(X.S().matches).filter(M=>!M.result&&(M.h===c||M.a===c)&&M.kickoff>X.now()).sort((a,b)=>a.kickoff-b.kickoff)[0];return [M.mid,M.kickoff-X.now()]}"""); await clock(g, r[1] / 60000 - .4); await g.go("enter", 1500, mid=r[0]); return r[0]
async def play(g, tomin, wait=60):   # runs the league's clock until the shown match has reached this minute (or its end)
    for _ in range(wait):
        t = await g.A.evaluate("()=>{const m=__fm.m;return m?[m.time/60,m.phase]:[0,'']}")
        if t[1] == "full" or t[0] >= tomin: return t
        real = await g.A.evaluate("()=>(Date.now()-__online.match.kickoff)/60000"); need = tomin / 4.5 + (1 if tomin > 45 else 0) + .3
        if real < need: await clock(g, need - real)
        await g.A.wait_for_timeout(1000)
    return t
