/* round.js: one notification system for the whole game + small anti-slop passes.
   gameNotify({tone:'good'|'warn'|'bad'|'info', title, body, go, group, ms, auto}) — max 3 visible, grouped by `group`
   (repeat bumps a ×N count), click opens `go` (a data-o screen), × dismisses, Esc closes the newest, polite live region.
   Events detected automatically (auto:true) stay off in automated browsers unless window.roundLive is set (ui30 pattern). */
(() => {
  "use strict";
  const RM = matchMedia("(prefers-reduced-motion: reduce)"), MAX = 3;
  let host; const live = [];
  function ensure() { if (host) return host; host = document.createElement("section"); host.id = "gn-host"; host.setAttribute("aria-live", "polite"); host.setAttribute("aria-label", "Notifications"); document.body.appendChild(host); return host; }
  function go(o) { const f = document.getElementById("front"); if (!o || !f) return; const t = document.createElement("button"); t.dataset.o = o; t.hidden = true; f.prepend(t); t.click(); t.remove(); }
  function close(n) { const i = live.indexOf(n); if (i >= 0) live.splice(i, 1); clearTimeout(n._t); n.classList.add("out"); setTimeout(() => n.remove(), RM.matches ? 0 : 160); }
  function arm(n, ms) { clearTimeout(n._t); n._t = setTimeout(() => close(n), ms); }
  function gameNotify(o) {
    if (!o || !o.title) return null;
    if (o.auto && navigator.webdriver && !window.roundLive) return null;
    ensure(); const tone = ["good", "warn", "bad", "info"].includes(o.tone) ? o.tone : "info", ms = o.ms || (tone === "bad" ? 8000 : 5500);
    if (o.group) { const g = live.find(n => n.dataset.g === o.group); if (g) { g._n++; g.querySelector(".gn-n").textContent = "×" + g._n; g.querySelector("b").textContent = o.title; g.querySelector(".gn-b").textContent = o.body || ""; arm(g, ms); return g; } }
    const n = document.createElement("div"); n.className = "gn gn-" + tone; n._n = 1; if (o.group) n.dataset.g = o.group;
    n.setAttribute("role", tone === "bad" ? "alert" : "status");
    const ic = { good: "circle-check", warn: "triangle-alert", bad: "circle-x", info: "info" }[tone];
    n.innerHTML = `<span class="gn-i">${window.IC ? IC(ic) : ""}</span><button type="button" class="gn-m"><b></b><span class="gn-b"></span></button><span class="gn-n"></span><button type="button" class="gn-x" aria-label="Dismiss">${window.IC ? IC("x") : "×"}</button>`;
    n.querySelector("b").textContent = o.title; n.querySelector(".gn-b").textContent = o.body || "";
    const m = n.querySelector(".gn-m"); if (o.go) m.onclick = () => { go(o.go); close(n); }; else m.tabIndex = -1, m.classList.add("nogo");
    n.querySelector(".gn-x").onclick = () => close(n);
    n.addEventListener("pointerenter", () => clearTimeout(n._t)); n.addEventListener("pointerleave", () => arm(n, 2000));
    host.prepend(n); live.unshift(n); while (live.length > MAX) close(live[live.length - 1]);
    arm(n, ms); return n;
  }
  window.gameNotify = gameNotify;
  addEventListener("keydown", e => { if (e.key === "Escape" && live.length && host.contains(document.activeElement)) { close(live[0]); e.stopPropagation(); } }, true);

  /* Route older popups through it: polish toasts (user feedback, always shown) and ui30 level-up badges */
  function hook() {
    if (window.polishToast && !window.polishToast._gn) { const f = (msg, opt = {}) => { const n = gameNotify({ tone: opt.tone || "info", title: msg, ms: opt.ms }); if (n && opt.action) { const b = document.createElement("button"); b.type = "button"; b.className = "gn-a"; b.textContent = opt.action; b.onclick = () => { opt.onAction && opt.onAction(); close(n); }; n.insertBefore(b, n.querySelector(".gn-x")); } return () => n && close(n); }; f._gn = 1; window.polishToast = f; }
    if (window.gpAchieve && !window.gpAchieve._gn) { const f = (t, s) => gameNotify({ tone: "good", title: t, body: s, group: "lvl:" + s }); f._gn = 1; window.gpAchieve = f; }
  }

  /* Automatic events from the league economy (read-only, replay-safe: diff of what already exists) */
  let base = null, lastPoll = 0;
  function snap() { try { const O = window.__online; if (!O || !O.scan) return null; const c = O.scan.myClub(); if (c == null || c < 0) return null; const E = O.scan.econ(O.scan.now()), P = E.players || {};
    return { c, E, P, feed: ((E.mk && E.mk.feed) || []).length, prod: (E.prodLog || []).length, cash: E.cash ? E.cash[c] : null }; } catch (e) { return null; } }
  function poll() {
    if (navigator.webdriver && !window.roundLive) return; const t = performance.now(); if (t - lastPoll < 3000) return; lastPoll = t;
    const s = snap(); if (!s) return; if (!base || base.c !== s.c) { base = s; return; }
    const { c, E, P } = s, nm = id => (P[id] && P[id].name) || "A player";
    ((E.mk && E.mk.feed) || []).slice(base.feed).forEach(x => { if (x.to === c) gameNotify({ auto: 1, tone: "good", title: "Transfer complete: " + nm(x.pid), body: "He has joined your squad.", go: "squad", group: "tin" });
      else if (x.from === c) gameNotify({ auto: 1, tone: "info", title: "Sold: " + nm(x.pid), body: "The fee is in your bank.", go: "finances", group: "tout" }); });
    (E.prodLog || []).slice(base.prod).forEach(x => { if (x.club !== c) return; if (x.kind === "signed") gameNotify({ auto: 1, tone: "good", title: "Youth auction won", body: nm(x.pid) + " joins the academy.", go: "mkacad" });
      else if (x.kind === "outbid") gameNotify({ auto: 1, tone: "warn", title: "Outbid in the youth auction", body: nm(x.pid), go: "market" }); });
    base = s;
  }
  /* Matchday: goals and full time, from the live match header if present */
  let lastScore = null;
  function match() { if (navigator.webdriver && !window.roundLive) return; const b = document.querySelector(".mxscore, #score"); if (!b) { lastScore = null; return; } const t = b.textContent.trim(); if (lastScore && t !== lastScore && /\d+\s*[–:-]\s*\d+/.test(t)) gameNotify({ auto: 1, tone: "info", title: "Goal", body: "Score now " + t, group: "goal" }); lastScore = t; }

  /* Slop passes: "−€0" reads as a cost, show €0; make hidden legacy layers inert */
  function zeros(root) { root.querySelectorAll(".neg, .tneg").forEach(b => { if (/^[−-]\s?€0$/.test(b.textContent.trim())) { b.textContent = "€0"; b.classList.remove("neg", "tneg"); } }); }
  function inertOld() { document.querySelectorAll(".dock, .fldock, #sheet").forEach(el => { const hid = !el.getClientRects().length; if (hid && !el.inert) { el.inert = true; el.setAttribute("aria-hidden", "true"); } else if (!hid && el.inert) { el.inert = false; el.removeAttribute("aria-hidden"); } }); }
  let q = false;
  function dupEyebrow() { document.querySelectorAll(".ofcclose").forEach(p => { const h = [...p.querySelectorAll("h2,h3,h4,b,strong,header *")].filter(e => e.children.length === 0 && e.textContent.trim()); for (let i = 0; i + 1 < h.length && i < 4; i++) if (h[i].textContent.trim().toLowerCase() === h[i + 1].textContent.trim().toLowerCase()) { h[i].classList.add("gn-dupe"); break; } }); }
  /* one nav model: a page tab that repeats a section tab (same destination) is dropped from the page row */
  function navTidy(f) { const sec = f.querySelector("nav.fpsec"); if (!sec) return; const have = new Set([...sec.querySelectorAll("button[data-o]")].map(b => b.dataset.o));
    f.querySelectorAll(".fmsub > button[data-o]").forEach(b => { const dup = have.has(b.dataset.o) && !b.dataset.k; if (dup !== b.hidden) b.hidden = dup; }); }
  function tick() { q = false; hook(); dupEyebrow(); const fr = document.getElementById("front"); if (fr) navTidy(fr); const f = document.getElementById("front"); if (f) zeros(f); inertOld(); }
  function boot() { new MutationObserver(() => { if (!q) { q = true; requestAnimationFrame(tick); } }).observe(document.body, { childList: true, subtree: true }); setInterval(() => { poll(); match(); }, 1000); tick(); }
  window.round = { poll, notify: gameNotify };
  document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", boot) : boot();
})();
