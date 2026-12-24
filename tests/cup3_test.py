# The continental cup with the top three of every league of twenty: the field, the draw, that the season under way is untouched, and the name a player gives the cup.
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _open import game
R = []
def ok(n, c, x=""): R.append(bool(c)); print("PASS" if c else "FAIL", n, x, flush=True)
async def main():
    async with game(1470, 900) as g:
        ev = g.A.evaluate
        r = await ev("""()=>{const C=FMCt.core,out={bad:0,two:0,dup:0,size:0,n:0,old:0};for(let s=1;s<=400;s++){const seed=(s*2654435761)>>>0,L=Array.from({length:15},(_,i)=>({id:i*6+s%5,rating:10.6+((i*37+s*11)%17)/10,name:'c'+i})),F=C.field(seed,1,L,32),D=C.draw(F,seed,1);out.n++;
          if(F.home!==2||F.clubs.length!==32)out.size++;const all=D.groups.flat();if(new Set(all).size!==32||all.some(x=>x==null))out.dup++;for(const gr of D.groups){const cc={};gr.forEach(id=>{const c=F.by[id].cc;cc[c]=(cc[c]||0)+1});for(const k in cc)if(cc[k]>(k==='POR'?2:1))out.bad++;if(cc.POR>2)out.two++}
          const L8=L.slice(0,8),F8=C.field(seed,0,L8,32),D8=C.draw(F8,seed,0);if(F8.home!==1||D8.groups.some(gr=>gr.filter(id=>id>=0).length>1))out.old++}return out}""")
        ok("400 draws with 15 qualified clubs: 32 clubs, nobody twice, at most two of our league in a group, no two from one country abroad", r["n"] == 400 and r["bad"] == 0 and r["dup"] == 0 and r["size"] == 0, str(r))
        ok("with one club a group the old rule holds", r["old"] == 0)
        # a second season, seen by a copy of the league
        r = await ev("""()=>{const S=__online.state,b=FMCt.debug.comp(0),f0=JSON.stringify(b.F.pots);const s1={n:1,at:FMCt.T3_T+864e5,kickoffs:S.seasons[0].kickoffs.map(k=>k+60*864e5)};S.seasons.push(s1);let q=null,e='';try{const c=FMCt.debug.comp(1),X=window.FMFeatX;const top=[0,1,2,3,4].flatMap(d=>X.standings(0,null,d).slice(0,3).map(x=>x.i)).sort((a,b)=>a-b);q=[JSON.stringify(c.F.clubs.map(x=>x.id).filter(i=>i>=0).sort((a,b)=>a-b))===JSON.stringify(top),top.length,c.F.clubs.length];s1.at=FMCt.T3_T-1;S.raw.push&&0}catch(x){e=String(x)}S.seasons.pop();return [q,e,JSON.stringify(FMCt.debug.comp(0).F.pots)===f0]}""")
        ok("season two is drawn from the top three of each of the five leagues", r[0] and r[0][0] and r[0][1] == 15 and r[0][2] == 32, str(r)); ok("the season under way keeps its field", r[2])
        await g.go("ctcup", 1200); a = await ev("()=>[document.querySelector('.fmsub .fmclub')?.textContent, FMCt.NAME]"); await g.A.click("[data-o=ctname]"); await g.A.fill("#ctnm", "Mates <b>Cup"); await g.A.click("[data-o=ctnameok]"); await g.A.wait_for_timeout(500)
        b = await ev("()=>[FMCt.NAME, document.getElementById('front').innerText.includes('Mates bCup'), JSON.stringify(__online.state).includes('Mates'), FMCt.label({ct:{stage:'GA'}})]")
        ok("the player's own name for the cup is shown, cleaned, and never sent", a[1] == "Taça Atlântica" and b[0] == "Mates bCup" and b[1] and not b[2] and b[3].startswith("Mates bCup"), str([a, b]))
        await g.A.click("[data-o=ctname]"); await g.A.fill("#ctnm", ""); await g.A.click("[data-o=ctnameok]"); ok("empty brings the game's own name back", await ev("()=>FMCt.NAME") == "Taça Atlântica"); ok("no page errors", not g.errs, str(g.errs[:3]))
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
