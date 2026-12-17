# Body of tests/audit_test.py (exec'd there): matches, youth auction, transfers and the feature sweep. Helpers come from audit_test.py.
DAY = 864e5
YS2 = '--ys' in sys.argv
CL = "const O=window.__online,E=O.econ(Date.now()),W=O._world(),N=W.clubs.map(x=>x.name),T=N.indexOf('Atlético Ribeira'),M=N.indexOf('Sporting Douro'),C=window.Career;"

async def body(PT, PM, ctx, b, url, errs, shot, adv, ev, go):
    PG = {"T": PT, "M": PM}
    cT, cM = await ev(PT, f"()=>{{{CL} return [T,M]}}")
    uT = await ev(PT, "()=>sessionStorage.getItem('fml-uid')"); uM = await ev(PM, "()=>sessionStorage.getItem('fml-uid')")
    INFO["clubs"] = [cT, cM]; INFO["same_world"] = INFO.get("code") == INFO.get("codeM")
    rec("join: both managers in one world", INFO["same_world"] and cT >= 0 and cM >= 0, f"{INFO.get('code')} {INFO.get('codeM')} {cT} {cM}")
    # balance flags
    bal = INFO["balance"]; n85 = [c for c in bal["clubs"] if c["n85"]]
    rec("squads balanced (spread <= 1.5, no 85+ starters)", bal["spread"] <= 1.5 and not n85, f"spread {bal['spread']:.2f}, clubs with 85+: {[(c['n'], c['top']) for c in n85][:5]}")
    async def at(t):   # move both clocks so Date.now() is t
        await asyncio.gather(*[pg.evaluate("t=>{window.__adv+=t-Date.now()}", t) for pg in (PT, PM)])
    async def now(): return await ev(PT, "()=>Date.now()")
    # matches nobody here plays are marked so settle skips them (2 cores; a match takes ~20-60 s to replay); kept ones settle through the app's own path
    KEEP = "k=>{window.__keep=new Set(k); clearInterval(window.__skipT); const f=()=>{const S=window.__online._S(); for (const M of Object.values(S.matches)) if(!M.result&&!window.__keep.has(M.mid)&&!M.err) M.err='audit-skip';}; f(); window.__skipT=setInterval(f,300);}"
    for pg in (PT, PM): await ev(pg, KEEP, [])
    def newerr(n0): return [e for e in errs[n0:] if "track" not in e]
    # ---------------- feature sweep (run at five checkpoints) ----------------
    SCREENS = ["overview", "squad", "sheet", "training", "market", "finances", "club", "inbox", "calendar", "stats", "skills", "world", "cup", "fllobby", "mkmsg", "mkacad", "grounds", "kits", "pro", "office"]
    async def open_screen(pg, o):
        n0 = len(errs)
        loc = pg.locator(f"[data-o={o}] >> visible=true")
        try:
            if await loc.count(): await loc.first.click(timeout=5000)
            else: await go(pg, o)
        except Exception as x: return False, "click: " + str(x)[:120]
        await pg.wait_for_timeout(700)
        txt = await ev(pg, "()=>document.getElementById('front').innerText")
        bad = [w for w in ("undefined", "NaN", "[object Object]") if w in txt]
        ne = newerr(n0); return (len(txt) > 80 and not bad and not ne), f"len {len(txt)} bad {bad} errs {ne[:1]}"
    sweep_n = [0]
    async def sweep():
        k = sweep_n[0]; sweep_n[0] += 1; who = "T" if k % 2 == 0 else "M"; pg = PG[who]; other = PM if pg is PT else PT; c = cT if who == "T" else cM
        try:
            # notifications: unread badge reflects new events
            r = await ev(pg, "()=>[...document.querySelectorAll('[data-o=inbox],[data-o=mkmsg]')].map(b=>b.textContent.trim()).join(' | ')")
            rec("notifications: unread count on Inbox/Messages", any(ch.isdigit() for ch in r), f"{who} '{r[:80]}'")
        except Exception as x: rec('harness error: notifications', False, str(x)[:200])
        try:
            for o in SCREENS:
                okk, note = await open_screen(pg, o); rec("screen: " + o, okk, f"{who} {note}"); await shot(pg, "screen-" + o, okk)
        except Exception as x: rec('harness error: screens', False, str(x)[:200])
        try:
            # inbox has items
            r = await ev(pg, "()=>{const O=window.__online;try{const I=O._ib? null:null; return document.getElementById('front').innerText.length}catch(x){return -1}}")
            await open_screen(pg, "inbox"); n = await pg.locator("#front .ibrow, #front [data-o=icat], #front .ib li, #front .inb").count()
            rec("inbox: items listed", n > 0, f"{who} rows {n}")
        except Exception as x: rec('harness error: inbox has items', False, str(x)[:200])
        try:
            # lobby chat: say + the other device sees it + react
            n0 = len(errs); txt = f"audit msg {k} from {who}"
            await ev(pg, "t=>window.__online._emit('say',{room:'market',text:t})", txt); await other.wait_for_timeout(1800)
            seen = await ev(other, "t=>(window.__online.state.soc.say||[]).some(m=>m.text===t)", txt)
            rec("chat lobby: message reaches the other manager", seen and not newerr(n0), f"{who} seen={seen}")
            r = await ev(other, "async t=>{const O=window.__online,m=O.state.soc.say.find(m=>m.text===t); if(!m) return 'no msg'; await O._emit('react',{msg:m.u+':'+m.at,e:'👍'}); return JSON.stringify(O.state.soc.react?Object.keys(O.state.soc.react).length:Object.keys(O.state.soc).join(','))}", txt)
            rec("chat lobby: reaction", r != "no msg", str(r)[:120])
        except Exception as x: rec('harness error: lobby chat: say + the other device sees ', False, str(x)[:200])
        try:
            # DM both ways
            to = uM if who == "T" else uT; dtxt = f"dm {k} {who}"
            await ev(pg, "a=>window.__online._emit('dm',{to:a[0],text:a[1]})", [to, dtxt]); await other.wait_for_timeout(1800)
            seen = await ev(other, "t=>{const O=window.__online,E=O.econ(Date.now()); return JSON.stringify(E.mk).includes(t)||JSON.stringify(O.state.soc).includes(t)||O._events().some(e=>e.text===t)}", dtxt)
            rec("DM: message reaches the other manager", seen, who)
        except Exception as x: rec('harness error: DM both ways', False, str(x)[:200])
        try:
            # training: one drill, cash/form recorded on both devices
            r = await ev(pg, f"async c=>{{{CL} const n=(E.log||[]).length, f0=E.squads[c].reduce((s,i)=>s+E.form(i)[0],0); await O._emit('train',{{drill:{k % 3}}}); const E2=O.econ(Date.now()); return [f0, E2.squads[c].reduce((s,i)=>s+E2.form(i)[0],0)]}}", c)
            rec("training: drill changes form", r[0] != r[1], f"{who} form {r}")
        except Exception as x: rec('harness error: training: one drill, cash/form recorded ', False, str(x)[:200])
        try:
            # tactics: team sheet formation saved and seen by the other device
            fm = ["4-4-2", "4-3-3", "3-5-2", "4-2-3-1", "5-3-2"][k % 5]
            r = await ev(pg, f"async a=>{{{CL} const c=a[0]; const p=O.scan.planFor({{h:c,a:-9,kickoff:Date.now()+DAY0}},0)||{{}}; await O._emit('plan',{{club:c,order:(p.order||E.squads[c]).slice(),tactic:Object.assign({{}},p.tactic||{{}},{{formation:a[1],mentality:1}})}}); return 1}}".replace("DAY0", "864e5"), [c, fm])
            await other.wait_for_timeout(1500)
            got = await ev(other, "a=>{const p=window.__online.scan.planFor({h:a[0],a:-9,kickoff:Date.now()+864e5},0); return p&&p.tactic&&p.tactic.formation}", [c, fm])
            rec("tactics: team sheet saved, other device sees it", got == fm, f"{who} want {fm} got {got}")
        except Exception as x: rec('harness error: tactics: team sheet formation saved and ', False, str(x)[:200])
        try:
            # skills
            r = await ev(pg, f"async c=>{{{CL} const s0=JSON.stringify([E.skills[c]||{{}},(E.learning||{{}})[c]||null]); await O._emit('learn',{{skill:['tactics','fitness','scouting','youth','finance'][{k}%5]}}); const E2=O.econ(Date.now()); return [s0, JSON.stringify([E2.skills[c]||{{}},(E2.learning||{{}})[c]||null]), typeof E2.learning]}}", c)
            rec("skills: learn", r[0] != r[1], f"{who} {r}")
        except Exception as x: rec('harness error: skills', False, str(x)[:200])
        try:
            # contracts: renew the soonest-expiring player at his ask
            r = await ev(pg, f"async c=>{{{CL} const id=E.squads[c].slice().sort((a,b)=>E.cend[a]-E.cend[b])[0]; if(E.cend[id]-Date.now()>7*864e5) return [id,'not due',Math.round((E.cend[id]-Date.now())/864e5)]; const ask=E.askOf(id,42), e1=E.cend[id]; await O._emit('renew',{{pid:id,wage:ask,days:42}}); const E2=O.econ(Date.now()); return [id, Math.round((E2.cend[id]-e1)/864e5), E2.wage[id]===ask]}}".replace("k_", str(k)), c)
            if r[1] != 'not due': rec("contracts: renewal at the asking wage", r[1] > 0 and r[2], f"{who} {r} (cash {await ev(pg, f'c=>{{{CL} return E.cash[c]}}', c)})")
            else: print("  renewal not due", r)
        except Exception as x: rec('harness error: contracts: renew the soonest-expiring pl', False, str(x)[:200])
        try:
            # sponsors: sign the best offer of one slot
            slot = ["kit", "stadium"][k % 2]
            r = await ev(pg, f"async a=>{{{CL} const c=a[0]; let L=[]; try{{L=E.biz.offers(c,a[1])}}catch(x){{return 'offers err '+x.message}} if(!L||!L.length) return 'no offers for '+a[1]; await O._emit('biz',{{act:'sign',slot:a[1],i:0,w:L[0].w}}); const D=O.econ(Date.now()).biz.active(c,a[1]); return D?'ok':'not active'}}", [c, slot])
            rec("sponsors: sign a deal", r == "ok", f"{who} {slot}: {r}")
        except Exception as x: rec('harness error: sponsors: sign the best offer of one slo', False, str(x)[:200])
        try:
            # finances: both devices agree on cash; ledger has lines
            a1 = await ev(PT, f"c=>{{{CL} return [E.cash[c], (E.ledger||[]).filter(x=>x.club===c).length]}}", c); a2 = await ev(PM, f"c=>{{{CL} return [E.cash[c], (E.ledger||[]).filter(x=>x.club===c).length]}}", c)
            rec("finances: cash and ledger agree on both devices", a1 == a2, f"{who} T{a1} M{a2}")
        except Exception as x: rec('harness error: finances: both devices agree on cash; le', False, str(x)[:200])
        if YS2 and k > 0: pass
        else:
          try:
            # facilities / academy / staff / recovery
            r = await ev(pg, f"async c=>{{{CL} const c0=E.cash[c]; await O._emit('econ',{{act:'build',fac:['medical','training','coaching','scouting','youth'][{k}%5]}}); return [c0, O.econ(Date.now()+1000).cash[c]]}}", c)
            rec("facilities: build", r[0] != r[1], f"{who} {r}")
          except Exception as x: rec('harness error: facilities / academy / staff / recovery', False, str(x)[:200])
        if YS2 and k > 0: pass
        else:
          try:
            # stadium: next level
            r = await ev(pg, f"async c=>{{{CL} const c0=E.cash[c]; await O._emit('stadium',{{lvl:(E.stLv?E.stLv(c,Date.now()):1)+1}}); const E2=O.econ(Date.now()); return [c0, E2.cash[c], (E2.ledger||[]).filter(x=>x.club===c&&/tadium/.test(x.why)).length, typeof E.stLv]}}", c)
            if r[0] >= 400000 or r[0] != r[1]: rec("stadium: upgrade", r[0] != r[1] or r[2] > 0, f"{who} {r}")
            else: print("  stadium skipped: cash", r[0])
            r = await ev(pg, f"async c=>{{{CL} const c0=E.cash[c]; await O._emit('econ',{{act:'recover'}}); return [c0, O.econ(Date.now()).cash[c]]}}", c)
            rec("recovery session", r[0] != r[1], f"{who} {r}")
          except Exception as x: rec('harness error: stadium: next level', False, str(x)[:200])
        save()
    # ---------------- timeline ----------------
    t0 = await now(); S0 = await ev(PT, "()=>{const S=window.__online._S(); return [S.t0, Object.values(S.matches).filter(M=>M.round>=0).map(M=>M.kickoff).sort((a,b)=>a-b)[0]]}")
    INFO["t0"] = S0[0]; ko0 = S0[1]
    # --- transfers before the gate (20 Dec) ---
    YS = '--ys' in sys.argv
    if not YS:
      try: await transfers_pre(PT, PM, cT, cM, uT, uM, ev, go, shot, errs)
      except Exception as x: rec("harness error: transfers_pre", False, str(x)[:300])
    if '--dbg2' in sys.argv:
        for step in range(6):
            t=time.time(); await at(await now()+4*3600e3); print('at', round(time.time()-t,1), flush=True)
            t=time.time(); r=await ev(PT,"()=>{const t=performance.now(); window.__online.econ(Date.now()); return performance.now()-t}"); print('econ ms', r, round(time.time()-t,1), flush=True)
            r=await ev(PT,"()=>{const S=window.__online._S(); const L=Object.values(S.matches); return [L.length, L.filter(M=>M.err).length, L.filter(M=>M.result).length, new Date(Date.now()).toISOString()]}"); print(r, flush=True)
            await PT.wait_for_timeout(5000)
        return
    if '--dbg' in sys.argv: return
    TM = '--tm' in sys.argv
    if not TM: await sweep()
    # --- youth auction schedule ---
    rel = await ev(PT, "()=>{const O=window.__online,S=O._S(),W=O._world(); return FMBal.due(S,W,1e15).map(x=>[x.p.id,x.at])}")
    INFO["youth_release"] = rel[:6]
    gate = 1797876000000   # 21 Dec 2026 18:00 UTC
    md = 0; ya = 0; tr_post = False
    plan = sorted(([] if TM else [(rel[j][1] + DAY + 300000, "youth", j) for j in range(min(5, len(rel)))]) + ([(ko0 + d * DAY, "sweep", d) for d in (0, 1, 3, 4)] if YS else [(ko0 + d * DAY, "match", d) for d in range(5)] + [(gate + 3600e3 * 2, "trpost", 0)]))
    for t, kind, j in plan:
        try:
            if kind == "sweep": await at(t + 3600e3); await sweep(); continue
            if kind == "match": await matchday(PT, PM, cT, cM, j, t, at, ev, shot, errs)
            elif kind == "youth": await at(t); await youth(PT, PM, cT, cM, j, rel[j][0], at, ev, go, shot, errs)
            else: await at(t); await transfers_post(PT, PM, cT, cM, uT, uM, ev, go, shot, errs, at)
        except Exception as x: rec("harness error: " + kind, False, str(x)[:300])
        if kind == "match" and j in (0, 1, 3, 4) and not TM: await sweep()
        save()
    # commissioner band / draft and bot takeover, mods
    if TM: save(); return
    try: await extras(PT, PM, ctx, url, cT, cM, ev, go, shot, errs, at)
    except Exception as x: rec("harness error: extras", False, str(x)[:300])
    rec("no page errors in the whole run", not newerr(0), str(newerr(0)[:3]))
    INFO["errors"] = newerr(0)[:20]; save()

