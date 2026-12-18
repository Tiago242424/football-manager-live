# Button accuracy audit: hit size, coverage, overlap, nested clickables, press-shrink across screens at 1470 and 390.
# Usage: python3 tests/buttons_audit.py [port] [out.json]
import asyncio, subprocess, time, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,12,13,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
SCREENS = ["overview","squad","training","stats","dynamics","medact","market","mkacad","finances","club","grounds","kits","calendar","inbox","skills","lobby"]
AUDIT = r"""(minHit)=>{
 const SEL='button,a[href],[data-o],[role=button],[role=tab],[role=option],[role=switch],summary,label[for],select,input[type=checkbox],input[type=radio],[onclick],.hs,.hotspot,.chip';
 const vw=innerWidth, vh=innerHeight;
 const els=[...document.querySelectorAll(SEL)].filter(e=>{const r=e.getBoundingClientRect(), s=getComputedStyle(e);
   return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'&&s.pointerEvents!=='none'&&!e.closest('[hidden],[aria-hidden=true]')&&r.bottom>0&&r.right>0&&r.top<vh&&r.left<vw&&!e.disabled;});
 const layer=e=>{while(e.parentElement&&e.parentElement!==document.body)e=e.parentElement;return e;};
 const front=document.getElementById('front'); const fOn=front&&front.getBoundingClientRect().height>0&&getComputedStyle(front).display!=='none';
 const top0=els.filter(e=>!(fOn&&layer(e)!==layer(front)&&!e.closest('[role=dialog],.u27-cmd,.pl-toasts')));
 const top=top0.filter(e=>!top0.some(o=>o!==e&&o.contains(e)&&o.matches('button,a[href]')));
 const own=(h,e)=>h&&(h===e||e.contains(h)||(h.closest&&h.closest(SEL)===e));
 const name=e=>(e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+(e.className&&typeof e.className==='string'?'.'+e.className.trim().split(/\s+/).slice(0,2).join('.'):'')+(e.dataset.o?'[o='+e.dataset.o+']':''));
 const out={n:0,small:[],covered:[],overlap:[],nested:[],swallow:[]};
 const reach=(e,cx,cy,dx,dy,lim)=>{let k=0;for(let d=0;d<=lim;d+=1){const x=cx+dx*d,y=cy+dy*d;if(x<0||y<0||x>=vw||y>=vh)break;const h=document.elementFromPoint(x,y);if(own(h,e))k=d;else if(d>2)break;}return k;};
 for(const e of top){out.n++;const r=e.getBoundingClientRect(),cx=r.left+r.width/2,cy=r.top+r.height/2;
  const inv=cx>=0&&cy>=0&&cx<vw&&cy<vh; const h=inv?document.elementFromPoint(cx,cy):null;
  if(inv&&!own(h,e)){out.covered.push(name(e)+' "'+(e.textContent||'').trim().slice(0,16)+'" by '+(h?name(h)+'<'+(h.parentElement?name(h.parentElement):''):'null'));continue;}
  // effective hit extents measured by probing
  const W=reach(e,cx,cy,-1,0,r.width/2+30)+reach(e,cx,cy,1,0,r.width/2+30), H=reach(e,cx,cy,0,-1,r.height/2+30)+reach(e,cx,cy,0,1,r.height/2+30);
  if(Math.min(W,H)<minHit-1)out.small.push(name(e)+' '+Math.round(W)+'x'+Math.round(H)+' "'+(e.textContent||e.getAttribute('aria-label')||'').trim().slice(0,20)+'"');
  if(h&&h!==e){const c=h.closest(SEL);if(c&&c!==e&&e.contains(c))out.nested.push(name(e)+' > '+name(c));
    else if(getComputedStyle(h).pointerEvents!=='none'&&h.tagName==='IMG'&&h.draggable)out.swallow.push(name(e)+' img draggable');}
 }
 for(let i=0;i<top.length;i++)for(let j=i+1;j<top.length;j++){const a=top[i],b=top[j];if(a.contains(b)||b.contains(a))continue;const p=a.getBoundingClientRect(),q=b.getBoundingClientRect();
  const w=Math.min(p.right,q.right)-Math.max(p.left,q.left),hh=Math.min(p.bottom,q.bottom)-Math.max(p.top,q.top);if(w>2&&hh>2)out.overlap.push(name(a)+' x '+name(b));}
 return out;}"""
