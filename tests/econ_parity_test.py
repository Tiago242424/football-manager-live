# Server engine parity: the production event log replayed by engine/econ.js (Node, as in the Edge Function) and by index.html
# in Chromium must give the same economy state hash. World logs: tests/data/*.json (export with tools/export_worlds.sql via the Supabase SQL tool).
import asyncio, subprocess, time, sys, os, json, glob, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
SHIM = open(os.path.join(ROOT, 'engine/econ_shim.js')).read()
FN = SHIM[SHIM.index('export function summary'):].replace('export function', 'function')
FAKE = SHIM[SHIM.index('function fakeSb'):SHIM.index('export async function boot')]
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "9301"
    files = sorted(glob.glob(os.path.join(HERE, os.environ.get('DATA', 'data'), '*.json')))
    subprocess.run(["node", os.path.join(ROOT, "tools/build_econ.mjs")], check=True, stdout=subprocess.DEVNULL)
    node = json.loads(subprocess.run(["node", os.path.join(HERE, "econ_parity_node.mjs")] + files, capture_output=True, text=True, check=True).stdout)
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            for f in files:
                rows = json.load(open(f)); code = rows[0]['world']; at = max(int(__import__('datetime').datetime.fromisoformat(r['created_at']).timestamp() * 1000) for r in rows)
                ctx = await b.new_context()
                await ctx.add_init_script("window.__ROWS=" + json.dumps(rows) + ";" + "(()=>{const T=" + str(at) + ";Date.now=()=>T;})();const noop=()=>{};" + FAKE + "window.supabase={createClient:()=>fakeSb(window.__ROWS)};")
                await ctx.route("**/config.js", lambda r: r.fulfill(body='window.FML_CONFIG={url:"http://engine",key:"engine"};', content_type="text/javascript"))
                await ctx.route("**/supabase.min.js", lambda r: r.fulfill(body='', content_type="text/javascript"))
                pg = await ctx.new_page(); pg.set_default_timeout(120000)
                await pg.goto(f"http://localhost:{port}/index.html"); await pg.wait_for_function("window.__online")
                h = await pg.evaluate("async()=>{" + FN + "const O=window.__online; await O._connect(" + json.dumps(code) + "); const s=summary(O.econ(" + str(at) + "),O._world()," + str(at) + "); return stateHash(s);}")
                ok(f"parity {code} ({len(rows)} events)", h == node[code]['hash'], f"browser {h} engine {node[code]['hash']}")
                await ctx.close()
            await b.close()
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed")
asyncio.run(main())