async def matchday(PT, PM, cT, cM, d, ko, at, ev, shot, errs):
    rd = await ev(PT, "a=>{const S=window.__online._S(); const L=Object.values(S.matches).filter(M=>M.round>=0&&M.kickoff===a[0]); return L.filter(M=>[M.h,M.a].some(c=>c===a[1]||c===a[2])).map(M=>M.mid).concat(L.filter(M=>![M.h,M.a].some(c=>c===a[1]||c===a[2])).slice(0,1).map(M=>M.mid))}", [ko, cT, cM])
    fr = None
    if d in (0, 2, 4):   # friendly between the two managers, played before the league round
        fr = f"Faudit{K}{d}"; await at(ko - 3 * 3600e3)
        await ev(PT, "a=>window.__online._emit('match',{mid:a[0],h:a[1],a:a[2],kickoff:Date.now()+30000,seed:a[3]})", [fr, cT, cM, 1000 + K * 10 + d]); await PT.wait_for_timeout(1500)
        if await ev(PT, "m=>!!window.__online._S().matches[m]", fr): rd = rd + [fr]
        else: rec("friendly T v M: played and recorded", False, f"md{d}: match event refused (friendlies need both clubs in 0-7: T={cT} M={cM})"); fr = None
    for pg in (PT, PM): await ev(pg, "k=>{window.__keep=new Set([...window.__keep,...k]); const S=window.__online._S(); for (const M of Object.values(S.matches)) if(k.includes(M.mid)&&M.err==='audit-skip') delete M.err;}", rd)
    jobs = await ev(PT, "k=>{const O=window.__online,S=O._S(); return k.map(mid=>{const M=S.matches[mid]; if(!M) return null; return {mid, seed:M.seed, script:O._sim.scriptFor(M), opts:O._sim.optsFor(M), h:M.h, a:M.a}}).filter(Boolean)}", rd)
    json.dump(jobs, open(f"/tmp/audit/jobs-{K}-{d}.json", "w"))
    if fr: await at(ko - 3 * 3600e3 + 30000 + 1100e3)
    else: await at(ko + 1100e3)
    t = time.time(); got = []
    while time.time() - t < 600:
        await PT.wait_for_timeout(5000)
        got = await ev(PT, "k=>{const S=window.__online._S(); return k.map(m=>S.matches[m]&&S.matches[m].result?S.matches[m].result.score:null)}", rd)
        if all(g is not None for g in got): break
        if int(time.time()-t) % 30 < 5: print("  wait", round(time.time()-t), got, await ev(PT, "k=>{const S=window.__online._S(); return k.map(m=>{const M=S.matches[m]; return M?[M.err||'',M.kickoff-Date.now()]:'none'})}", rd), flush=True)
    if fr: await at(ko + 1100e3)   # league round after the friendly
    while fr and time.time() - t < 900:
        await PT.wait_for_timeout(5000)
        got = await ev(PT, "k=>{const S=window.__online._S(); return k.map(m=>S.matches[m]&&S.matches[m].result?S.matches[m].result.score:null)}", rd)
        if all(g is not None for g in got): break
    gotM = await ev(PM, "k=>{const S=window.__online._S(); return k.map(m=>S.matches[m]&&S.matches[m].result?S.matches[m].result.score:null)}", rd)
    INFO.setdefault("matchdays", []).append({"d": d, "mids": rd, "scores": got, "secs": round(time.time() - t)})
    for mid, g, g2 in zip(rd, got, gotM):
        rec("matches: result recorded, same on both devices" if not mid.startswith("Faudit") else "friendly T v M: played and recorded", g is not None and g == g2, f"md{d} {mid} {g} {g2}")
    # scorers and ratings from the recorded result
    r = await ev(PT, "k=>{const S=window.__online._S(); return k.map(m=>{const R=S.matches[m]&&S.matches[m].result; if(!R||!R.st) return null; const g=[0,1].map(t=>R.st.filter(x=>x[1]===t).reduce((s,x)=>s+x[2],0)); return {score:R.score, g, rat:R.st.map(x=>x[4]/10)}}).filter(Boolean)}", rd)
    INFO.setdefault("st_dbg", []).append(await ev(PT, "k=>{const S=window.__online._S(); return k.map(m=>{const R=S.matches[m]&&S.matches[m].result; return R?[Object.keys(R).join(','), R.st?R.st.length:'no st', JSON.stringify(R.st&&R.st[0])]:null})}", rd))
    for x in r:
        okk = len(x["rat"]) >= 22 and x["g"][0] <= x["score"][0] and x["g"][1] <= x["score"][1] and sum(x["g"]) >= sum(x["score"]) - 1 and all(3 <= v <= 10 for v in x["rat"])
        rec("scorers + ratings consistent with the score", okk, f"md{d} score {x['score']} player rows {len(x['rat'])} scorer goals {x['g']} ratings {min(x['rat']) if x['rat'] else '-'}..{max(x['rat']) if x['rat'] else '-'}")
    # table: both managers' clubs show the right played count
    tb = await ev(PT, "a=>{const S=window.__online._S(); const p=c=>Object.values(S.matches).filter(M=>M.round>=0&&M.result&&(M.h===c||M.a===c)).length; return [p(a[0]),p(a[1])]}", [cT, cM])
    await PT.click("[data-o=overview] >> visible=true") if await PT.locator("[data-o=overview] >> visible=true").count() else None
    await PT.wait_for_timeout(800); txt = await ev(PT, "()=>document.getElementById('front').innerText")
    okk = tb[0] == d + 1 and ("Atlético Ribeira" in txt or "Ribeira" in txt)
    rec("league table updates after the round", okk, f"md{d} played {tb}"); await shot(PT, "table", okk)

