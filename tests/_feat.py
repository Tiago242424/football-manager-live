# Opens the game inside the features test's league (tests/fixtures/features_league.json.gz, made by tests/features_league.mjs): 9 rounds played, three managers, transfers, chat.
import contextlib, gzip, json, os
from _open import game, HERE
FIX = os.environ.get("FEAT_LEAGUE", os.path.join(HERE, "fixtures", "features_league.json.gz"))
def league(path=FIX):
    with (gzip.open if path.endswith(".gz") else open)(path, "rt", encoding="utf-8") as f: return json.load(f)
INIT = "(()=>{const D=%s; if(!localStorage.getItem('mockdb')) localStorage.setItem('mockdb',JSON.stringify(D.rows)); sessionStorage.setItem('fml-uid',D.uid); sessionStorage.setItem('fml-last',D.code); localStorage.setItem('fml-tut','1'); localStorage.setItem('fml-reveal:'+D.code+':'+D.uid,'1'); const n=Date.now(); const d=Date.now; Date.now=()=>d()-n+D.now+(window.__adv||0);})();"
@contextlib.asynccontextmanager
async def feat(w=1470, h=920, gl=False, path=FIX, now=None, init=()):
    D = league(path); files = D.pop("files", {}); D["now"] = now or D["now"] + 60000
    async with game(w, h, gl=gl, club=False, now="2026,11,22,13,0", init=(INIT % json.dumps(D), *init)) as g:
        await g.A.evaluate("""async F=>{ await new Promise((ok,no)=>{const r=indexedDB.open('fml-feat',1); r.onupgradeneeded=()=>r.result.createObjectStore('files'); r.onsuccess=()=>{const t=r.result.transaction('files','readwrite'),s=t.objectStore('files'); for(const k in F) s.put(F[k],k); t.oncomplete=()=>{r.result.close(); ok();};}; r.onerror=no;}); }""", files)
        await g.A.evaluate("c=>__online._connect(c)", D["code"]); await g.go("overview", 900)
        for t in ("^Skip$", "Go to my office", "^Later$", "Not now"): await g.A.evaluate("r=>{const b=[...document.querySelectorAll('button')].find(e=>e.getClientRects().length&&new RegExp(r).test(e.textContent.trim())); b&&b.click()}", t)
        await g.quiet(); g.D = D; yield g
