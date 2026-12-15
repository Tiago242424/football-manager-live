import os
# Sync regression test: A misses B's live push, then A sends its own event. A must still get B's event, and in server order.
import asyncio, subprocess, time, json, sys
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'full_online_test.py')).read(); MOCK=src.split('MOCK = r"""')[1].split('"""')[0]
R=json.load(open('/tmp/replay/rows.json'))
for i,r in enumerate(R): r['id']=i+1
rows=json.dumps(R)
DROP=r"""(()=>{const _BC=window.BroadcastChannel, d=Object.getOwnPropertyDescriptor(_BC.prototype,'onmessage');
 window.BroadcastChannel=function(n){const b=new _BC(n); if(n==='mockdb') Object.defineProperty(b,'onmessage',{set(f){d.set.call(b,ev=>{if(!window.__drop)f(ev)})},get(){return d.get.call(b)}}); return b;}; })();"""
def init(uid, drop): return (DROP if drop else '')+MOCK+"\nif(!localStorage.getItem('mockdb'))localStorage.setItem('mockdb',%s);sessionStorage.setItem('fml-uid','%s');sessionStorage.setItem('fml-name','P');sessionStorage.setItem('fml-last','FJNDU9');"%(json.dumps(rows),uid)
from playwright.async_api import async_playwright
import _settle
async def main():
    port=sys.argv[1] if len(sys.argv)>1 else "8775"
    srv=subprocess.Popen(["python3","-m","http.server",port,"--directory",os.path.dirname(os.path.dirname(os.path.abspath(__file__)))],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
    fails=0
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch(); ctx=await b.new_context()
            A=await ctx.new_page(); await A.add_init_script(init('1rfe27l5',True))
            B=await ctx.new_page(); await B.add_init_script(init('1rfe27l5',False))
            for pg in (A,B): pg.on('pageerror',lambda e:print('ERR',e))
            for pg in (A,B): await pg.goto(f"http://localhost:{port}/index.html?league=FJNDU9"); await pg.fill("#oname","P"); await pg.click("[data-o=join] >> visible=true"); await pg.wait_for_timeout(3000)
            codes=[await pg.evaluate("window.__online.code") for pg in (A,B)]; print('connected to',codes)
            if codes!=['FJNDU9','FJNDU9']: print('FAIL pages did not connect'); sys.exit(1)
            await A.evaluate("window.__drop=true")
            await B.evaluate("window.__online._emit('chat',{text:'from B'})"); await B.wait_for_timeout(1500)
            await A.evaluate("window.__online._emit('chat',{text:'from A'})"); await A.wait_for_timeout(500)
            await A.evaluate("window.__drop=false")
            await A.wait_for_timeout(26000)   # one poll
            ca=await A.evaluate("window.__online.state.chat.map(c=>c.text)"); cb=await B.evaluate("window.__online.state.chat.map(c=>c.text)")
            ok1 = 'from B' in ca; ok2 = ca==cb
            print(('PASS' if ok1 else 'FAIL'),'A has the event it missed live', ca); print(('PASS' if ok2 else 'FAIL'),'A and B hold the same chat in the same order', cb)
            if not ok1: print('DEBUG A', await A.evaluate('window.__online._dbg'))
            if not ok1: print('DEBUG pull', await A.evaluate("window.__online._pull().then(()=>'ok '+window.__online.state.chat.map(c=>c.text),e=>'error '+e.message)"))
            if not ok1: print('DEBUG rows', await A.evaluate("JSON.parse(localStorage.getItem('mockdb')).slice(-4).map(r=>[r.id,r.data.type,r.data.text||'',r.created_at])"), 'now', await A.evaluate("new Date().toISOString()"))
            fails += (not ok1)+(not ok2)
            await b.close()
    finally: srv.terminate()
    sys.exit(1 if fails else 0)
asyncio.run(main())