async def youth(PT, PM, cT, cM, j, pid, at, ev, go, shot, errs):
    print('youth', j, pid, flush=True)
    for pg in (PT, PM): pg.set_default_timeout(20000)
    # j even: Tiago bids first through the UI, Miguel outbids and wins; j odd: the reverse (Tiago wins)
    first, second = (PT, PM) if j % 2 == 0 else (PM, PT); cF, cS = (cT, cM) if j % 2 == 0 else (cM, cT)
    st = await ev(first, f"p=>{{{CL} const p0=E.players[p]; return p0?[E.owner[p], p0.name, E.wage[p], C.R(C.ovr(p0)), p0.potR, E.cash[T], E.cash[M], Date.now()>=1797876000000, C.fair(p0).fee]:null}}", pid)
    if not st: rec("youth auction: prodigy released as free agent", False, f"#{j} pid {pid} not in econ"); return
    late = await ev(first, "a=>{const O=window.__online,E=O.econ(a[1]+300000); return !!E.players[a[0]]}", [pid, [r for r in INFO['youth_release'] if r[0]==pid][0][1] if any(r[0]==pid for r in INFO['youth_release']) else 0])
    rec("youth auction: available at the announced release time", late, f"#{j} not in econ 5 min after the announced 12:00 release (only at the next daily tick)")
    rec("youth auction: prodigy released as free agent", st[0] == -1, f"#{j} owner {st[0]}")
    sealed = st[7]
    # UI: market > Youth auction > bid button
    try:
        await first.click("[data-o=market] >> visible=true"); await first.wait_for_timeout(700); await first.click("[data-o=mtab][data-k=youth]"); await first.wait_for_timeout(700)
        n = await first.locator(f"[data-o=bid][data-pid='{pid}']").count(); rec("youth auction: listed with a bid button", n == 1, f"#{j} buttons {n}")
        await shot(first, "youth-list", n == 1)
        if n:
            dis = await first.eval_on_selector(f"[data-o=bid][data-pid='{pid}']", "b=>b.disabled")
            if dis: rec("youth auction: first bid placed", False, f"#{j} bid button disabled (cash {st[5] if first is PT else st[6]}, fee ~{st[8]}, wage {st[2]})")
            else:
                await first.click(f"[data-o=bid][data-pid='{pid}']"); await first.wait_for_timeout(900)
                if await first.locator(".mxsheet").count():
                    await shot(first, "youth-sealed-sheet", True)
                    amt = await first.input_value("#mxamt"); await first.click(".mxsheet [data-mx=yes]"); await first.wait_for_timeout(1500)
    except Exception as x: rec("youth auction: first bid placed", False, f"#{j} UI {str(x)[:150]}")
    await second.wait_for_timeout(1500)
    A = await second.evaluate(f"p=>{{{CL} const A=Object.values(E.auctions).find(a=>a.pid===p&&!a.done); return A?{{aid:A.aid,sealed:!!A.sealed,n:A.bids.length,top:Math.max(...A.bids.map(b=>b.amount)),ends:A.ends,min:A.min||0}}:null}}", pid)
    rec("youth auction: first bid placed", A is not None and A["n"] >= 1, f"#{j} sealed={sealed} {A}")
    if not A: return
    # outbid from the other manager
    hi = A["top"] + 2000
    r = await second.evaluate("async a=>{const O=window.__online; const e=await O._emit('bid',{aid:a[0],amount:a[1]}); const A=O.econ(Date.now()).auctions[a[0]]; return [A.bids.length, A.bids.map(b=>[b.club,b.amount])]}", [A["aid"], hi])
    rec("youth auction: outbid by the other manager", r[0] >= 2, f"#{j} {r}")
    if sealed:   # the first bidder never sees the rival's bid
        await first.click("[data-o=market] >> visible=true"); await first.wait_for_timeout(500); await first.click("[data-o=mtab][data-k=auctions]"); await first.wait_for_timeout(700)
        txt = await ev(first, "()=>document.getElementById('front').innerText"); hs = f"{hi:,}"
        rec("youth auction: sealed bid hidden from the rival", hs not in txt, f"#{j} {hs} visible" if hs in txt else "")
        lis = await ev(first, "t=>new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/Lisbon',hour:'2-digit',minute:'2-digit'}).format(new Date(t))", A["ends"])
        rec("youth auction: clears at 12:00 or 19:00 Lisbon", lis in ("12:00", "19:00"), f"#{j} clears {lis}")
    cash0 = await ev(PT, f"()=>{{{CL} return [E.cash[T],E.cash[M]]}}")
    await at(A["ends"] + 120000); await PT.wait_for_timeout(1500)
    r = await ev(PT, f"a=>{{{CL} const A=E.auctions[a[0]], p=E.players[a[1]]; return {{done:A.done, win:A.winner, price:A.price, owner:E.owner[a[1]], cash:[E.cash[T],E.cash[M]], fee:window.Career.fair?C.fair(p).fee:0, led:(E.ledger||[]).filter(x=>(x.club===T||x.club===M)&&x.t>=a[2]&&String(x.why).includes(p.name)).map(x=>[x.club,x.amt,x.why.slice(0,60)]), log:(E.prodLog||[]).filter(x=>x.pid===a[1]).map(x=>x.kind)}}}}", [A["aid"], pid, A["ends"] - 30 * 3600e3])
    r2 = await ev(PM, f"a=>{{{CL} return [E.owner[a], E.cash[T], E.cash[M]]}}", pid)
    want = cS
    rec("youth auction: clears, highest bid wins", r["done"] and r["owner"] == want, f"#{j} owner {r['owner']} want {want} winner {r['win']}")
    paid = (cash0[1] - r["cash"][1]) if want == cM else (cash0[0] - r["cash"][0])
    rec("youth auction: winner pays (cash falls), same on both devices", paid > 0 and r2 == [r["owner"], r["cash"][0], r["cash"][1]], f"#{j} paid {paid} price {r['price']} second-bid {A['top']} T/M {r2}")
    if sealed: rec("youth auction: sealed price = second-highest bid", r["price"] == A["top"], f"#{j} price {r['price']} second {A['top']}")
    rec("youth auction: ledger lines + feed", len(r["led"]) >= 1 and "signed" in r["log"], f"#{j} led {r['led'][:3]} log {r['log']}")
    await PT.click("[data-o=squad] >> visible=true") if await PT.locator("[data-o=squad] >> visible=true").count() else None
    await shot(PT, "youth-after", True)

