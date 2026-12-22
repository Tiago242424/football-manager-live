/* polish.js: game feel layered over the app without touching engine, economy or replay.
   Uses vendored libraries (all MIT, see docs/CREDITS.md): anime.js (list/card/bar enter), shifty (money counters),
   ola (rating counters), Motion mini (spring toasts), lottie-web light (goal burst, lazy), gifenc (Share goal GIF, lazy).
   Easing backOut from CreateJS TweenJS Ease.js (MIT, gskinner.com). Everything is skipped under prefers-reduced-motion. */
(() => {
  "use strict";
  const RM = matchMedia("(prefers-reduced-motion: reduce)");
  const calm = () => RM.matches;
  const backOut = (a => t => (--t * t * ((a + 1) * t + a) + 1))(1.7);   // CreateJS TweenJS Ease.getBackOut(1.7)

  /* ---------- Esc closes the top-most open dialog (Vercel guideline) ---------- */
  const shown = el => el && el.offsetParent !== null && getComputedStyle(el).visibility !== "hidden";
  addEventListener("keydown", e => {
    if (e.key !== "Escape" || e.defaultPrevented) return;
    const ds = [...document.querySelectorAll('[role="dialog"], #sheet.on, .sheet.on')].filter(shown);
    const d = ds[ds.length - 1]; if (!d) return;
    const b = d.querySelector('[aria-label^="Close"], [data-close], button.x, .btn.x') ||
      [...d.querySelectorAll("button")].find(x => /^(close|done|×|✕)$/i.test(x.textContent.trim()));
    if (b && shown(b)) { b.click(); e.preventDefault(); }
  });

  /* ---------- Toasts (sonner pattern via 21st.dev; spring from Motion) ---------- */
  let host;
  function toast(msg, opt = {}) {
    if (!host) { host = document.createElement("div"); host.id = "pl-toasts"; host.setAttribute("aria-live", "polite"); document.body.appendChild(host); }
    const t = document.createElement("div"); t.className = "pl-toast"; t.dataset.state = "enter";
    const s = document.createElement("span"); s.className = "pl-t"; s.textContent = msg; t.appendChild(s);
    if (opt.action) { const b = document.createElement("button"); b.type = "button"; b.textContent = opt.action; b.onclick = () => { opt.onAction && opt.onAction(); close(); }; t.appendChild(b); }
    host.appendChild(t);
    requestAnimationFrame(() => { t.dataset.state = ""; if (!calm() && window.MotionMini) MotionMini.animate(t, { y: [16, 0] }, { type: MotionMini.spring, stiffness: 420, damping: 32 }); });
    let tm = setTimeout(close, opt.ms || 4500);
    t.addEventListener("pointerenter", () => clearTimeout(tm)); t.addEventListener("pointerleave", () => { tm = setTimeout(close, 1800); });
    function close() { clearTimeout(tm); t.dataset.state = "leave"; setTimeout(() => t.remove(), 260); }
    return close;
  }
  window.polishToast = toast;

  /* ---------- Number counters: money (shifty) and small ratings (ola) ---------- */
  const NUM = /^(\D*?)(-?[\d,.]+)(\s*[kKmM]?\D*)$/;
  const busy = new WeakSet();
  function count(el, from, to, parts) {
    if (calm() || from === to || !isFinite(from) || !isFinite(to)) return;
    const dec = (parts[2].split(".")[1] || "").length, fmt = v => parts[1] + (dec ? v.toFixed(dec) : Math.round(v).toLocaleString("en-GB")) + parts[3];
    if (!/,/.test(parts[2]) && !dec && Math.abs(to) < 1000) {   // ratings: ola
      if (!window.Ola) return; const o = Ola({ v: from }, 420); o.v = to; busy.add(el); const t0 = performance.now();
      (function f(n) { el.textContent = fmt(o.v); if (n - t0 < 440) requestAnimationFrame(f); else { el.textContent = fmt(to); busy.delete(el); } })(t0);
    } else if (window.shifty) {                                 // money: shifty
      busy.add(el); shifty.tween({ from: { v: from }, to: { v: to }, duration: 600, easing: "easeOutQuint", render: s => { el.textContent = fmt(s.v); } })
        .then(() => { el.textContent = fmt(to); busy.delete(el); }, () => busy.delete(el));
    }
  }
  const last = new WeakMap();
  const COUNT_SEL = ".tnum, [data-money], .fpkpis b, .kv b";
  function watchNumbers(el) {
    if (last.has(el)) return; last.set(el, el.textContent);
    new MutationObserver(() => {
      if (busy.has(el)) return; const before = last.get(el), now = el.textContent; last.set(el, now);
      const a = NUM.exec((before || "").trim()), b = NUM.exec(now.trim()); if (!a || !b || a[1] !== b[1] || a[3] !== b[3]) return;
      const p = x => parseFloat(x.replace(/,/g, "")); count(el, p(a[2]), p(b[2]), b);
    }).observe(el, { childList: true, characterData: true, subtree: true });
  }


  /* ---------- two.js (lazy): flowing attacking run lanes over the tactics pitch ---------- */
  const lanesDone = new WeakSet();
  async function runLanes(pitch) {
    if (calm() || lanesDone.has(pitch)) return; lanesDone.add(pitch);
    try { await load("vendor/two.min.js"); } catch (x) { return; }
    const r = pitch.getBoundingClientRect(); if (r.width < 120) return;
    const box = document.createElement("div"); box.className = "pl-lanes"; box.setAttribute("aria-hidden", "true");
    const host = pitch.parentElement; if (getComputedStyle(host).position === "static") host.style.position = "relative";
    const hr = host.getBoundingClientRect(); Object.assign(box.style, { left: (r.left - hr.left + host.scrollLeft - host.clientLeft) + "px", top: (r.top - hr.top + host.scrollTop - host.clientTop) + "px", width: r.width + "px", height: r.height + "px" }); host.appendChild(box);
    const two = new Two({ width: r.width, height: r.height, type: Two.Types.svg }).appendTo(box), wide = r.width > r.height, acc = getComputedStyle(document.documentElement).getPropertyValue("--wl-acc").trim() || "#2fd673";
    const lines = [.25, .5, .75].map((f, i) => {
      const a = wide ? [r.width * .22, r.height * f] : [r.width * f, r.height * .78], b = wide ? [r.width * .78, r.height * (f + (i - 1) * -.12)] : [r.width * (f + (i - 1) * -.12), r.height * .22];
      const mx = (a[0] + b[0]) / 2 + (wide ? 0 : (i - 1) * 18), my = (a[1] + b[1]) / 2 + (wide ? (i - 1) * 18 : 0);
      const c = two.makeCurve(a[0], a[1], mx, my, b[0], b[1], true); c.noFill(); c.stroke = acc; c.linewidth = 2; c.opacity = .55; c.dashes = [6, 8]; c.cap = "round";
      const head = two.makePolygon(b[0], b[1], 5, 3); head.fill = acc; head.noStroke(); head.opacity = .7; head.rotation = Math.atan2(b[1] - my, b[0] - mx) + Math.PI / 2;
      return c;
    });
    two.bind("update", () => { lines.forEach(c => { c.dashes.offset = (c.dashes.offset || 0) - .6; }); if (!box.isConnected) two.pause(); }).play();
  }

  /* ---------- Konva (lazy): draggable chalk cones over the corner board, toggled by a Chalk button ---------- */
  const chalkDone = new WeakSet();
  async function chalk(board) {
    if (chalkDone.has(board)) return; chalkDone.add(board);
    const btn = document.createElement("button"); btn.type = "button"; btn.className = "pl-chalkbtn"; btn.textContent = "Chalk cones"; btn.setAttribute("aria-pressed", "false");
    board.insertAdjacentElement("afterend", btn);
    let stage = null, box = null;
    btn.onclick = async () => {
      const on = btn.getAttribute("aria-pressed") !== "true"; btn.setAttribute("aria-pressed", on);
      if (!stage) {
        try { await load("vendor/konva.min.js"); } catch (x) { return; }
        const host = board.parentElement; if (getComputedStyle(host).position === "static") host.style.position = "relative";
        box = document.createElement("div"); box.className = "pl-chalk"; Object.assign(box.style, { left: (board.getBoundingClientRect().left - host.getBoundingClientRect().left) + "px", top: (board.getBoundingClientRect().top - host.getBoundingClientRect().top) + "px", width: board.offsetWidth + "px", height: board.offsetHeight + "px" }); host.appendChild(box);
        stage = new Konva.Stage({ container: box, width: board.offsetWidth, height: board.offsetHeight }); const L = new Konva.Layer(); stage.add(L);
        [.3, .5, .7].forEach((f, i) => {
          const g = new Konva.Group({ x: board.offsetWidth * f, y: board.offsetHeight * .55, draggable: true });
          g.add(new Konva.RegularPolygon({ sides: 3, radius: 11, fill: "#f08a24", stroke: "#fff", strokeWidth: 1.5, shadowColor: "#000", shadowBlur: 6, shadowOpacity: .35 }));
          g.add(new Konva.Text({ text: String(i + 1), fontSize: 10, fontStyle: "bold", fill: "#fff", x: -3, y: -3 }));
          g.on("dragstart", () => g.to({ scaleX: 1.2, scaleY: 1.2, duration: .12 })); g.on("dragend", () => g.to({ scaleX: 1, scaleY: 1, duration: .18, easing: Konva.Easings.BackEaseOut }));
          g.on("mouseenter", () => stage.container().style.cursor = "grab"); g.on("mouseleave", () => stage.container().style.cursor = "");
          L.add(g);
        });
      }
      box.classList.toggle("on", on);
    };
  }

  /* ---------- Console-style focus: arrow keys move between tiles/buttons in the open screen ---------- */
  const NAVSEL = ".front button:not(:disabled), .front [data-o]:not(:disabled), .front a[href], .menu button, .nav button";
  addEventListener("keydown", e => {
    if (!/^Arrow/.test(e.key) || e.altKey || e.ctrlKey || e.metaKey) return;
    const a = document.activeElement; if (!a || !a.matches || !a.matches(NAVSEL) || a.closest("input, textarea, select, canvas, [role=slider], [role=grid], [role=listbox], [role=tablist]")) return;
    const r0 = a.getBoundingClientRect(), cx = r0.left + r0.width / 2, cy = r0.top + r0.height / 2, dx = { ArrowLeft: -1, ArrowRight: 1 }[e.key] || 0, dy = { ArrowUp: -1, ArrowDown: 1 }[e.key] || 0;
    let best = null, bs = Infinity;
    document.querySelectorAll(NAVSEL).forEach(b => {
      if (b === a || b.offsetParent === null) return; const r = b.getBoundingClientRect(); if (!r.width) return;
      const x = r.left + r.width / 2 - cx, y = r.top + r.height / 2 - cy, along = x * dx + y * dy; if (along <= 4) return;
      const score = along + Math.abs(dx ? y : x) * 2.2; if (score < bs) { bs = score; best = b; }
    });
    if (best) { e.preventDefault(); best.focus({ preventScroll: false }); best.scrollIntoView({ block: "nearest", inline: "nearest" }); }
  });

  /* ---------- Hover tilt with light sheen on cards (pointer: fine only; transform only, rAF-throttled) ---------- */
  if (matchMedia("(pointer: fine)").matches) {
    let tgt = null, ev = null, tr = 0;
    addEventListener("pointermove", e => { if (calm()) return; ev = e; if (!tr) tr = requestAnimationFrame(() => {
      tr = 0; const c = ev.target.closest && ev.target.closest(".fpcard, .crest.big, .pl-tilt");
      if (tgt && tgt !== c) { tgt.style.transform = ""; tgt.classList.remove("pl-tilting"); }
      tgt = c; if (!c) return; const r = c.getBoundingClientRect(), px = (ev.clientX - r.left) / r.width - .5, py = (ev.clientY - r.top) / r.height - .5;
      c.classList.add("pl-tilting"); c.style.transform = `perspective(700px) rotateX(${(-py * 8).toFixed(2)}deg) rotateY(${(px * 10).toFixed(2)}deg) translateZ(0)`;
      c.style.setProperty("--pl-mx", (px + .5) * 100 + "%"); c.style.setProperty("--pl-my", (py + .5) * 100 + "%");
    }); }, { passive: true });
  }

  /* ---------- Press: sound-ready event + light haptic tick on touch ---------- */
  addEventListener("pointerdown", e => {
    const b = e.target.closest && e.target.closest("button, [data-o]"); if (!b || b.disabled) return;
    dispatchEvent(new CustomEvent("polish:press", { detail: { el: b } }));
    if (e.pointerType === "touch" && navigator.vibrate && !calm()) try { navigator.vibrate(6); } catch (x) {}
  }, { passive: true });

  /* ---------- Screen change: fade-through for the main content (shared-axis feel) ---------- */
  // Motion leaves inline transform/scale/opacity; a lingering transform makes position:fixed children (the ticker) lay out against the screen, so clear it
  const clr = el => { el.style.transform = ""; el.style.scale = ""; el.style.translate = ""; el.style.opacity = ""; };
  let lastScreen = "";
  function screenIn(root) {
    const f = root.matches && root.matches(".front") ? root : root.querySelector && root.querySelector(".front"); if (!f || calm() || !window.MotionMini) return;
    const key = (f.className || "") + (f.firstElementChild && f.firstElementChild.className); if (key === lastScreen) return; lastScreen = key; if (window.MO && MO.busy) return;   // motion.js is already moving the page
   
    MotionMini.animate(f, { opacity: [0, 1], scale: [.985, 1] }, { duration: .26, ease: [.23, 1, .32, 1] }).then(() => clr(f));
  }


  /* ---------- Transitions: View Transitions API for navigation, with shared element (row -> page header) ---------- */
  const VT_SEL = ".fpsecs button, .fmsub button, .rail button, .nav button, [data-o=player], [data-o=match], [data-o=prematch]";
  let vtBusy = false;
  document.addEventListener("click", e => {
    if (window.MO || !e.isTrusted || !document.startViewTransition || calm() || vtBusy || e.__pl) return;   // js/motion.js moves the pages now; a scripted click on a throw-away button must never be delayed
    const b = e.target.closest && e.target.closest(VT_SEL); if (!b || b.disabled || b.closest("[role=dialog]:not(#front)")) return;
    e.stopImmediatePropagation(); e.preventDefault();
    const shared = b.matches("[data-o=player], [data-o=match], [data-o=prematch]") ? (b.querySelector(".tn, .name, b, strong") || b) : null;
    if (shared) shared.style.viewTransitionName = "pl-hero";
    vtBusy = true;
    const vt = document.startViewTransition(() => {
      if (shared) shared.style.viewTransitionName = "";
      const ev = new MouseEvent("click", { bubbles: true, cancelable: true, view: window, clientX: e.clientX, clientY: e.clientY }); ev.__pl = 1;
      b.dispatchEvent(ev);
      if (shared) { const h = document.querySelector(".front h1, .front h2, .front .fpname, [role=dialog] h2"); if (h) h.style.viewTransitionName = "pl-hero"; }
    });
    vt.finished.finally(() => { vtBusy = false; document.querySelectorAll("[style*=view-transition-name]").forEach(x => x.style.viewTransitionName = ""); });
  }, true);

  /* ---------- Section bar + sub-tab indicator that slides from the old tab to the new one ---------- */
  const lastTab = {};
  function slideInd(root) {
    if (calm() || !window.MotionMini) return;
    root.querySelectorAll(".fpsecs, .fmsub").forEach(bar => {
      const k = bar.className.split(" ")[0], on = bar.querySelector('button[aria-current="true"], button[aria-current="page"], button.on'); if (!on) return;
      const r = on.getBoundingClientRect(), prev = lastTab[k], kids = [...bar.querySelectorAll("button")], idx = kids.indexOf(on);
      lastTab[k] = { x: r.left, y: r.bottom, w: r.width, idx };
      if (!prev || Math.abs(prev.x - r.left) < 2 || Math.abs(prev.y - r.bottom) > 40) return;
      const ind = document.createElement("i"); ind.className = "pl-ind"; ind.style.left = "0px"; ind.style.top = (r.bottom - 2) + "px"; ind.style.width = "100px"; document.body.appendChild(ind);
      MotionMini.animate(ind, { x: [prev.x, r.left], scaleX: [prev.w / 100, r.width / 100] }, { type: MotionMini.spring, stiffness: 520, damping: 40 }).then(() =>
        MotionMini.animate(ind, { opacity: 0 }, { duration: .15 }).then(() => ind.remove()));
      const main = document.querySelector(".mnmain, .mnbody, #hub"); const dir = Math.sign(idx - prev.idx) || 1;
      if (main && k === "fmsub" && !(window.MO && MO.busy)) MotionMini.animate(main, { opacity: [0, 1], x: [dir * 18, 0] }, { duration: .26, ease: [.23, 1, .32, 1] }).then(() => clr(main));
    });
  }

  /* ---------- Sheets and dialogs spring in; full time gets a choreographed reveal ---------- */
  const sprung = new WeakSet();
  function sheets(root) {
    if (calm() || !window.MotionMini) return;
    const ds = [...(root.matches && root.matches("[role=dialog], .sheet") ? [root] : []), ...root.querySelectorAll("[role=dialog], .sheet")];
    ds.forEach(d => {
      if (sprung.has(d) || d.offsetParent === null) return; sprung.add(d);
      MotionMini.animate(d, { opacity: [0, 1], y: [22, 0], scale: [.97, 1] }, { type: MotionMini.spring, stiffness: 380, damping: 30 }).then(() => clr(d));
      if (/full time/i.test(d.getAttribute("aria-label") || "") && window.anime) anime({ targets: d.querySelectorAll("h2, h3, .num, .score, p, li, tr"), opacity: [0, 1], translateY: [10, 0], delay: anime.stagger(40, { start: 160 }), duration: 380, easing: "easeOutCubic", complete: a => a.animatables.forEach(x => x.target.style.transform = "") });
    });
  }


  /* ---------- Feature art (tools/comfy/33-jobs.json): wired by selector or panel heading; used only once the file loads ---------- */
  const artOk = {};
  function artLoad(id, cb) {
    const st = artOk[id]; if (st === true) return cb(); if (st) return st.push(cb);
    artOk[id] = [cb]; const im = new Image();
    im.onload = () => { const q = artOk[id]; artOk[id] = true; q.forEach(f => f()); }; im.onerror = () => { artOk[id] = false; };
    im.src = "art/" + id + ".webp";
  }
  function artBg(el, id) { if (!el || el.dataset.plArt === id) return; el.dataset.plArt = id; artLoad(id, () => { el.style.setProperty("--pl-art", `url("${new URL("art/" + id + ".webp", document.baseURI).href}")`); el.classList.add("pl-artbg"); }); }
  function artHero(sec, id) {
    if (!sec || sec.dataset.plArt === id) return; sec.dataset.plArt = id;
    artLoad(id, () => { if (sec.querySelector(":scope > .pl-heroimg")) return; const d = document.createElement("div"); d.className = "pl-heroimg"; d.setAttribute("aria-hidden", "true"); d.style.setProperty("--pl-art", `url("${new URL("art/" + id + ".webp", document.baseURI).href}")`);
      const h = sec.querySelector(":scope > h3, :scope > h2"); h ? h.insertAdjacentElement("afterend", d) : sec.prepend(d); });
  }
  const CAMP = { home: "camp-home", algarve: "camp-domestic", alps: "camp-alpine", usa: "camp-abroad", asia: "camp-tour" };
  const HEADS = [[/youth auction/i, "youth-auction"], [/trophy (cabinet|room)/i, "trophy-room"], [/deadline day/i, "deadline-day"], [/friendl/i, "friendly-offers"],
    [/press (conference|room)/i, "press-room"], [/medical/i, "medical-centre"], [/scouting|scout network/i, "scouting-hq"], [/training (ground|week|schedule)/i, "training-ground"],
    [/^(inbox|meetings)/i, "office-inbox"], [/(season|pre-season) plan|board (objectives|plan)/i, "plan-boardroom"], [/(camp )?(focus|intensity)/i, "camp-gym"]];
  function art(root) {
    if (!root.querySelectorAll) return;
    root.querySelectorAll(".wscc[data-v]").forEach(b => CAMP[b.dataset.v] && artBg(b, CAMP[b.dataset.v]));
    root.querySelectorAll(".front section.glassD, .front .mnpan, .front section.panel").forEach(sec => {
      const h = sec.querySelector(":scope > h3, :scope > h2"); if (!h) return; const t = h.textContent.trim(); const m = HEADS.find(([re]) => re.test(t)); if (m) artHero(sec, m[1]);
    });
    root.querySelectorAll(".fpstad").forEach(st => { const m = st.dataset.lvl ? [0, st.dataset.lvl] : /level\s*(\d)/i.exec(st.textContent); if (m) artHero(st.closest("section") || st, "stadium-l" + Math.min(5, Math.max(1, +m[1]))); });
  }
  // match overlays: full time, and the team talk before kick-off (tunnel) or at the break (dressing room)
  function artMatch() {
    const ft = document.getElementById("ft"); if (ft && ft.offsetParent !== null) artBg(ft, "fulltime-pitch");
    const tk = document.getElementById("talk"); if (tk && tk.offsetParent !== null) { const half = /half/i.test(tk.textContent); tk.dataset.plArt = ""; tk.classList.remove("pl-artbg"); artBg(tk, half ? "halftime-dressing" : "prematch-tunnel"); }
  }


  /* ---------- WLF match day (wlfmatch.js): goal choreography on the scorebug, overlays spring in, full-time reveal ---------- */
  let wlPrev = null, wlT = 0;
  function wlGoal() {
    const sb = document.getElementById("wlsb"); if (!sb) return; const sc = sb.querySelector(".sc"); if (!sc) return;
    const v = sc.textContent, tot = (v.match(/\d+/g) || []).reduce((a, b) => a + +b, 0);
    if (wlPrev != null && tot > wlPrev && !calm()) {
      window.__plGoals = (window.__plGoals || 0) + 1; sc.classList.add("pl-roll"); sb.classList.add("pl-goal");
      if (window.anime) anime({ targets: sb, scale: [1, 1.08, 1], duration: 560, easing: "easeOutElastic(1, .55)", complete: () => { sb.style.transform = ""; } });
      burst(sc); setTimeout(() => sb.classList.remove("pl-goal"), 900);
      clearTimeout(wlT); wlT = setTimeout(() => { const fr = take(); if (fr.length > 8) toast("Goal · " + v, { action: "Share goal", onAction: () => shareGoal(fr) }); }, 1600);
    }
    wlPrev = tot;
  }
  const wlSeen = new WeakMap();
  function wlOverlay(el, kind) {
    const vis = el.offsetParent !== null && getComputedStyle(el).display !== "none" && (el.classList.contains("on") || el.childElementCount > 0);
    const was = wlSeen.get(el); wlSeen.set(el, vis); if (!vis || was || calm() || !window.MotionMini) return;
    if (kind === "sheet") MotionMini.animate(el, { opacity: [0, 1], y: [24, 0] }, { type: MotionMini.spring, stiffness: 420, damping: 34 }).then(() => clr(el));
    else if (kind === "pop") MotionMini.animate(el, { opacity: [0, 1], scale: [.96, 1] }, { duration: .18, ease: [.23, 1, .32, 1] }).then(() => clr(el));
    else { MotionMini.animate(el, { opacity: [0, 1] }, { duration: .24 }).then(() => clr(el));
      if (window.anime) anime({ targets: [...el.querySelectorAll("h1, h2, h3, .sum, .t, .r, li, tr, .go, .btn, button")].slice(0, 24), opacity: [0, 1], translateY: [12, 0], delay: anime.stagger(35, { start: 120 }), duration: 380, easing: "easeOutCubic", complete: a => a.animatables.forEach(x => x.target.style.transform = "") });
      if (kind === "ft") { const sc = el.querySelector(".sc, b, .score"); if (sc) setTimeout(() => burst(sc), 300); } }
  }
  function wlWatch() {
    const sb = document.getElementById("wlsb"); if (!sb || sb.dataset.plw) return; sb.dataset.plw = 1; startCap();
    new MutationObserver(wlGoal).observe(sb, { childList: true, subtree: true, characterData: true });
    [["wlmc", "sheet"], ["wlpop", "pop"], ["wlpre", "full"], ["wlov", "full"], ["wlft", "ft"], ["wltalk", "sheet"]].forEach(([id, k]) => {
      const el = document.getElementById(id); if (!el) return; const f = () => wlOverlay(el, k);
      new MutationObserver(f).observe(el, { attributes: true, attributeFilter: ["class", "style"], childList: true }); f();
    });
  }

  function extras(root) {
    if (!root.querySelectorAll) return;
    root.querySelectorAll(".front .fmpitch, .front .mnpitch, .front .txp").forEach(runLanes);
    (root.matches && root.matches("#board, .spbd") ? [root] : [...root.querySelectorAll("canvas#board, .spbd")]).forEach(chalk);
    screenIn(root); slideInd(document); sheets(root); art(root); artMatch(); wlWatch();
  }

  /* ---------- Enter motion for freshly rendered content (anime.js) ---------- */
  const seen = new WeakSet();
  function enter(root) {
    if (!root.querySelectorAll) return; if (calm() || !window.anime) { root.querySelectorAll(COUNT_SEL).forEach(watchNumbers); extras(root); return; }
    const scr = (document.getElementById("front") || { dataset: {} }).dataset.scr, again = window.MO && innerWidth > 760 && MO.seen.has(scr); if (window.MO && scr) setTimeout(() => MO.seen.add(scr), 600);   // a page introduces itself once; after that it is simply there
    if (again) { root.querySelectorAll(COUNT_SEL).forEach(watchNumbers); extras(root); return; }
    root.querySelectorAll(".olist, .tbl tbody, .mnpan .stack, .menu").forEach(list => {
      if (seen.has(list)) return; seen.add(list);
      const rows = [...list.children].slice(0, 14); if (rows.length < 3) return;
      rows.forEach((r, i) => { r.style.setProperty("--pl-i", i); r.classList.add("pl-in"); r.addEventListener("animationend", () => r.classList.remove("pl-in"), { once: true }); });
    });
    const cards = [...root.querySelectorAll(".fpcard, .card")].filter(c => !seen.has(c)); cards.forEach(c => seen.add(c));
    if (cards.length) anime({ targets: cards.slice(0, 12), rotateY: [-70, 0], opacity: [0, 1], duration: 520, delay: anime.stagger(45), easing: () => backOut, complete: () => cards.forEach(c => { c.style.transform = ""; c.style.opacity = ""; }) });
    const bars = [...root.querySelectorAll(".fill, .lkform i")].filter(b => !seen.has(b) && b.style.width); bars.forEach(b => seen.add(b));
    if (bars.length) anime({ targets: bars.slice(0, 40), scaleX: [0, 1], duration: 560, delay: anime.stagger(18), easing: "easeOutExpo", begin: () => bars.forEach(b => b.style.transformOrigin = "left center") });
    root.querySelectorAll(COUNT_SEL).forEach(watchNumbers);
    extras(root);
  }
  let pend = new Set(), raf = 0;
  new MutationObserver(ms => {
    for (const m of ms) for (const n of m.addedNodes) if (n.nodeType === 1 && !n.closest("#pl-toasts")) pend.add(n);
    if (!raf) raf = requestAnimationFrame(() => { raf = 0; const p = pend; pend = new Set(); p.forEach(n => n.isConnected && enter(n)); });
  }).observe(document.body, { childList: true, subtree: true });

  /* ---------- Goal: scoreline roll, score bug pulse, lottie burst, Share goal GIF ---------- */
  const lazy = {};
  const load = src => lazy[src] || (lazy[src] = new Promise((ok, no) => { const s = document.createElement("script"); s.src = src; s.onload = ok; s.onerror = no; document.head.appendChild(s); }));
  const ring = (c, d) => ({ ty: 4, ind: 1, sr: 1, ddd: 0, ip: d, op: 60, st: d, ks: { o: { a: 1, k: [{ t: d, s: [100], o: { x: [.2], y: [0] }, i: { x: [.2], y: [1] } }, { t: d + 40, s: [0] }] }, r: { a: 0, k: 0 }, p: { a: 0, k: [110, 110, 0] }, a: { a: 0, k: [0, 0, 0] },
    s: { a: 1, k: [{ t: d, s: [15, 15, 100], o: { x: [.2], y: [0] }, i: { x: [.2], y: [1] } }, { t: d + 40, s: [100, 100, 100] }] } },
    shapes: [{ ty: "gr", it: [{ ty: "el", p: { a: 0, k: [0, 0] }, s: { a: 0, k: [190, 190] } }, { ty: "st", c: { a: 0, k: c }, o: { a: 0, k: 100 }, w: { a: 0, k: 5 }, lc: 2, lj: 2 }, { ty: "tr", p: { a: 0, k: [0, 0] }, a: { a: 0, k: [0, 0] }, s: { a: 0, k: [100, 100] }, r: { a: 0, k: 0 }, o: { a: 0, k: 100 } }] }] });
  const BURST = { v: "5.7.4", fr: 60, ip: 0, op: 60, w: 220, h: 220, ddd: 0, assets: [], layers: [ring([.18, .84, .45, 1], 0), Object.assign(ring([1, 1, 1, 1], 8), { ind: 2 })] };
  async function burst(at) {
    if (calm()) return;
    try { await load("vendor/lottie_light.min.js"); } catch (x) { return; }
    const r = at.getBoundingClientRect(), d = document.createElement("div"); d.id = "pl-burst"; d.style.left = (r.left + r.width / 2) + "px"; d.style.top = (r.top + r.height / 2) + "px"; d.setAttribute("aria-hidden", "true");
    document.body.appendChild(d);
    const a = lottie.loadAnimation({ container: d, renderer: "svg", loop: false, autoplay: true, animationData: BURST }); a.addEventListener("complete", () => { a.destroy(); d.remove(); });
  }
  // rolling capture of the 2D match canvas for a short goal GIF (gifenc)
  const FR = [], W = 320;   // the last 4 s of the match, kept as small canvases on the graphics side; the pixels are only read when a goal is shared
  function grab() {
    const c = document.getElementById("c"); if (!document.body.classList.contains("inmatch") || document.hidden || !c || !c.width || c.offsetParent === null) return;
    const h = Math.round(W * c.height / c.width), k = FR.length >= 36 ? FR.shift() : document.createElement("canvas"); if (k.width !== W || k.height !== h) { k.width = W; k.height = h; }
    try { k.getContext("2d").drawImage(c, 0, 0, W, h); FR.push(k); } catch (x) {}
  }
  let capT = 0; const px = k => k.data ? k : k.getContext("2d").getImageData(0, 0, k.width, k.height), take = () => FR.splice(0);
  function startCap() { if (!capT) capT = setInterval(grab, 110); }
  async function shareGoal(frames) {
    const { GIFEncoder, quantize, applyPalette } = await import("../vendor/gifenc.esm.js");
    const g = GIFEncoder(); for (const f0 of frames) { const f = px(f0), pal = quantize(f.data, 128), ix = applyPalette(f.data, pal); g.writeFrame(ix, f.width, f.height, { palette: pal, delay: 110 }); }
    g.finish(); const blob = new Blob([g.bytes()], { type: "image/gif" }), file = new File([blob], "goal.gif", { type: "image/gif" });
    if (navigator.canShare && navigator.canShare({ files: [file] })) { try { await navigator.share({ files: [file], title: "Goal" }); return; } catch (x) {} }
    const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "goal.gif"; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  }
  window.polishShareGoal = () => shareGoal(FR.slice());
  function watchScore() {
    const sc = document.getElementById("sc"), bug = document.querySelector(".score"); if (!sc || !bug) return;
    startCap();
    let prev = sc.textContent, t = 0;
    new MutationObserver(() => {
      const now = sc.textContent; if (now === prev) return;
      const tot = s => (s.match(/\d+/g) || []).reduce((a, b) => a + +b, 0), up = tot(now) > tot(prev); prev = now;
      if (!up || calm()) return;
      sc.classList.remove("pl-roll"); void sc.offsetWidth; sc.classList.add("pl-roll");
      bug.classList.remove("pl-goal"); void bug.offsetWidth; bug.classList.add("pl-goal");
      if (window.anime) anime({ targets: bug, scale: [1, 1.06, 1], duration: 520, easing: "easeOutElastic(1, .6)" });
      if (bug.offsetParent !== null) burst(bug);
      clearTimeout(t); t = setTimeout(() => { const fr = take(); if (fr.length > 8 && bug.offsetParent !== null) toast("Goal " + now, { action: "Share goal", onAction: () => shareGoal(fr) }); }, 1400);
    }).observe(sc, { childList: true, characterData: true, subtree: true });
  }
  if (document.readyState === "loading") addEventListener("DOMContentLoaded", () => { watchScore(); enter(document.body); }); else { watchScore(); enter(document.body); }
})();
