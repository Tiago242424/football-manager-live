import asyncio, subprocess, time, json
ROOT=__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))); T=ROOT+"/tests"
exec(open('/tmp/live.py').read().split("from playwright")[0].split("ROOT=")[0])
MOCK=open(T+"/full_online_test.py").read().split('MOCK = r"""')[1].split('"""')[0]; PIN=open(T+"/fair_test.py").read().split('PIN = "')[1].split('"\n')[0]
src=open('/tmp/live.py').read(); SEED=None
exec(src[src.index("K=["):src.index("from playwright")])
from playwright.async_api import async_playwright
JS="""async ([n,o])=>{const O=window.__online,S=O.state; const ms=Object.values(S.matches).filter(M=>M.round===0&&M.season===0).slice(0,n); const R=[];
 for (const M of ms){ const m=O._mm(M,o); let k=0, smp=0, comp=[0,0], dep=0, wid=0, near=0, clump=0, still=0, bspd=0, dead=0, sprint=0, own=0, ownCh=0, lastOwn=null, gaps=0, gapN=0, offball=0, offN=0;
  const prev={}; while(m.phase!=='full' && k++<400000){ m.step(); if(k%25) continue; smp++;
    const live=m.phase==='play'||m.phase==='live'; if(!live){dead++; continue;}
    const b=m.ball; bspd+=Math.hypot(b.vx,b.vy);
    for (const t of [0,1]) { const P=m.players.filter(p=>p.team===t&&!p.off&&p.role!=='GK'); const xs=P.map(p=>p.x), ys=P.map(p=>p.y); dep+=Math.max(...xs)-Math.min(...xs); wid+=Math.max(...ys)-Math.min(...ys);
      // clumping: pairs of teammates closer than 4 m
      for (let i=0;i<P.length;i++) for (let j=i+1;j<P.length;j++) if (Math.hypot(P[i].x-P[j].x,P[i].y-P[j].y)<4) clump++;
      // line gaps: distance between back line and front line along x vs typical
    }
    const all=m.players.filter(p=>!p.off); near+=all.filter(p=>Math.hypot(p.x-b.x,p.y-b.y)<10).length;
    for (const p of all){ const q=prev[p.id]; if(q){ const v=Math.hypot(p.x-q[0],p.y-q[1])/(25/50); if(v<0.3) still++; if(v>7) sprint++; offball+= v; offN++; } prev[p.id]=[p.x,p.y]; }
    const ow=m.owner; if(ow!==lastOwn){ if(ow!=null) ownCh++; lastOwn=ow; } }
  const st=m.stats; const L=smp-dead;
  R.push({score:m.score, phase:m.phase, passes:st.passes, ok:st.passesOk, shots:st.shots, xg:st.xg.map(x=>+x.toFixed(2)), poss:st.poss, dribbles:st.dribbles, crosses:st.crosses, fouls:st.fouls,
    deadPct:+(dead/smp*100).toFixed(1), depth:+(dep/L/2).toFixed(1), width:+(wid/L/2).toFixed(1), nearBall:+(near/L).toFixed(2), clumpPairs:+(clump/L).toFixed(2), stillPct:+(still/offN*100).toFixed(1), sprintPct:+(sprint/offN*100).toFixed(1), avgSpeed:+(offball/offN).toFixed(2), ballSpeed:+(bspd/L).toFixed(1), possChangesPerMin:+(ownCh/(L*0.5/60)).toFixed(2)}); }
 return JSON.stringify(R);}"""
async def main():
    srv=subprocess.Popen(["python3","-m","http.server","8941","--directory",ROOT],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(); await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SEED)
        A=await ctx.new_page(); await A.goto("http://localhost:8941/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname","Tiago")
        await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(3000); A.set_default_timeout(900000)
        import sys
        print(await A.evaluate(JS, [40, json.loads(sys.argv[1]) if len(sys.argv)>1 else {}]))
        await b.close()
    srv.kill()
asyncio.run(main())