async def say(pg, text):
    await pg.fill("#mkdmin", text); await pg.wait_for_timeout(300); await pg.click("[data-o=mkdmsend]"); await pg.wait_for_timeout(1400)

async def setfee(pg, v):
    for _ in range(4):
        await pg.fill("#mkpkfee", str(v)); await pg.wait_for_timeout(250)
        if await pg.input_value("#mkpkfee") == str(v): return True
    return False

DST = "a=>{const O=window.__online,E=O.econ(Date.now()),D=Object.values(E.mk.deals).filter(D=>D.pid===a).pop(); return D?{st:D.status,why:D.why,fee:D.terms.fee,so:D.terms.sellon,owner:E.owner[a],oid:D.oid}:{none:1,notes:JSON.stringify(Object.values(E.mk.notes||{}).slice(-3)).slice(0,300),human:[0,20].map(c=>E.human?E.human(c,Date.now()):-1)}}"

async def pick_player(pg, seller, k):
    return await ev_(pg, f"a=>{{{CL} const L=E.squads[a[0]].filter(i=>!Object.values(E.mk.deals).some(D=>D.pid===i)).sort((x,y)=>C.ovr(E.players[y])-C.ovr(E.players[x])); const id=L[a[1]]; const F=C.fair(E.players[id]); return [id, E.players[id].name, F.fee, F.lo, E.eco2&&E.eco2.minFee?E.eco2.minFee(id):0]}}", [seller, k])
