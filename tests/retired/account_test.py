import os
# Accounts: sign up on one device, sign in on another, get the same identity and league back. Uses a stand-in auth service.
import asyncio, subprocess, time, json, sys
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'full_online_test.py')).read(); MOCK=src.split('MOCK = r"""')[1].split('"""')[0]
FAKE=r"""window.FML_CONFIG=Object.assign({},window.FML_CONFIG,{tabIdentity:false});
(()=>{const _cc=window.supabase.createClient; window.supabase.createClient=(u,k)=>{const c=_cc(u,k), from=c.from.bind(c);
 const keep=r=>{ if(r.session) localStorage.setItem('fakesess',JSON.stringify(r.session)); return {data:{session:r.session||null,user:r.session?r.session.user:null},error:r.error||null}; };
 c.auth={getSession:async()=>({data:{session:JSON.parse(localStorage.getItem('fakesess')||'null')}}),
  signUp:async({email,password})=>keep(await window.__auth('signup',email,password)), signInWithPassword:async({email,password})=>keep(await window.__auth('signin',email,password)),
  signOut:async()=>{localStorage.removeItem('fakesess');return {error:null}}};
 const P={select(){return P}, eq(k,v){P._id=v;return P}, maybeSingle(){return window.__prof('get',P._id)},
  insert(o){return {then:(ok,no)=>window.__prof('insert',o).then(ok,no)}}, update(p){return {eq:(k,v)=>({then:(ok,no)=>window.__prof('update',{id:v,p}).then(ok,no)})}}};
 c.from=t=>t==='fml_profiles'?P:from(t); return c;};})();"""
USERS={}; PROF={}
async def auth(kind,email,pw):
    if kind=='signup':
        if email in USERS: return {'error':{'message':'User already registered'}}
        USERS[email]={'pw':pw,'id':'u-%d'%len(USERS)}
    elif email not in USERS or USERS[email]['pw']!=pw: return {'error':{'message':'Invalid login credentials'}}
    return {'session':{'user':{'id':USERS[email]['id'],'email':email}}}
async def prof(op,arg):
    if op=='get': p=PROF.get(arg); return {'data':p,'error':None}
    if op=='insert':
        if any(v['uid']==arg['uid'] for v in PROF.values()): return {'error':{'code':'23505','message':'duplicate'}}
        PROF[arg['user_id']]=dict(arg,last=None); return {'error':None}
    if op=='update': PROF[arg['id']].update(arg['p']); return {'error':None}
from playwright.async_api import async_playwright
import _settle
res=[]
def ck(n,ok,extra=''): res.append(ok); print(('PASS' if ok else 'FAIL'),n,extra,flush=True)
async def main():
    port=sys.argv[1] if len(sys.argv)>1 else "8792"
    srv=subprocess.Popen(["python3","-m","http.server",port,"--directory",os.path.dirname(os.path.dirname(os.path.abspath(__file__)))],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch()
            async def device():
                ctx=await b.new_context(viewport={'width':390,'height':844}); await ctx.expose_function('__auth',auth); await ctx.expose_function('__prof',prof)
                await ctx.add_init_script(MOCK+"\n"+FAKE); pg=await ctx.new_page(); pg.on('pageerror',lambda e:print('ERR',e)); return pg
            url=f"http://localhost:{port}/index.html"
            D1=await device(); await D1.goto(url); await D1.click("[data-o=open] >> visible=true")
            u1=await D1.evaluate("localStorage.getItem('fml-uid')")
            ck('signed-out panel shown', await D1.locator('#aemail').count()==1)
            await D1.fill('#aemail','tiago@example.com'); await D1.fill('#apass','123'); await D1.click('[data-o=signup]'); await D1.wait_for_selector('.acmsg')
            await D1.wait_for_function("()=>(document.querySelector('.acmsg')||{}).textContent?.includes('at least 6')"); ck('short password explained', True)
            await D1.wait_for_timeout(500)
            await D1.fill('#aemail','tiago@example.com'); await D1.fill('#apass','secret99'); await D1.click('[data-o=signup]')
            await D1.wait_for_selector('[data-o=signout]')
            ck('account created and linked to this phone\'s club', PROF.get('u-0',{}).get('uid')==u1, str(PROF))
            await D1.fill('#oname','Tiago'); await D1.click('[data-o=play] >> visible=true'); await D1.wait_for_timeout(2500)
            code=await D1.evaluate("window.__online.code"); await D1.wait_for_timeout(500)
            ck('league saved to the account', PROF['u-0'].get('last')==code and bool(code), f"{code} {PROF['u-0'].get('last')}")
            await D1.screenshot(path='/tmp/acct_d1.png')
            D2=await device(); await D2.goto(url)
            ck('new phone starts with a different identity', await D2.evaluate("localStorage.getItem('fml-uid')")!=u1)
            await D2.click("[data-o=open] >> visible=true"); await D2.fill('#aemail','tiago@example.com'); await D2.fill('#apass','wrongpass'); await D2.click('[data-o=signin]')
            ck('wrong password explained', 'Wrong email or password' in (await D2.locator('.acmsg').inner_text()))
            await D2.wait_for_timeout(500)
            await D2.fill('#aemail','tiago@example.com'); await D2.fill('#apass','secret99'); await D2.click('[data-o=signin]'); await D2.wait_for_selector('[data-o=signout]')
            await D2.screenshot(path='/tmp/acct_signedin.png')
            ck('sign-in on the new phone brings the same identity', await D2.evaluate("localStorage.getItem('fml-uid')")==u1)
            await D2.click('[data-f=title]'); await D2.wait_for_timeout(300)
            ck('"Back to league" appears on the new phone', await D2.locator(f'text=Back to league {code}').count()==1)
            await D2.reload(); await D2.wait_for_timeout(1500)
            ck('stays signed in after reload', await D2.locator(f'text=Back to league {code}').count()==1)
            db=await D1.evaluate("localStorage.getItem('mockdb')"); await D2.evaluate("d=>localStorage.setItem('mockdb',d)", db)   # the two test devices share one server
            await D2.click(f'text=Back to league {code}'); await D2.wait_for_timeout(2500)
            ck('club is back on the new phone', await D2.evaluate("window.__online.state.owner")==u1 and await D2.evaluate("window.__online.code")==code)
            await D2.click("[data-o=leave]") if await D2.locator("[data-o=leave]").count() else None
            await D2.goto(url); await D2.click("[data-o=open] >> visible=true"); await D2.click('[data-o=signout]'); await D2.wait_for_selector('#aemail')
            ck('sign out gives this phone a fresh identity', await D2.evaluate("localStorage.getItem('fml-uid')")!=u1)
            await D2.screenshot(path='/tmp/acct_d2.png')
            await b.close()
    finally: srv.terminate()
    print(f"{sum(res)}/{len(res)} passed"); sys.exit(0 if all(res) else 1)
asyncio.run(main())
