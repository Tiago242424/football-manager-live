/* immerse.js: match-day touches around the pitch (presentation only; reads window.__fm and never writes to the match).
   - broadcast card before a solo match, with Skip (online has its own line-up intro)
   - after a goal: a slim match pulse beside the play (scorer and rating, momentum, the table as it stands, the round's other scores)
   - Replay button and R key for the last goal or big chance
   - referee notices through gameNotify, only for events the engine logged
   - the "skipped to" cue, and the chance-zoom switch in the match settings
   Our own design and words; ideas from watching World League Football being played. */
(() => {
  "use strict";
  const F = () => window.__fm, $ = id => document.getElementById(id), B = document.body, RM = matchMedia("(prefers-reduced-motion: reduce)");
  const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const sur = n => String(n || "").replace(/^\S+\s/, ""), MIN = t => Math.max(1, Math.ceil((t || 0) / 60)), phone = () => innerWidth < 700;
  const online = () => !!(window.__online && window.__online.on);
  const lum = h => { const c = String(h || "").replace("#", ""); return c.length === 6 ? (parseInt(c.slice(0, 2), 16) * 299 + parseInt(c.slice(2, 4), 16) * 587 + parseInt(c.slice(4, 6), 16) * 114) / 1000 : 0; };
  const CSS = `
  #czvig { position: fixed; inset: 0; z-index: 5; pointer-events: none; opacity: 0; visibility: hidden; background: radial-gradient(ellipse 72% 72% at 50% 48%, transparent 52%, rgba(3,6,10,.42) 82%, rgba(3,6,10,.78) 100%); }
  #czsting { position: fixed; inset: 0; z-index: 7; pointer-events: none; overflow: hidden; visibility: hidden; } #czsting.on { visibility: visible; } #czsting i { position: absolute; top: -4%; bottom: -4%; left: -22%; width: 144%; transform: translateX(-135%); background: #0b1016; } #czsting i:nth-child(2) { background: color-mix(in srgb, var(--k) 45%, #fff); left: -21%; } #czsting i:nth-child(3) { background: linear-gradient(100deg, color-mix(in srgb, var(--k) 82%, #000), var(--k)); left: -20%; }
  /* while the camera is in close the picture belongs to the play: talk, tips and chips step back, the controls dim until touched */
  body.wlfm .wlcm, body.wlfm .wlas, body.wlfm #coach, body.wlfm #gn-host, body.wlfm .wlac, body.wlfm .imb, body.wlfm .imk, body.wlfm .wlbar { transition: opacity .28s cubic-bezier(.23,1,.32,1); }
  body.wlfm.czon .wlcm, body.wlfm.czon .wlas, body.wlfm.czon #coach, body.wlfm.czon #gn-host, body.wlfm.czon .wlac, body.wlfm.czon .imk, body.wlfm.czon .imb { opacity: 0 !important; pointer-events: none !important; } body.wlfm.czon .wlbar:not(:hover):not(:focus-within) { opacity: .34; }
  .imb { position: fixed; z-index: 9; right: calc(12px + env(safe-area-inset-right, 0px)); bottom: calc(54px + env(safe-area-inset-bottom, 0px)); height: 34px; display: none; align-items: center; gap: 7px; padding: 0 12px; border: 0; border-radius: 17px; background: #fff; color: #0b1118; font: 700 12px system-ui; cursor: pointer; box-shadow: 0 4px 14px rgba(0,0,0,.35); }
  body.wlfm .imb.on { display: inline-flex; } .imb svg { width: 15px; height: 15px; fill: none; stroke: currentColor; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; } .imb kbd { font: 800 10px system-ui; border: 1px solid #b9c1c9; border-radius: 4px; padding: 1px 5px; color: #3a4450; }
  body:has(.wlas.on) .imb, body:has(#coach.on) .imb, body.wlpreon .imb, body:has(.wlov.on) .imb, body:has(#wlft.on) .imb { display: none !important; }
  .mpulse { position: fixed; z-index: 8; top: 66px; width: 288px; background: rgba(13,20,29,.94); color: #eef2f6; border: 1px solid rgba(255,255,255,.1); border-radius: 12px; overflow: hidden; box-shadow: 0 14px 38px rgba(0,0,0,.45); font: 500 12.5px/1.35 system-ui; font-variant-numeric: tabular-nums; opacity: 0; visibility: hidden; transform: translateX(var(--sx, -16px)); transition: opacity .25s, transform .35s cubic-bezier(.2,.9,.3,1), visibility 0s .3s; }
  .mpulse.l { left: calc(12px + env(safe-area-inset-left, 0px)); } .mpulse.r { right: calc(12px + env(safe-area-inset-right, 0px)); top: 164px; --sx: 16px; } .mpulse.on { opacity: 1; visibility: visible; transform: none; transition-delay: 0s; }
  .mpulse header { display: grid; grid-template-columns: 34px 1fr auto 26px; gap: 9px; align-items: center; padding: 9px 8px 9px 11px; border-top: 3px solid var(--k); } .mpulse header > i { width: 34px; height: 34px; border-radius: 50%; display: grid; place-items: center; font: 800 14px system-ui; background: var(--k); color: var(--kt); border: 2px solid rgba(255,255,255,.75); }
  .mpulse header b { display: block; font: 800 15px/1.15 system-ui; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } .mpulse header small { color: #a5b1be; font-size: 11.5px; } .mpulse header > span:last-of-type { font: 800 14px system-ui; background: #2e9d4f; color: #fff; border-radius: 5px; padding: 3px 7px; }
  .mpulse button.x { all: unset; cursor: pointer; width: 26px; height: 26px; border-radius: 6px; text-align: center; color: #a5b1be; font: 700 15px/26px system-ui; } .mpulse button:focus-visible, .imb:focus-visible, .imc button:focus-visible { outline: 2px solid #5fd068; outline-offset: 2px; }
  .mpulse section { padding: 7px 11px 8px; border-top: 1px solid rgba(255,255,255,.08); } .mpulse h6 { margin: 0 0 4px; font: 700 11.5px system-ui; color: #a5b1be; display: flex; justify-content: space-between; } .mpulse svg.mo { display: block; width: 100%; height: 38px; }
  .mpulse table { width: 100%; border-collapse: collapse; } .mpulse td { padding: 2.5px 3px; font-size: 12px; } .mpulse td:first-child { width: 20px; color: #a5b1be; } .mpulse td.a { width: 14px; font-weight: 800; } .mpulse td.a.u { color: #5fd068; } .mpulse td.a.d { color: #ff7b72; } .mpulse td.n { text-align: right; width: 26px; } .mpulse td.t { text-align: left; max-width: 130px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } .mpulse tr.me td { background: rgba(255,255,255,.09); font-weight: 700; }
  .mpulse ul { list-style: none; margin: 0; padding: 0; } .mpulse li { display: grid; grid-template-columns: 1fr 44px 1fr; gap: 6px; font-size: 12px; padding: 1.5px 0; } .mpulse li span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } .mpulse li span:first-child { text-align: right; } .mpulse li b { text-align: center; font-weight: 800; } .mpulse li b.q { font-weight: 500; color: #a5b1be; }
  body.wlfm #bcgl { display: none; } body.imgoal #bcgoal { display: none !important; } body.imgoal #coach, body.imgoal .wlas { opacity: 0 !important; pointer-events: none !important; }   /* one goal graphic at a time: the banner, then the pulse */
  body.rpon #wlev, body.wlfm .u27-khint { display: none !important; }
  .mpulse button.f { all: unset; box-sizing: border-box; cursor: pointer; width: 100%; padding: 8px 11px; border-top: 1px solid rgba(255,255,255,.08); font: 700 12px system-ui; color: #cfe9d2; }
  .imk { position: fixed; z-index: 8; left: 50%; top: calc(104px + env(safe-area-inset-top, 0px)); transform: translate(-50%, -6px); display: flex; align-items: center; gap: 8px; padding: 6px 13px; border-radius: 16px; background: rgba(12,18,26,.82); color: #fff; font: 700 13px system-ui; font-variant-numeric: tabular-nums; opacity: 0; transition: opacity .25s, transform .25s; pointer-events: none; } .imk.on { opacity: 1; transform: translate(-50%, 0); } .imk svg { width: 14px; height: 14px; fill: currentColor; }
  .imc { position: fixed; inset: 0; z-index: 41; display: grid; place-items: center; padding: 16px; background: rgba(7,12,18,.72); opacity: 0; visibility: hidden; transition: opacity .35s, visibility 0s .35s; } .imc.on { opacity: 1; visibility: visible; transition-delay: 0s; }
  .imc > div { width: min(860px, 100%); background: #101924; color: #fff; border-radius: 14px; overflow: hidden; box-shadow: 0 24px 70px rgba(0,0,0,.6); }
  .imc .h { display: flex; justify-content: space-between; gap: 12px; padding: 13px 20px; background: var(--bc-bg, #0b1f3a); font: 700 14px system-ui; } .imc .h b { color: var(--bc-acc, #f2c14e); }
  .imc .m { display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 14px; padding: 38px 20px 34px; text-align: center; } .imc .c { display: grid; justify-items: center; gap: 12px; min-width: 0; } .imc .c svg { width: 104px; height: 104px; } .imc .c b { font: 800 clamp(20px, 3.6vw, 36px)/1.05 "Barlow Condensed", system-ui; overflow-wrap: anywhere; } .imc .c i { width: 64px; height: 4px; border-radius: 2px; background: var(--k); }
  body:has(#imintro.on) #bcintro { display: none !important; }
  .imc .v { font: 800 22px system-ui; color: #a5b1be; }
  .imc .f { display: flex; justify-content: space-between; align-items: center; gap: 12px; padding: 12px 20px; border-top: 1px solid rgba(255,255,255,.1); font: 600 13.5px system-ui; color: #c3ccd6; } .imc .f button { border: 0; border-radius: 18px; height: 36px; padding: 0 20px; background: #fff; color: #0b1118; font: 700 13px system-ui; cursor: pointer; }
  .imc.on .c:first-child { animation: imL .55s cubic-bezier(.2,.9,.3,1); } .imc.on .c:last-child { animation: imR .55s cubic-bezier(.2,.9,.3,1); } @keyframes imL { from { transform: translateX(-40px); opacity: 0; } } @keyframes imR { from { transform: translateX(40px); opacity: 0; } }
  @media (max-width: 699px) {
    .imb { right: auto; left: calc(8px + env(safe-area-inset-left, 0px)); bottom: calc(56px + env(safe-area-inset-bottom, 0px)); height: 32px; } .imb kbd { display: none; }
    .mpulse.l, .mpulse.r { left: 8px; right: 8px; width: auto; top: auto; bottom: calc(96px + env(safe-area-inset-bottom, 0px)); --sx: 0; } .mpulse.l.mptop { bottom: auto; top: calc(54px + env(safe-area-inset-top, 0px)); }
    body.wlfm .gfx-in { gap: 10px; padding: 10px 12px; } body.wlfm .gfx-w { font-size: 40px; } body.wlfm .gfx-who { font-size: 20px; } body.wlfm .gfx-s { padding: 6px 9px; } body.wlfm .gfx-s small { display: none; } body.wlfm .gfx-d { flex: 1; }
    body.rpon #bcbar, body.rpon #wxchip { visibility: hidden; }
    body.czon #coach, body.czon .wlas { opacity: 0 !important; pointer-events: none !important; } body.czon #wlc1 { display: none; }
    .mpulse .o, .mpulse .mo6 { display: none; } .mpulse header { padding: 6px 6px 6px 10px; } .mpulse section { padding: 5px 10px 6px; } .mpulse button.f { padding: 7px 10px; } body:has(.mpulse.on:not(.mptop)) .wlcm { visibility: hidden; }
    body.wlfm #gn-host { top: calc(52px + env(safe-area-inset-top, 0px)); bottom: auto; right: 8px; width: calc(100vw - 16px); } body.wlfm #gn-host .gn { padding: 7px 8px 7px 11px; } body.wlfm:has(.mpulse.mptop.on) #gn-host { display: none; }
    .imc .c svg { width: 66px; height: 66px; } .imc .m { padding: 26px 12px 22px; } .imc .h, .imc .f { padding: 10px 14px; font-size: 12.5px; }
  }
  @media (prefers-reduced-motion: reduce) { .mpulse, .imk, .imc { transition: none; transform: none; } .imk { transform: translateX(-50%); } .imc.on .c { animation: none !important; } }`;
  function mount() { if ($("imcss")) return; const st = document.createElement("style"); st.id = "imcss"; st.textContent = CSS; document.head.appendChild(st);
    const add = h => { const t = document.createElement("template"); t.innerHTML = h.trim(); B.appendChild(t.content.firstChild); };
    add(`<button type="button" class="imb" id="imrp" aria-label="Replay the last goal or chance, key R"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12a8 8 0 1 0 2.6-5.9M4 4v5h5"/></svg><span>Replay</span><kbd>R</kbd></button>`);
    add(`<div class="mpulse" id="impulse" role="complementary" aria-label="Match pulse after the goal"></div>`); add(`<div class="imk" id="imskip" role="status"></div>`);
    $("imrp").onclick = () => replay(); $("impulse").addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; const full = b.classList.contains("f"); close(); if (full && window.WLFM) WLFM.pulse(); }); }

  /* ---- replay on demand ---- */
  let rpUntil = 0, rpClip = null;
  function replay() { const z = F() && F().cz; if (!z || !z.replay()) return false; rpUntil = performance.now() + 1500; return true; }
  addEventListener("keydown", e => { const f = F(); if (!f || !f.m || !B.classList.contains("inmatch") || e.defaultPrevented) return; const t = e.target;
    if (t && t.closest && t.closest("input, textarea, select, [contenteditable=''], [contenteditable=true]")) return;
    if ((e.key === "r" || e.key === "R") && !e.metaKey && !e.ctrlKey && !e.altKey && !e.repeat) { if (B.classList.contains("wlpreon") || document.querySelector(".wlov.on")) return; if (replay()) e.preventDefault(); }
    else if (e.key === "Escape") { if ($("imintro") && $("imintro").classList.contains("on")) $("imintro").querySelector("button").click(); else if ($("impulse") && $("impulse").classList.contains("on")) close(); } });

  /* ---- the pulse beside the play after a goal ---- */
  let pT = 0, pEnd = 0, sawMoment = false;
  function close() { const el = $("impulse"); if (el) el.classList.remove("on"); B.classList.remove("imgoal"); pEnd = 0; clearTimeout(pT); const z = F() && F().cz; if (z) z.inset(0, 0); }
  function rows(m) {                                 // the table as it stands: online from the league, solo from the career, always with this match's live score added
    const f = F(); if (online()) { try { return window.__online.roundNow(); } catch (e) { return null; } }
    const G = f.G; if (!G || !G.live || !f.CR || !f.CR.table) return null; const h = G.clubs[f.flip ? G.live.opp : G.mine], a = G.clubs[f.flip ? G.mine : G.live.opp], T = f.CR.table(G), before = T.map(x => x.i), R = T.map(x => Object.assign({}, x)), sm = m.score[0], so = m.score[1], x = R.find(r => r.i === G.mine), y = R.find(r => r.i === G.live.opp); if (!h || !a || !x || !y) return null;
    x.p++; y.p++; x.gf += sm; x.ga += so; y.gf += so; y.ga += sm; if (sm === so) { x.pts++; y.pts++; } else (sm > so ? x : y).pts += 3; R.sort((p, q) => q.pts - p.pts || (q.gf - q.ga) - (p.gf - p.ga) || q.gf - p.gf || p.i - q.i);
    return { rows: R.map((r, i) => ({ pos: i + 1, was: before.indexOf(r.i) + 1, name: r.name, p: r.p, gd: r.gf - r.ga, pts: r.pts, me: r.i === G.mine ? 0 : r.i === G.live.opp ? 1 : -1 })), others: [] }; }
  function momentum(m) { const T = window.WLFM && WLFM.T, c = F().colors || {}, fl = F().flip ? -1 : 1; if (!T || !T.mom || !T.mom.length) return ""; const n = Math.max(18, T.mom.length), w = 264 / n, v = Array.from({ length: n }, (_, i) => (T.mom[i] || 0) * fl), mx = Math.max(0.5, ...v.map(Math.abs));
    return `<svg class="mo" viewBox="0 0 264 38" preserveAspectRatio="none" role="img" aria-label="Momentum through the match"><path d="M0 19H264" stroke="rgba(255,255,255,.2)"/>${v.map((q, i) => { const h = Math.abs(q) / mx * 17; return `<rect x="${(i * w + 1).toFixed(1)}" y="${(q > 0 ? 19 - h : 19).toFixed(1)}" width="${(w - 2).toFixed(1)}" height="${h.toFixed(1)}" fill="${(q > 0) === (fl > 0) ? c.home : c.away}" stroke="rgba(255,255,255,.45)" stroke-width=".6"/>`; }).join("")}</svg>`; }
  function goal(m, e, o) { try { mount(); clearTimeout(pT); if (!o.hold) return;                                 // only where the view can wait: a live view that cannot is left clear
      B.classList.add("imgoal"); setTimeout(() => { if (!pEnd) B.classList.remove("imgoal"); }, 9000); sawMoment = true; const go = n => { const z = F() && F().cz; if (z && (z.moment || z.replaying) && n < 80) { pT = setTimeout(() => go(n + 1), 250); return; } show(m, e, o); }; pT = setTimeout(() => go(0), o.rm ? 3400 : 4700);   // after the replay, beside the restart: never on top of the goal
      } catch (x) {} }
  function show(m, e, o) { const f = F(); if (!f || f.m !== m || m.phase === "full" || !B.classList.contains("wlfm")) return; const el = $("impulse"), own = e.type === "owngoal", c = f.colors || {}, k = e.team ? c.away : c.home, p = m.players.find(q => q.name === e.name), key = e.name || e.team + "#" + e.num;
    let rt = null; try { rt = Sim.rating((m.ps || {})[key] || {}, p ? p.role : "ST"); } catch (x) {} const n = ((m.ps || {})[key] || {}).g || 0, D = rows(m), gi = window.GoalRead ? GoalRead.info(m, e) : null;
    let tb = ""; if (D && D.rows.length) { const mv = D.rows.some(r => r.p > 1), mine = D.rows.findIndex(r => r.me >= 0 && (f.ME < 0 || r.me === f.ME)), cnt = phone() ? 3 : 6, a = Math.max(0, Math.min(D.rows.length - cnt, (mine < 0 ? 0 : mine) - (cnt >> 1)));
      tb = `<section><h6>Table as it stands</h6><table>${D.rows.slice(a, a + cnt).map(r => `<tr class="${r.me >= 0 ? "me" : ""}"><td>${r.pos}</td><td class="a ${!mv ? "" : r.pos < r.was ? "u" : r.pos > r.was ? "d" : ""}">${!mv ? "" : r.pos < r.was ? "↑" : r.pos > r.was ? "↓" : ""}</td><td class="t">${esc(r.name)}</td><td class="n">${r.p}</td><td class="n">${r.gd > 0 ? "+" : ""}${r.gd}</td><td class="n"><b>${r.pts}</b></td></tr>`).join("")}</table></section>`;
      if (D.others && D.others.length) tb += `<section class="o"><h6>Other matches</h6><ul>${D.others.slice(0, 4).map(x => `<li><span>${esc(x.h)}</span>${x.s ? `<b>${x.s[0]}–${x.s[1]}</b>` : `<b class="q">${x.live ? "live" : new Date(x.at).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" })}</b>`}<span>${esc(x.a)}</span></li>`).join("")}</ul></section>`; }
    el.innerHTML = `<header><i>${own ? "OG" : e.num || ""}</i><div><b>${esc(own ? "Own goal" : e.name || f.NAMES[e.team])}</b><small>${MIN(e.t)}'${own ? " · " + esc(f.NAMES[e.team]) : n > 1 ? " · " + n + " goals today" : gi && gi.cap ? " · " + esc(gi.cap) : ""}</small></div>${rt != null && !own ? `<span title="Match rating">${rt.toFixed(1)}</span>` : "<span hidden></span>"}<button type="button" class="x" aria-label="Close">×</button></header>
      <section class="mo6"><h6><span>Momentum</span><span>xG ${m.stats.xg[f.flip ? 1 : 0].toFixed(2)} – ${m.stats.xg[f.flip ? 0 : 1].toFixed(2)}</span></h6>${momentum(m)}</section>${tb}<button type="button" class="f">Open full match pulse</button>`;
    el.style.setProperty("--k", k); el.style.setProperty("--kt", lum(k) > 150 ? "#0b1118" : "#fff"); const right = !o.gx; el.className = "mpulse " + (right ? "r" : "l") + (o.gx && phone() ? " mptop" : ""); void el.offsetWidth; el.classList.add("on");   // on the side away from the goal that was scored in
    f.cz.inset(right ? 0 : 300, right ? 300 : 0); pEnd = performance.now() + 7500; sawMoment = false; }

  /* ---- the referee: only what the engine logged. Returns true when it has shown the event, so the old toast stays quiet ---- */
  function ref(m, e) { if (!window.gameNotify || !B.classList.contains("wlfm")) return false; const f = F(), pl = m.players.find(p => p.team === e.team && p.num === e.num), nm = sur(e.name || pl && pl.name) || (e.num ? "No. " + e.num : ""), team = f.NAMES[e.team] || "", mn = " " + MIN(e.t) + "'", mine = f.ME >= 0 && e.team === f.ME, N = (tone, title, body) => { gameNotify({ tone, title, body, ms: 4200 }); return true; };
    if (e.type === "yellow") return N(mine ? "warn" : "info", "Yellow card · " + nm + mn, team + ". One more and he is off.");
    if (e.type === "red") return N(mine ? "bad" : "good", "Red card · " + nm + mn, team + " are down to " + m.players.filter(p => p.team === e.team && !p.off).length + " men.");
    if (e.type === "penalty") return N(mine ? "good" : f.ME >= 0 ? "bad" : "info", "Penalty to " + team + mn, "The referee points to the spot.");
    if (e.type === "offside" && !phone() && m.time - e.t < 6) { N("info", "Offside · " + nm + mn, e.m != null && e.m > 0 ? team + ". " + (+e.m).toFixed(1) + " m beyond the line." : team + "."); return true; }
    return false; }

  /* ---- the time skip ---- */
  let kT = 0; function skipped(m) { mount(); const el = $("imskip"); el.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 5l8 7-8 7zM12 5l8 7-8 7z"/></svg>${MIN(m.time)}'`; el.classList.add("on"); clearTimeout(kT); kT = setTimeout(() => el.classList.remove("on"), 1300); }

  /* ---- the broadcast card before a solo match ---- */
  function intro(done) { const f = F(), G = f && f.G; if (!G || online() || !f.m || f.m.tick > 60) return done(); mount(); let el = $("imintro"); if (!el) { el = document.createElement("div"); el.id = "imintro"; el.className = "imc"; el.setAttribute("role", "dialog"); el.setAttribute("aria-label", "Match introduction"); B.appendChild(el); }
    const c = f.colors || {}, h = f.flip ? 1 : 0, a = 1 - h, idx = t => t === 0 ? G.mine : G.live ? G.live.opp : -1, crest = t => { const i = idx(t), C = G.clubs[i]; try { return (window.Badge2 || Badge).svg({ name: C.name, a: C.kit.a, b: C.kit.b, year: 1890 + ((G.seed || 0) + i * 17) % 70, seed: G.seed || 0, idx: i }, 104); } catch (e) { return ""; } }, wx = { clear: "Clear", rain: "Rain", snow: "Snow" }[f.wx] || "", ven = !f.flip && G.stadium && G.stadium.name || f.NAMES[h] + " ground";
    el.innerHTML = `<div><div class="h"><b>${esc((window.Broadcast || {}).key || "Liga Lusitana")}</b><span>Matchday ${G.round + 1}</span></div><div class="m"><div class="c" style="--k:${h ? c.away : c.home}">${crest(h)}<b>${esc(f.NAMES[h])}</b><i></i></div><span class="v">v</span><div class="c" style="--k:${a ? c.away : c.home}">${crest(a)}<b>${esc(f.NAMES[a])}</b><i></i></div></div><div class="f"><span>${esc(ven)}${wx ? " · " + wx : ""}</span><button type="button">Skip</button></div></div>`;
    let t = 0, over = false; const end = () => { if (over) return; over = true; clearTimeout(t); el.classList.remove("on"); done(); }; el.querySelector("button").onclick = end; el.classList.add("on"); el.querySelector("button").focus({ preventScroll: true }); t = setTimeout(end, 4200); }

  function loop() { requestAnimationFrame(loop); const f = F(); if (!f || !f.cz || !f.m) return; if (!B.classList.contains("wlfm")) { if (pEnd) close(); return; } mount(); const now = performance.now(), z = f.cz, C = z.clip;
    if (C !== rpClip) { rpClip = C; if (C) rpUntil = now + 14000; } if (z.moment || z.replaying) rpUntil = Math.max(rpUntil, now + 6000);   // the button stays through the moment, the replay and the restart
    const rb = !!C && z.canReplay && now < rpUntil, el = $("imrp"); if (el.classList.contains("on") !== rb) el.classList.toggle("on", rb);
    if (pEnd) { if (sawMoment && !z.moment && !z.replaying) { sawMoment = false; pEnd = Math.min(pEnd, now + 2600); } if (now > pEnd || f.m.phase === "full" || document.querySelector(".wlov.on")) close(); } }
  requestAnimationFrame(loop);
  window.Immerse = { goal, ref, skipped, intro, replay, close };
})();