async def ev_(pg, js, arg=None): return await pg.evaluate(js, arg)

async def ui_offer(buyer, seller_uid, pid, fee):
    await buyer.evaluate("u=>window.FMMk.click('mkdm',{dataset:{u},disabled:false})", seller_uid); await buyer.wait_for_timeout(900)
    await buyer.click("[data-o=mkpick]"); await buyer.wait_for_timeout(700)
    for k in ("ATT", "MID", "DEF", "GK"):
        if await buyer.locator(f".mkpc [data-pid='{pid}']").count(): break
        if await buyer.locator(f"[data-o=mkpkpos][data-k={k}]").count(): await buyer.click(f"[data-o=mkpkpos][data-k={k}]"); await buyer.wait_for_timeout(400)
    await buyer.click(f".mkpc [data-pid='{pid}']"); await buyer.wait_for_timeout(800); await setfee(buyer, fee); await buyer.wait_for_timeout(600)

async def transfers_pre(PT, PM, cT, cM, uT, uM, ev, go, shot, errs):
    # deal 1: DM chat, Tiago buys Miguel's best player below fair, Miguel counters at fair, Tiago accepts (UI)
    try:
        await PT.evaluate("u=>window.FMMk.click('mkdm',{dataset:{u},disabled:false})", uM); await PT.wait_for_timeout(800)
        await PM.evaluate("u=>window.FMMk.click('mkdm',{dataset:{u},disabled:false})", uT); await PM.wait_for_timeout(800)
        await say(PT, "Miguel, selling your best man?"); await say(PM, "Make me an offer.")
        s1 = await ev(PT, "()=>document.querySelector('.mkmsgs').innerText"); s2 = await ev(PM, "()=>document.querySelector('.mkmsgs').innerText")
        rec("DM thread (UI): both messages on both devices", "selling your best" in s1 and "Make me an offer" in s1 and "selling your best" in s2, "")
        pid, nm, F, lo, mn = await pick_player(PT, cM, 0)
        fee1 = max(lo, int(F * 0.9 / 10000) * 10000)
        await ui_offer(PT, uM, pid, fee1); await shot(PT, "deal-picker", True)
        await setfee(PT, fee1); await PT.click("[data-o=mkpksend]"); await PT.wait_for_timeout(1800)
        d = await ev(PM, DST, pid)
        if not d.get("st"): print("DBG", await ev(PT, "()=>[document.querySelector('[data-o=mkpksend]')&&document.querySelector('[data-o=mkpksend]').disabled, (document.querySelector('.mkmsgs')||{innerText:''}).innerText.slice(-300), (document.querySelector('.note,#note,.toast')||{textContent:''}).textContent, window.__online._events().slice(-3).map(e=>e.type+':'+(e.act||''))]"))
        rec("transfer: offer posted (picker)", d and d.get("st") == "open" and d.get("fee") == fee1, f"{nm} {d} fair {F}")
        await PM.wait_for_timeout(1000); await PM.click(".mkchat.turn [data-o=mkctr]"); await PM.wait_for_timeout(800); await setfee(PM, F); await PM.click("[data-o=mkpksend]"); await PM.wait_for_timeout(1800)
        d = await ev(PT, DST, pid); rec("transfer: counter offer", d and d.get("st") == "open" and d.get("fee") == F, f"{d}")
        c0 = await ev(PT, f"()=>{{{CL} return [E.cash[T],E.cash[M]]}}")
        await PT.wait_for_timeout(800); await PT.click(".mkchat.turn [data-o=mkacc]"); await PT.wait_for_timeout(2200)
        d = await ev(PM, DST, pid); c1 = await ev(PM, f"()=>{{{CL} return [E.cash[T],E.cash[M]]}}")
        okk = d and d.get("st") == "done" and d.get("owner") == cT and c0[0] - c1[0] == F
        rec("transfer between managers: accepted (pre-gate, no levy)", okk, f"{nm} {d} cash {c0}->{c1}"); await shot(PT, "deal-accepted", okk)
    except Exception as x: rec("transfer between managers: accepted (pre-gate, no levy)", False, "UI " + str(x)[:200]); await shot(PT, "deal-accepted", False)
    # deal 2: offer, rejected
    pid, nm, F, lo, mn = await pick_player(PT, cM, 1)
    r = await ev(PT, "async a=>{const O=window.__online,E=O.econ(Date.now()); await O._emit('deal',{act:'offer',chat:1,pid:a[0],fee:a[1],wage:E.wage[a[0]],sellon:0}); return 1}", [pid, F])
    await PM.wait_for_timeout(1500); d = await ev(PM, DST, pid)
    if d and d.get("st") == "open": await ev(PM, "async o=>{await window.__online._emit('deal',{act:'reject',ref:o})}", d.get("oid")); await PM.wait_for_timeout(1500)
    d2 = await ev(PT, DST, pid); rec("transfer between managers: rejected", d2 and d2.get("st") in ("rejected", "declined", "reject") and d2.get("owner") == cM, f"{nm} {d} -> {d2}")
    # transfer list + buy now (pre-gate)
    await listing(PT, PM, cT, cM, 0, ev)