async def login(A, port):
    await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
    await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(3000)
async def go(A, s):
    await A.evaluate("(o)=>{const f=document.getElementById('front');const t=document.createElement('button');t.dataset.o=o;t.hidden=true;f.prepend(t);t.click();t.remove();}", s); await A.wait_for_timeout(1300)
async def press_probe(A):
    # press each of a sample of buttons near the edge: pointerdown 2px inside the right edge, pointerup at same point; did click land on the element?
    return await A.evaluate("""async()=>{const bs=[...document.querySelectorAll('#front button[data-o], #front .go, #front .cgo')].filter(b=>{const r=b.getBoundingClientRect();return r.width>30&&r.top>0&&r.bottom<innerHeight}).slice(0,40);
      const s=document.createElement('style');s.textContent='*{transition-duration:0s!important}';document.head.append(s);let miss=[];
      for(const b of bs){const r=b.getBoundingClientRect();const x=r.right-1.5,y=r.top+r.height/2;b.classList.add('__probe');
        // emulate :active by checking the computed scale/transform after forcing the class used by the guard
        const h0=document.elementFromPoint(x,y);if(!(h0===b||b.contains(h0)))continue;
        b.toggleAttribute('data-pressing',true);const st=[...document.styleSheets];}
      s.remove();return miss}""")
async def run(port, vw, vh, minhit):
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": vw, "height": vh}, has_touch=vw < 500)
        for s in (MOCK, PIN, SHIFT): await ctx.add_init_script(s)
        A = await ctx.new_page(); A.set_default_timeout(120000); await login(A, port); res = {}
        cdp = await ctx.new_cdp_session(A)
        for s in SCREENS:
            await go(A, s); r = await A.evaluate(AUDIT, minhit)
            # press shrink: force :active on top clickables via CDP and measure rect change
            r["shrink"] = await press_shrink(A, cdp)
            res[s] = r
        await b.close(); return res
async def press_shrink(A, cdp):
    doc = await cdp.send("DOM.getDocument", {"depth": 0}); await cdp.send("CSS.enable")
    q = await cdp.send("DOM.querySelectorAll", {"nodeId": doc["root"]["nodeId"], "selector": "#front button:not([disabled]), #front [data-o]"})
    out = []
    for nid in q["nodeIds"][:60]:
        try:
            bm = await cdp.send("DOM.getBoxModel", {"nodeId": nid})
        except Exception: continue
        b0 = bm["model"]["border"]; w0 = b0[2]-b0[0]
        if w0 <= 0: continue
        await cdp.send("CSS.forcePseudoState", {"nodeId": nid, "forcedPseudoClasses": ["active"]})
        await A.wait_for_timeout(5)
        w1 = await A.evaluate("()=>0")
        bm1 = await cdp.send("DOM.getBoxModel", {"nodeId": nid}); b1 = bm1["model"]["border"]
        await cdp.send("CSS.forcePseudoState", {"nodeId": nid, "forcedPseudoClasses": []})
        if (b1[2]-b1[0]) < w0 - 0.5:
            d = await cdp.send("DOM.describeNode", {"nodeId": nid}); out.append(d["node"].get("attributes", [])[:4])
    return out
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "9731"; outp = sys.argv[2] if len(sys.argv) > 2 else "/tmp/btn_audit.json"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        R = {"desktop": await run(port, 1470, 920, 40), "phone": await run(port, 390, 844, 44)}
    finally: srv.terminate()
    json.dump(R, open(outp, "w"), indent=1)
    for k, v in R.items():
        t = {m: sum(len(x[m]) for x in v.values()) for m in ("small", "covered", "overlap", "nested", "swallow", "shrink")}; t["clickables"] = sum(x["n"] for x in v.values())
        print(k, t)
asyncio.run(main())
