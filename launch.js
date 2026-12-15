/* Launch layer: friendly error note (never a blank screen), offline / retry state, and the skippable first-run guide.
   Self-contained; index.html loads it first and calls FMLaunch.fail(err, button) from the click handler's catch. */
(() => {
  const css = `
  .fmln { position: fixed; z-index: 99999; color: #fff; font: 500 14px/1.4 Barlow, system-ui, sans-serif; border-radius: 20px; padding: 14px 16px;
    background: linear-gradient(160deg, rgba(255,255,255,.16), rgba(255,255,255,.05)), rgba(14,20,28,.62); -webkit-backdrop-filter: blur(28px) saturate(1.8); backdrop-filter: blur(28px) saturate(1.8);
    border: 1px solid rgba(255,255,255,.14); box-shadow: inset 0 1px 0 rgba(255,255,255,.25), 0 18px 48px rgba(0,0,0,.45); opacity: 0; transition: opacity .3s cubic-bezier(.2,.8,.2,1), transform .35s cubic-bezier(.2,.8,.2,1); }
  .fmln.on { opacity: 1; } .fmln[hidden] { display: none; }
  .fmln b { display: block; font: 700 17px "Barlow Condensed", system-ui, sans-serif; letter-spacing: .02em; margin-bottom: 2px; } .fmln p { margin: 0; opacity: .86; max-width: 34ch; }
  .fmln .fmlr { display: flex; gap: 8px; margin-top: 10px; align-items: center; } .fmln .fmlr span { margin-right: auto; opacity: .6; font-size: 12px; font-variant-numeric: tabular-nums; }
  .fmln button { font: 700 13px Barlow, system-ui, sans-serif; color: #fff; background: rgba(255,255,255,.12); border: 0; border-radius: 999px; min-height: 36px; padding: 0 14px; cursor: pointer; transition: transform .12s ease-out; }
  .fmln button.go { background: #fff; color: #0b0f14; } .fmln button:active { transform: scale(.96); }
  #fmlerr { left: 50%; bottom: calc(18px + env(safe-area-inset-bottom, 0px)); transform: translate(-50%, 12px); width: min(92vw, 420px); } #fmlerr.on { transform: translate(-50%, 0); }
  #fmlonb { left: 0; top: 0; width: min(88vw, 320px); } .fmlring { position: fixed; z-index: 99998; pointer-events: none; border-radius: 14px; box-shadow: 0 0 0 2px rgba(255,255,255,.85), 0 0 0 8px rgba(255,255,255,.14); opacity: 0; transition: opacity .3s ease-out; } .fmlring.on { opacity: 1; }
  .fmlretry { margin-top: 8px; min-height: 40px; padding: 0 18px; font: 700 14px Barlow, system-ui, sans-serif; color: #0b0f14; background: #fff; border: 0; border-radius: 999px; cursor: pointer; }
  @media (prefers-reduced-motion: reduce) { .fmln, .fmlring { transition: none; } }`;
  const st = document.createElement("style"); st.textContent = css; (document.head || document.documentElement).appendChild(st);
  const mk = (id, cls) => { let e = document.getElementById(id); if (!e) { e = document.createElement("div"); e.id = id; e.className = cls; e.hidden = true; e.setAttribute("role", "status"); (document.body || document.documentElement).appendChild(e); } return e; };
  const ls = { get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };

  // ---------- friendly error note ----------
  let shown = 0, timer = 0;
  const benign = m => /ResizeObserver|AbortError|Script error|Non-Error promise rejection|play\(\) request|The operation was aborted|WebGL|THREE|three\.js/i.test(m || "");
  function note(title, text, retry) {
    if (navigator.webdriver && !/[?&]onb=1/.test(location.search)) return;   // automated test browsers: the note could cover a hotspot a test is clicking
    const el = mk("fmlerr", "fmln"); el.innerHTML = `<b></b><p></p><div class="fmlr"><span></span>${retry ? '<button class="go" data-r="1">Reload</button>' : ""}<button data-r="0">Dismiss</button></div>`;
    el.querySelector("b").textContent = title; el.querySelector("p").textContent = text; el.hidden = false; requestAnimationFrame(() => el.classList.add("on"));
    el.onclick = e => { const b = e.target.closest("button"); if (!b) return; if (b.dataset.r === "1") location.reload(); else { el.classList.remove("on"); setTimeout(() => { el.hidden = true; }, 350); } };
    clearTimeout(timer); timer = setTimeout(() => { el.classList.remove("on"); setTimeout(() => { el.hidden = true; }, 350); }, 12000); }
  function onErr(m) { if (benign(m) || Date.now() - shown < 4000) return; shown = Date.now();
    if (!navigator.onLine) note("You are offline", "The game will carry on when your connection is back. Nothing is lost.", false);
    else note("Something did not load", "Your club and league are safe. Reload to carry on from where you were.", true); }
  addEventListener("error", e => { if (e.target && e.target !== window && e.target.tagName) return; onErr(e.message || (e.error && e.error.message)); });
  addEventListener("unhandledrejection", e => { const r = e.reason; onErr(r && (r.message || String(r))); });
  addEventListener("offline", () => note("You are offline", "Matches and chat resume as soon as you reconnect.", false));
  addEventListener("online", () => { const el = document.getElementById("fmlerr"); if (el) { el.classList.remove("on"); el.hidden = true; } });

  // ---------- league server unreachable: a retry button under the message the game already shows ----------
  const NET = /fetch|network|load failed|could not (reach|load)|timed? ?out|online library|supabase|connection/i;
  function fail(x, b) { try { const msg = (x && x.message) || ""; if (navigator.onLine && !NET.test(msg)) return;
    const al = document.querySelector('#front [role="alert"]'); if (!al) return; al.textContent = "Can't reach the league server. Check your connection, then retry.";
    if (al.parentNode.querySelector(".fmlretry")) return; const r = document.createElement("button"); r.className = "fmlretry"; r.textContent = "Retry"; al.after(r);
    const o = b && b.dataset && b.dataset.o; r.onclick = () => { const t = o && document.querySelector(`#front [data-o="${o}"]`); if (t) t.click(); else location.reload(); }; } catch (e) {} }

  // ---------- first-run guide: skippable, three hints ----------
  const KEY = "fml-onb";
  const STEPS = [
    { t: "Office", p: "Your club's rooms: training, dressing room, boardroom and scouting.", sel: ['.fmtop nav button[data-o=office]', '.tabbar [data-o=more]'] },
    { t: "Tactics", p: "Pick your eleven and a formation before the match.", sel: ['.fmtop nav button[data-o=sheet]', '.tabbar [data-o=sheet]'] },
    { t: "Play", p: "Continue takes you to your next match. Kick-off is every evening at 19:00 Lisbon.", sel: ['.fmtop .fmgo', '.tabbar [data-o=overview]'] }];
  let step = +(ls.get(KEY) || 0), hold = false;
  const vis = s => { for (const q of s) { const e = document.querySelector(q); if (e && !e.disabled && e.getClientRects().length) return e; } return null; };
  function done() { ls.set(KEY, "9"); step = 9; const c = document.getElementById("fmlonb"), r = document.getElementById("fmlring"); if (c) { c.classList.remove("on"); setTimeout(() => { c.hidden = true; }, 350); } if (r) r.classList.remove("on"); }
  function guide() { if (step >= 9 || hold) return; const front = document.getElementById("front"), c = mk("fmlonb", "fmln"), ring = mk("fmlring", "fmlring"); ring.hidden = false; ring.removeAttribute("role");
    if (!front || !front.classList.contains("fm") || document.body.classList.contains("inmatch")) { c.classList.remove("on"); ring.classList.remove("on"); return; }
    const create = front.querySelector("#lbcname"), club = vis(['.fmtop nav button[data-o=sheet]', '.tabbar [data-o=sheet]']);
    let T = null, title, text, label, k = -1;
    if (create && create.getClientRects().length) { title = "Welcome. Create your club"; text = "Name it, pick colours and a crest, then press Create club. Every club starts level."; label = ""; T = front.querySelector('[data-o=mkclub]'); }
    else if (club && step < STEPS.length) { k = step; const s = STEPS[k]; title = s.t; text = s.p; label = (k + 1) + " of " + STEPS.length; T = vis(s.sel); }
    else { c.classList.remove("on"); ring.classList.remove("on"); return; }
    if (c.dataset.k !== title) { c.hidden = false; c.dataset.k = title; c.innerHTML = `<b></b><p></p><div class="fmlr"><span></span>${k >= 0 ? '<button class="go" data-g="next">' + (k === STEPS.length - 1 ? "Done" : "Next") + "</button>" : ""}<button data-g="skip">Skip</button></div>`;
      c.querySelector("b").textContent = title; c.querySelector("p").textContent = text; c.querySelector("span").textContent = label; }
    const W = innerWidth, H = innerHeight, cw = c.offsetWidth || 300, ch = c.offsetHeight || 120; let x = (W - cw) / 2, y = H - ch - 24 - 56;
    if (T) { const r = T.getBoundingClientRect(); ring.style.cssText = `left:${r.left - 3}px;top:${r.top - 3}px;width:${r.width + 6}px;height:${r.height + 6}px`; ring.classList.add("on");
      x = Math.max(12, Math.min(W - cw - 12, r.left + r.width / 2 - cw / 2)); y = r.top > H / 2 ? r.top - ch - 14 : r.bottom + 14; y = Math.max(12, Math.min(H - ch - 12, y)); } else ring.classList.remove("on");
    c.style.transform = `translate(${Math.round(x)}px,${Math.round(y)}px)`; requestAnimationFrame(() => c.classList.add("on")); }
  document.addEventListener("click", e => { const g = e.target.closest && e.target.closest("#fmlonb [data-g]"); if (!g) return; if (g.dataset.g === "skip") return done();
    step++; ls.set(KEY, String(step)); const c = document.getElementById("fmlonb"); if (step >= STEPS.length) return done(); if (c) c.dataset.k = ""; guide(); });
  if (step < 9 && (!navigator.webdriver || /[?&]onb=1/.test(location.search))) setInterval(guide, 700);   // automated test browsers skip the guide unless ?onb=1
  window.FMLaunch = { fail, note, guide: { reset() { ls.set(KEY, "0"); step = 0; } } };
})();