async def listing(PT, PM, cT, cM, k, ev):
    seller, buyer, cs, cb = (PT, PM, cT, cM) if k % 2 == 0 else (PM, PT, cM, cT)
    pid, nm, F, lo, mn = await pick_player(seller, cs, 5 + k)
    await ev(seller, "async a=>{await window.__online._emit('list',{pid:a[0],start:Math.round(a[1]*0.8/1000)*1000,buy:Math.round(a[1]*1.2/1000)*1000})}", [pid, F]); await buyer.wait_for_timeout(1500)
    A = await ev(buyer, "p=>{const E=window.__online.econ(Date.now()); const A=Object.values(E.auctions).find(a=>a.pid===p&&!a.done); return A?[A.aid,A.buy,A.kind||'']:null}", pid)
    rec("transfer list: listing visible to the other manager", A is not None, f"{nm} {A}")
    if not A: return
    await ev(buyer, "async a=>{await window.__online._emit('buynow',{aid:a})}", A[0]); await seller.wait_for_timeout(1500)
    o = await ev(seller, "p=>window.__online.econ(Date.now()).owner[p]", pid)
    rec("transfer list: buy now moves the player", o == cb, f"{nm} owner {o} want {cb}")

async def transfers_post(PT, PM, cT, cM, uT, uM, ev, go, shot, errs, at):
    # deal 3: below the minimum fee is blocked in the picker (after the 21 Dec gate)
    try:
        pid, nm, F, lo, mn = await pick_player(PT, cM, 2)
        low = int(max(lo, F * 0.6) / 1000) * 1000
        await ui_offer(PT, uM, pid, low); dis = await PT.eval_on_selector("[data-o=mkpksend]", "b=>b.disabled")
        rec("transfer between managers: below-minimum offer blocked", dis, f"{nm} fee {low} fair {F} min {mn}"); await shot(PT, "deal-below-min", dis)
        # deal 4: Miguel buys from Tiago at 110% with a 15% sell-on, Tiago accepts on the card (levy 12%)
        await PT.click("[data-o=mkpkcancel]") if await PT.locator("[data-o=mkpkcancel]").count() else None
    except Exception as x: rec("transfer between managers: below-minimum offer blocked", False, "UI " + str(x)[:200])
    pid, nm, F, lo, mn = await pick_player(PM, cT, 3)
    fee = int(max(F, mn) * 1.1 / 1000) * 1000; c0 = await ev(PT, f"()=>{{{CL} return [E.cash[T],E.cash[M]]}}")
    await ev(PM, "async a=>{const O=window.__online,E=O.econ(Date.now()); await O._emit('deal',{act:'offer',chat:1,pid:a[0],fee:a[1],wage:E.wage[a[0]],sellon:15})}", [pid, fee]); await PT.wait_for_timeout(1800)
    d = await ev(PT, DST, pid)
    if d and d.get("st") == "open":
        try:
            await PT.evaluate("u=>window.FMMk.click('mkdm',{dataset:{u},disabled:false})", uM); await PT.wait_for_timeout(1200); await PT.click(".mkchat.turn [data-o=mkacc]"); await PT.wait_for_timeout(2200)
        except Exception: await ev(PT, "async o=>{await window.__online._emit('deal',{act:'accept',ref:o})}", d.get("oid")); await PT.wait_for_timeout(1500)
    d = await ev(PM, DST, pid); c1 = await ev(PM, f"()=>{{{CL} return [E.cash[T],E.cash[M]]}}")
    levy = round(fee * 0.12); okk = d and d.get("st") == "done" and d.get("owner") == cM and c0[1] - c1[1] == fee and c1[0] - c0[0] == fee - levy and d.get("so") == 15
    rec("transfer between managers: accepted with sell-on (post-gate, 12% levy)", okk, f"{nm} {d} fee {fee} dT {c1[0]-c0[0]} dM {c1[1]-c0[1]} levy {levy}")
    # deal 5: sell-on paid when Miguel sells him on to an AI club? (AI buys only from AI clubs: instead Miguel sells him to Tiago? that is a buy-back) -> Miguel lists him, Tiago cannot buy back; check the sell-on term is stored
    so = await ev(PT, "p=>{const E=window.__online.econ(Date.now()); return JSON.stringify((E.sellon||E.sellOn||{})[p]||null)}", pid)
    rec("transfer: sell-on clause stored on the player", so not in ("null", None), f"{nm} sellon store {so}")
    # release clause: Miguel pays Tiago's player's clause
    pid, nm, F, lo, mn = await pick_player(PM, cT, 4)
    r = await ev(PM, "async p=>{const O=window.__online,E=O.econ(Date.now()),c=E.cash; const pr=E.eco2&&E.eco2.clauseOf?E.eco2.clauseOf(p):null; await O._emit('clause',{pid:p}); const E2=O.econ(Date.now()); return [pr, E2.owner[p], JSON.stringify(Object.values(E2.mk.notes||{}).slice(-1)), E2.eco2&&E2.eco2.clauseOf?E2.eco2.clauseOf(p):'n/a']}", pid)
    rec("release clause: paid, player moves at once", r[1] == cM, f"{nm} clause {r[0]} owner {r[1]}")
    pid2 = (await pick_player(PM, cT, 4))[0]
    r2 = await ev(PM, "async p=>{const O=window.__online; await O._emit('clause',{pid:p}); return O.econ(Date.now()).owner[p]}", pid2)
    rec("release clause: second one in a week refused", r2 == cT, f"owner {r2}")
    # AI clubs: buy from a computer-run club at its asking price
    for pg, c in ((PT, cT), (PM, cM)):
        r = await ev(pg, f"async c=>{{{CL} const ai=W.clubs.findIndex((x,i)=>i!==T&&i!==M&&x&&!x.foreign&&E.squads[i]&&E.squads[i].length>16); const id=E.squads[ai].slice().sort((a,b)=>C.ovr(E.players[a])-C.ovr(E.players[b]))[0]; const c0=E.cash[c]; await O._emit('deal',{{act:'aibuy',pid:id}}); const E2=O.econ(Date.now()); return [id, E2.owner[id]===c, c0-E2.cash[c], c0, JSON.stringify(Object.values(E2.mk.notes||{{}}).slice(-1))]}}", c)
        rec("AI club: buy at asking price", r[1], f"{r}")
    # listing after the gate
    await listing(PT, PM, cT, cM, 1, ev)

