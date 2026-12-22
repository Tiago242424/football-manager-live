/* feat-core.js: what the newspaper, the opposition report, the player story, the records and the chat tools share.
   Presentation only: it reads the league that has already been replayed (window.FMFeatX, set in index.html) and never writes to it.
   FF.file(M)    the "match file" of a finished match: the match is replayed from its seed and inputs in a background thread, checked against
                 the recorded result, and boiled down to what a reporter or an analyst needs (goals in order, shots, cards, positions, where
                 the ball was won). Kept on this device. A match that does not replay to its recorded result has no file: the screens then
                 use only what the league recorded (score, scorers, ratings).
   FF.fact(M)    one match as plain facts, with whatever the file adds.
   Ideas read before writing: kloppy (BSD-3, one coordinate system for both teams), socceraction (MIT, zones), LaurieOnTracking (MIT). No code taken. */
(() => {
  "use strict";
  const FF = window.FMFeat = { acts: {}, after: [], inboxers: [] }, W = 105, H = 68;
  const X = () => window.FMFeatX || null, S = () => X().S();
  const esc = v => String(v == null ? "" : v).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const hash = s => { let h = 2166136261 >>> 0; s = String(s); for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619) >>> 0; return h; };
  const rng = seed => { let a = seed >>> 0; return () => { a = a + 0x6D2B79F5 >>> 0; let t = a; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
  const ord = n => n + (n % 100 >= 11 && n % 100 <= 13 ? "th" : ["th", "st", "nd", "rd"][n % 10] || "th");
  const surname = n => { const w = String(n || "").trim().split(/\s+/); return w.length > 1 ? w.slice(1).join(" ") : w[0] || ""; };
  const store = { get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } } };
  const calm = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
  const sound = n => { try { window.MO && MO.sound(n); } catch (e) {} };
  const ready = () => { try { return !!(X() && S() && S().seed); } catch (e) { return false; } };

  /* ---------- match files ---------- */
  const EX = `
onmessage = e => { const d = e.data; let out = { id: d.id, err: 1 }; try {
  const m = Sim.createMatch(d.seed, d.script, d.opts), r1 = v => Math.round(v * 10) / 10, G = [], SH = [], EV = [], K = [], P = {}, L = {}, rec = [[0,0,0],[0,0,0]], fl = [[0,0,0],[0,0,0]], fin = [0,0], mom = [], xT = [];
  let n = 0, ev = 0, ok = [0, 0], lp = null, cand = null, kk = m.kicks, lt = -1, start = m.players.map(p => ({ t: p.team, n: p.name, r: p.role, u: p.num }));
  const N = (t, x, y) => { const a = m.half === 2 ? 105 - x : x; return t === 0 ? [a, y] : [105 - a, 68 - y]; };   // both teams attack from left to right
  while (m.phase !== "full" && n++ < 400000) { m.step();
    if (m.kicks !== kk) { kk = m.kicks; const q = m.players[m.lastTouch]; if (q) { const c = N(q.team, m.ball.x, m.ball.y); K.push([m.time + (m.half - 1) * 1e5, q.team, q.name, r1(c[0]), r1(c[1])]); if (K.length > 24) K.shift(); } }
    if (m.pending && m.pending !== lp) { lp = m.pending; cand = m.pending.to != null ? [m.pending.team, m.pending.from, m.pending.to] : null; }
    for (const t of [0, 1]) if (m.stats.passesOk[t] > ok[t]) { ok[t] = m.stats.passesOk[t]; if (cand && cand[0] === t) { const A = m.players[cand[1]], B = m.players[cand[2]]; if (A && B) { const k = t + "|" + A.name + "|" + B.name; L[k] = (L[k] || 0) + 1; } } cand = null; }
    while (ev < m.events.length) { const v = m.events[ev++], min = m.time, h = v.half;
      if (v.type === "shot" || v.type === "header") { const sh = m.shot && m.shot.team === v.team ? m.shot : null, q = sh && m.players[sh.by] || m.players.find(p => p.team === v.team && p.num === v.num), c = q ? N(v.team, q.x, q.y) : [0, 0]; SH.push({ e: v, hd: !!(sh && sh.head) || v.type === "header" && v.st != null, pen: !!(sh && sh.pen) || v.st === "pen", x: r1(c[0]), y: r1(c[1]) }); }
      else if (v.type === "goal" || v.type === "owngoal") { const own = v.type === "owngoal", path = []; const now = m.time + (h - 1) * 1e5; for (let i = K.length - 1; i >= 0 && path.length < 7; i--) { if (K[i][1] !== v.team || now - K[i][0] > 22) break; path.unshift([K[i][2], K[i][3], K[i][4]]); }
        let s = null; if (!own) for (let i = SH.length - 1; i >= 0; i--) if (SH[i].e.team === v.team) { s = SH[i]; s.goal = 1; break; } G.push({ s: v.team, t: v.t, h, n: v.name || "", a: v.assist || "", own: own ? 1 : 0, path, sh: s ? SH.indexOf(s) : -1 }); }
      else if (/^(yellow|red|penalty|injury|sub)$/.test(v.type)) { const q = v.name ? null : m.players.find(p => p.team === v.team && p.num === v.num); EV.push([v.type, v.team, v.t, h, v.name || (q ? q.name : ""), v.days || 0]); } }
    if (m.phase !== "play") continue;
    if (m.lastTeam >= 0 && lt >= 0 && m.lastTeam !== lt) { const c = N(m.lastTeam, m.ball.x, m.ball.y); rec[m.lastTeam][c[0] < 35 ? 0 : c[0] < 70 ? 1 : 2]++; } if (m.lastTeam >= 0) lt = m.lastTeam;
    if (m.tick % 10) continue; const b = Math.min(17, Math.floor(m.time / 300)), a0 = N(0, m.ball.x, m.ball.y)[0]; mom[b] = (mom[b] || 0) + (a0 > 70 ? 1 : a0 < 35 ? -1 : 0);
    if (m.lastTeam >= 0) { const c = N(m.lastTeam, m.ball.x, m.ball.y); if (c[0] > 62) fl[m.lastTeam][c[1] < 22.6 ? 0 : c[1] < 45.3 ? 1 : 2]++; if (c[0] > 70) fin[m.lastTeam]++; }
    for (const p of m.players) { if (p.off) continue; const c = N(p.team, p.x, p.y), k = p.team + "|" + (p.name || "#" + p.num), o = P[k] || (P[k] = { r: p.role, u: p.num, i: [0, 0, 0], o: [0, 0, 0] }), z = m.lastTeam === p.team ? o.i : o.o; z[0]++; z[1] += c[0]; z[2] += c[1]; } }
  const av = z => z[0] ? [z[0], r1(z[1] / z[0]), r1(z[2] / z[0])] : [0, 0, 0], st = m.stats, two = k => st[k] ? st[k].slice() : [0, 0], ps = {};
  for (const k in m.ps) { const q = m.ps[k]; ps[k] = [q.team, q.g, q.a, q.sh, q.pa, q.pc, q.tk, q.dr, q.cr, q.sv]; }
  out = { v: 1, id: d.id, hash: Sim.hash(m), score: m.score.slice(), goals: G, ev: EV, start,
    shots: SH.map(q => ({ s: q.e.team, t: q.e.t, h: q.e.half, n: q.e.name || "", x: q.x, y: q.y, xg: q.e.xg != null ? q.e.xg : 0.08, st: q.e.st || (q.pen ? "pen" : "open"), o: q.goal ? "goal" : q.e.out || (q.e.onT ? "on" : "off"), d: q.e.d || 0, hd: q.hd ? 1 : 0, pen: q.pen ? 1 : 0 })),
    pos: Object.fromEntries(Object.entries(P).map(([k, o]) => [k, { r: o.r, u: o.u, i: av(o.i), o: av(o.o) }])), links: Object.entries(L).sort((a, b) => b[1] - a[1]).slice(0, 40), rec, fl, fin, mom: Array.from(mom, v => v || 0),
    ps, stats: { poss: two("poss"), shots: two("shots"), ot: two("onTarget"), xg: st.xg.map(v => Math.round(v * 100) / 100), pa: two("passes"), pc: two("passesOk"), fouls: two("fouls"), corners: two("corners"), off: two("offsides"), sv: two("saves"), cr: two("crosses"), wood: m.x16 ? m.x16.wood.slice() : [0, 0] } };
  } catch (x) { out.err = String(x && x.message || x); } postMessage(out); };`;
  const MEM = new Map(), WAIT = new Map(), Q = []; let POOL = null, seq = 0; const JOBS = {}, MAXW = Math.max(1, Math.min(2, (navigator.hardwareConcurrency || 2) - 1));
  const keyOf = M => X().code() + "|" + M.mid + "|" + M.result.hash + "|" + M.kickoff + "|1";
  let dbp = null; const db = () => dbp || (dbp = new Promise((ok, no) => { const r = indexedDB.open("fml-feat", 1); r.onupgradeneeded = () => r.result.createObjectStore("files"); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); }));
  const dbGet = async k => { try { const d = await db(); return await new Promise(ok => { const q = d.transaction("files").objectStore("files").get(k); q.onsuccess = () => ok(q.result); q.onerror = () => ok(undefined); }); } catch (e) { return undefined; } };
  const dbPut = async (k, v) => { try { const d = await db(), t = d.transaction("files", "readwrite").objectStore("files"); t.put(v, k); const c = t.count(); c.onsuccess = () => { if (c.result > 900) { let left = c.result - 800; t.openCursor().onsuccess = e => { const cu = e.target.result; if (cu && left-- > 0) { cu.delete(); cu.continue(); } }; } }; } catch (e) {} };
  function pool() { if (POOL) return POOL; POOL = []; try { const u = URL.createObjectURL(new Blob([document.getElementById("simsrc").textContent + EX], { type: "text/javascript" })); for (let i = 0; i < MAXW; i++) { const w = new Worker(u); w.free = true; w.onmessage = e => { w.free = true; const j = JOBS[e.data.id]; delete JOBS[e.data.id]; if (j) j(e.data); pump(); }; w.onerror = () => { w.dead = true; for (const k in JOBS) if (JOBS[k].w === w) { JOBS[k](null); delete JOBS[k]; } }; POOL.push(w); } } catch (e) {} return POOL; }
  function pump() { if (!Q.length || X().inMatch()) { if (Q.length) setTimeout(pump, 4000); return; } const w = pool().find(x => x.free && !x.dead); if (!w) { if (!pool().some(x => !x.dead)) while (Q.length) Q.shift().done(null); return; }
    const J = Q.shift(); let msg; try { msg = { id: ++seq, seed: J.M.seed, script: X().scriptFor(J.M), opts: X().optsFor(J.M) }; } catch (e) { J.done(null); return pump(); } w.free = false; const cb = d => J.done(d); cb.w = w; JOBS[msg.id] = cb; w.postMessage(msg); if (Q.length) pump(); }
  function file(M, first) { if (!M || !M.result) return Promise.resolve(null); const k = keyOf(M); if (MEM.has(k)) return Promise.resolve(MEM.get(k)); if (WAIT.has(k)) { const i = Q.findIndex(q => q.k === k); if (first && i > 0) Q.unshift(Q.splice(i, 1)[0]); return WAIT.get(k); }
    const p = (async () => { const c = await dbGet(k); if (c !== undefined) { MEM.set(k, c); WAIT.delete(k); return c; }
      const d = await new Promise(done => { Q[first ? "unshift" : "push"]({ k, M, done }); pump(); }); let v = null;
      if (d && !d.err && d.hash === M.result.hash && d.score[0] === M.result.score[0] && d.score[1] === M.result.score[1]) { delete d.id; const E = X().econ(M.kickoff - 2000).players; d.pid = {}; for (const s of M.result.st || []) if (E[s[0]]) d.pid[s[1] + "|" + E[s[0]].name] = s[0]; v = d; }
      if (d && (v || !d.err)) dbPut(k, v); MEM.set(k, v); WAIT.delete(k); return v; })();
    WAIT.set(k, p); return p; }
  async function files(L, tick) { let n = 0; return Promise.all(L.map(M => file(M).then(f => { n++; if (tick) try { tick(n, L.length); } catch (e) {} return f; }))); }
  const peek = M => M && M.result ? MEM.get(keyOf(M)) : undefined;

  /* ---------- facts ---------- */
  const clock = (t, h) => { const m = Math.floor(t / 60) + 1; return h === 1 ? m > 45 ? { m: 45, x: Math.max(1, m - 45), s: "45+" + Math.max(1, m - 45) } : { m, x: 0, s: String(m) } : m > 90 ? { m: 90, x: m - 90, s: "90+" + (m - 90) } : { m, x: 0, s: String(m) }; };
  const all = () => Object.values(S().matches).filter(M => M.result && M.h >= 0 && M.a >= 0);
  const done = (n, d) => { const set = d == null || !X().BIG() ? null : new Set(X().divisionsOf(n)[d]); return all().filter(M => M.season === n && M.round >= 0 && !M.cup && !M.ct && !M.soc && (!set || set.has(M.h))).sort((a, b) => a.kickoff - b.kickoff || (a.mid < b.mid ? -1 : 1)); };
  function table(n, upto, d) { return X().standings(n, upto, d); }
  const P = pid => X().econ(X().now()).players[pid];
  const club = c => X().world().clubs[c] || { name: "Unknown", short: "?" };
  const mgr = c => { const u = X().humanOf(c); return u ? (S().members[u] || {}).name || "" : ""; };
  function fact(M, f) { if (f === undefined) f = peek(M) || null; const [hs, as] = M.result.score, ec = X().econ(X().now()), nameOf = pid => (ec.players[pid] || {}).name || "", rows = (M.result.st || []).filter(r => ec.players[r[0]]).map(r => { const fl = r[5] || 0; return { pid: r[0], s: r[1], g: r[2], a: r[3], r: r[4] / 10, name: nameOf(r[0]), pos: ec.players[r[0]].pos, age: ec.players[r[0]].age, y: fl & 3, red: !!(fl & 4), inj: fl >> 3 }; });
    const F = { M, mid: M.mid, h: M.h, a: M.a, hs, as, t: M.kickoff, round: M.round, season: M.season, comp: M.cup ? "cup" : M.ct ? "ct" : M.soc ? "soc" : M.round < 0 ? "friendly" : "league", win: hs > as ? 0 : as > hs ? 1 : -1, rows, file: f, derby: !!(window.FMSeason && M.round >= 0 && FMSeason.isDerby(X().world(), M)) };
    F.star = rows.slice().sort((a, b) => b.r - a.r || b.g - a.g || a.pid - b.pid)[0] || null; F.scorers = rows.filter(r => r.g > 0).sort((a, b) => b.g - a.g || a.pid - b.pid);
    if (f) { let h = 0, a = 0; const id = (s, n) => f.pid[s + "|" + n]; F.goals = f.goals.map(g => { if (g.s) a++; else h++; const sh = g.sh >= 0 ? f.shots[g.sh] : null, c = clock(g.t, g.h); return { s: g.s, m: c.m, x: c.x, min: c.s, pid: g.own ? null : id(g.s, g.n), name: g.own ? g.n : nameOf(id(g.s, g.n)) || g.n, apid: g.a ? id(g.s, g.a) : null, assist: g.a ? nameOf(id(g.s, g.a)) || g.a : "", own: !!g.own, st: sh ? sh.st : "", xg: sh ? sh.xg : 0, d: sh ? sh.d : 0, hd: !!(sh && sh.hd), pen: !!(sh && sh.pen), sx: sh ? sh.x : 0, sy: sh ? sh.y : 0, path: g.path, h, a }; });
      F.reds = f.ev.filter(e => e[0] === "red").map(e => ({ s: e[1], min: clock(e[2], e[3]).s, m: clock(e[2], e[3]).m, name: nameOf(id(e[1], e[4])) || e[4] })); F.pens = f.shots.filter(q => q.pen).map(q => ({ s: q.s, name: nameOf(id(q.s, q.n)) || q.n, min: clock(q.t, q.h).s, goal: q.o === "goal" })); F.xg = f.stats.xg; F.stats = f.stats; }
    return F; }
  const kitOf = c => { const C = club(c); return Object.assign(Kit.defaults(c, C.kit.a, C.kit.b, C.kit.pattern), (window.FMSoc && FMSoc.kitsOf(c)) || {}).home; };
  let uidN = 0; const uid = () => "ff" + (++uidN);   // a shirt drawn twice must not share its clip-path: the first copy may sit on a hidden page
  function mug(pid, c, s) { let h = ""; try { h = X().face(pid, c, s); } catch (e) {} if (/<img/.test(h)) return `<span class="ff-mug" style="width:${s}px;height:${s}px">${h}</span>`; try { const k = kitOf(c), n = (P(pid) || {}).num || ""; return `<span class="ff-shirt" style="width:${s}px;height:${s}px">${Kit.svg(Object.assign({}, k, { crestAt: "left" }), s, uid(), "")}<b style="font-size:${Math.round(s * .36)}px">${n}</b></span>`; } catch (e) { return ""; } }
  const winTxt = F => F.win < 0 ? `${club(F.h).name} ${F.hs}–${F.as} ${club(F.a).name}` : F.win === 0 ? `${club(F.h).name} ${F.hs}–${F.as} ${club(F.a).name}` : `${club(F.a).name} ${F.as}–${F.hs} ${club(F.h).name}`;

  /* ---------- actions and entry points ---------- */
  document.addEventListener("click", e => { const b = e.target && e.target.closest && e.target.closest('[data-o^="ff-"]'); if (!b || b.disabled) return; const f = FF.acts[b.dataset.o]; if (!f) return; e.preventDefault(); e.stopPropagation(); if (window.MO && e.isTrusted) sound(b.dataset.snd || "next"); try { f(b, e); } catch (x) { console.error("feat", x); } }, true);
  let raf = 0; const run = () => { raf = 0; const fr = document.getElementById("front"); if (!fr || !fr.classList.contains("fm") || !fr.classList.contains("on") || !ready()) return; const s = X().screen(); for (const f of FF.after) try { f(s, fr); } catch (x) { console.error("feat", x); } };
  const later = () => { if (!raf) raf = requestAnimationFrame(run); };
  const fr0 = document.getElementById("front"); if (fr0) new MutationObserver(L => { if (L.some(m => [...m.addedNodes].some(n => n.nodeType === 1 && !n.dataset.ff))) later(); }).observe(fr0, { childList: true, subtree: false }); later();

  /* ---------- a full-screen place of its own: one at a time, closes with Escape, the controller's B or its own Back button ---------- */
  let ov = null; function open(cls, label, html) { close(true); const back = document.activeElement; ov = document.createElement("div"); ov.className = "ffov " + cls; ov.setAttribute("role", "dialog"); ov.setAttribute("aria-modal", "true"); ov.setAttribute("aria-label", label); ov.innerHTML = html; ov._back = back; document.body.appendChild(ov); document.body.classList.add("ffopen"); requestAnimationFrame(() => ov && ov.classList.add("on")); const b = ov.querySelector("[data-first]") || ov.querySelector("button"); if (b) b.focus({ preventScroll: true }); return ov; }
  function close(now) { if (!ov) return; const el = ov; ov = null; try { el._off && el._off(); } catch (e) {} document.body.classList.remove("ffopen"); el.classList.remove("on"); el.inert = true; if (now) el.remove(); else setTimeout(() => el.remove(), calm() ? 0 : 200); if (!now && el._back && el._back.isConnected) el._back.focus({ preventScroll: true }); }
  FF.acts["ff-close"] = () => { sound("close"); close(); };
  addEventListener("keydown", e => { if (!ov) return; if (e.key === "Escape") { if (document.querySelector("#dkopt")) return; e.preventDefault(); e.stopImmediatePropagation(); if (ov._esc && ov._esc()) return; sound("close"); close(); return; } if (ov._key && ov._key(e)) { e.preventDefault(); e.stopImmediatePropagation(); return; }
    if (e.key === "Tab") { const L = [...ov.querySelectorAll("button, input, select, a[href]")].filter(x => !x.disabled && x.getClientRects().length), i = L.indexOf(document.activeElement); if (!L.length) return; if (e.shiftKey ? i <= 0 : i === L.length - 1) { e.preventDefault(); L[e.shiftKey ? L.length - 1 : 0].focus(); } } }, true);

  Object.assign(FF, { X, S, esc, hash, rng, ord, surname, store, calm, sound, ready, file, files, peek, fact, mug, kitOf, uid, all, done, table, P, club, mgr, winTxt, clock, open, close, get ov() { return ov; }, W, H,
    inbox: c => { const out = []; if (!ready()) return out; for (const f of FF.inboxers) try { out.push(...f(c)); } catch (x) { console.error("feat inbox", x); } return out.filter(i => i.t <= X().now()); }, _mem: MEM, busy: () => Q.length + Object.keys(JOBS).length });
})();