async def extras(PT, PM, ctx, url, cT, cM, ev, go, shot, errs, at):
    # bot takeover: the assistant's flag for each human club
    r = await ev(PT, f"()=>{{{CL} const s=O.scan; return [typeof s.botOf, String(s.botOf(T)), String(s.botOf(M)), s.BOT_N]}}")
    rec("bot takeover: assistant state computed for both clubs", r[0] == "function", f"{r}")
    # mod sets on/off (mod runs only)
    if LG:
        n0 = len(errs)
        for pg in (PT, PM):
            try:
                await pg.evaluate("()=>window.__online.home()"); await pg.wait_for_timeout(1500)
                okk = await pg.locator(f"[data-o=ugoff], [data-o=ugon][data-id={LG}]").count() > 0
                rec("mods: mod card visible from home", okk, "")
                await shot(pg, "mods-home", okk)
                await pg.click("[data-o=resume] >> visible=true"); await pg.wait_for_timeout(2500)
            except Exception as x: rec("mods: mod card visible from home", False, str(x)[:150])
        nm = await ev(PT, "()=>{const W=window.__online._world(); return Object.values(W.players).filter(p=>p.real).length}")
        rec("mods: real players present in the league", nm > 100, f"{nm}")
    # commissioner: private league with a strength band and the fair draft (a third page)
    ctx2 = await ctx.browser.new_context(viewport={"width": 1470, "height": 900})
    for sc in (MOCK, PIN, SHIFT): await ctx2.add_init_script(sc)
    PC = await ctx2.new_page(); PC.set_default_timeout(120000); n0 = len(errs); PC.on("pageerror", lambda e: errs.append("C: " + str(e)))
    try:
        await PC.goto(url); await PC.click("[data-o=open] >> visible=true"); await PC.fill("#oname", "Ana"); await PC.click("[data-o=create] >> visible=true"); await PC.wait_for_timeout(2500)
        r = await ev(PC, "async()=>{const O=window.__online,S=O._S(); const b=JSON.stringify([S.owner===sessionStorage.getItem('fml-uid'), S.pub, S.started, FMBal.on(S)]); await O._emit('pcfg',{lo:70,hi:78,draft:true,r70:false}); const S2=O._S(); const W=O._world(), R=FMBal.report(W), C=window.Career; const tops=R.clubs.map(m=>Math.max(...W.clubs[m.c].squad.map(i=>C.R(C.ovr(W.players[i])))));  return [b, JSON.stringify(S2.band||null), !!S2.draft, Math.max(...tops), R.spread]}")
        okk = r[1] != "null" and r[2] and r[3] <= 78
        rec("commissioner: strength band + fair draft", okk, f"{r}"); await shot(PC, "commissioner", okk)
    except Exception as x: rec("commissioner: strength band + fair draft", False, str(x)[:200])
    await ctx2.close()
