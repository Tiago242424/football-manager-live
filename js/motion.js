/* motion.js: the one place that decides how the menus move and sound (desktop). Presentation only: it never reads or writes the game's state.
   MO.go     page changes with the View Transitions API: the bars stay still, the page moves the way you went (along the menu, deeper, back up)
   MO.wipe   the big moments (into a match, out of the squad reveal): a sheet in the club's colour, the screen changes while it is covered
   MO.sound  a small synthesised sound kit, no files; shares the interface-sounds switch in the top bar
   The older per-screen entrances in polish.js stand down while a page change runs (html.mo-nav), so there is one animation per change, not five.
   Read before writing: transitions.dev (timing scale), Codrops cover transitions, swup and barba (leave/enter order), GoogleChromeLabs view-transitions-toolkit,
   Emil Kowalski's motion rules, websfx and uisfx (sound recipes). See docs/CREDITS.md. */
(() => {
  "use strict";
  const H = document.documentElement, RM = matchMedia("(prefers-reduced-motion: reduce)"), calm = () => RM.matches, desk = () => innerWidth > 760;
  const front = () => document.getElementById("front"), $$ = (s, r = document) => [...r.querySelectorAll(s)];

  /* ---------- sound: every cue is one or two short tones or a breath of noise, quiet, with a hair of variation so repeats do not grate ---------- */
  let ac = null, out = null, last = {}; const store = { get: k => { try { return localStorage.getItem(k); } catch (e) { return null; } } };
  const soundOn = () => store.get("fml-uisnd") !== "0" && store.get("fml-mute") !== "1" && !document.hidden;
  const CUE = {   // [kind, from Hz, to Hz, seconds, level, delay, wave]
    hover: [["t", 1500, 1380, .022, .010, 0, "sine"]], press: [["n", 2600, 0, .016, .05], ["t", 420, 250, .05, .05, 0, "triangle"]], tab: [["t", 620, 700, .05, .035, 0, "sine"]],
    next: [["t", 440, 590, .09, .04, 0, "sine"], ["n", 1500, 0, .07, .014]], back: [["t", 590, 430, .09, .04, 0, "sine"], ["n", 1100, 0, .07, .014]],
    deep: [["t", 330, 495, .12, .045, 0, "sine"], ["t", 660, 740, .1, .02, .05, "sine"]], up: [["t", 495, 330, .12, .04, 0, "sine"]],
    open: [["t", 380, 560, .1, .04, 0, "sine"]], close: [["t", 520, 340, .08, .035, 0, "sine"]], ok: [["t", 660, 660, .08, .05, 0, "sine"], ["t", 990, 990, .14, .045, .075, "sine"]],
    bad: [["t", 240, 190, .13, .06, 0, "triangle"], ["t", 180, 150, .16, .05, .11, "triangle"]], note: [["t", 880, 880, .09, .035, 0, "sine"], ["t", 1175, 1175, .16, .03, .09, "sine"]],
    wipe: [["n", 500, 2400, .42, .09], ["t", 90, 60, .34, .1, .06, "sine"]], reward: [["t", 523, 523, .1, .05, 0, "sine"], ["t", 659, 659, .1, .05, .09, "sine"], ["t", 784, 784, .1, .05, .18, "sine"], ["t", 1047, 1047, .34, .05, .27, "sine"]] };
  const GAP = { hover: 70, press: 35, note: 250 };
  function sound(name) {
    const R = CUE[name], now = performance.now(); if (!R || !soundOn() || now - (last[name] || -1e9) < (GAP[name] || 40)) return false; last[name] = now;
    try { const C = window.AudioContext || window.webkitAudioContext; if (!C) return false; if (!ac) { if (navigator.userActivation && !navigator.userActivation.hasBeenActive) return false; ac = new C(); out = ac.createDynamicsCompressor(); out.connect(ac.destination); } if (ac.state === "suspended") ac.resume();
      const v = 1 + (Math.random() - .5) * .05; for (const [k, a, b, d, lv, dl = 0, w] of R) { const t = ac.currentTime + dl + .004, g = ac.createGain(); g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(lv, t + Math.min(.012, d / 3)); g.gain.exponentialRampToValueAtTime(.0001, t + d); g.connect(out);
        if (k === "t") { const o = ac.createOscillator(); o.type = w || "sine"; o.frequency.setValueAtTime(a * v, t); o.frequency.exponentialRampToValueAtTime(b * v, t + d); o.connect(g); o.start(t); o.stop(t + d + .02); }
        else { const n = Math.ceil(ac.sampleRate * d), B = ac.createBuffer(1, n, ac.sampleRate), D = B.getChannelData(0); for (let i = 0; i < n; i++) D[i] = Math.random() * 2 - 1; const s = ac.createBufferSource(), f = ac.createBiquadFilter(); s.buffer = B; f.type = "bandpass"; f.Q.value = .8; f.frequency.setValueAtTime(a, t); if (b) f.frequency.exponentialRampToValueAtTime(b, t + d); s.connect(f).connect(g); s.start(t); } }
      (MO.log = MO.log || []).push(name); if (MO.log.length > 60) MO.log.shift(); return true; } catch (e) { return false; } }

  /* ---------- where things are: the order of the menu gives left and right ---------- */
  const ORDER = ["overview", "inbox", "calendar", "wspre", "office", "cpmap", "mkmsg", "fllobby", "pro", "squad", "dynamics", "sheet", "training", "skills", "mkacad", "stats", "lobby", "cup", "ctcup", "world", "market", "club", "finances", "history", "grounds", "kits"];
  const DEEP = new Set(["player", "match", "prematch", "fpprof", "mkdeal", "clubprof"]), BIG = new Set(["enter"]);
  const at = k => ORDER.indexOf(k);
  function kind(b) { const o = b.dataset.o, scr = front().dataset.scr || "overview";
    if (o === "wsback") return "back"; if (o === "wsfwd") return "next"; if (DEEP.has(o)) return "deep";
    if (b.closest(".fmsub, .mntabs, .fpsubs")) { const on = b.parentElement.querySelector("button.on, [aria-current=true], [aria-current=page]"), K = [...b.parentElement.children]; return on && K.indexOf(b) < K.indexOf(on) ? "back" : "next"; }
    const i = at(scr), j = at(o); return i < 0 || j < 0 ? "deep" : j > i ? "next" : "back"; }
  // a press that changes the page: the section bar, its sub-bar, page tabs, back and forward, and rows that open a player or a match
  const NAV = ".wstop .wssec button, .wstop .wsnav button, .fmtop nav button, .fpsec button, .rail button, .fmsub button.cl, #front :is(.mnpage, .frx) [data-o=player], #front :is(.mnpage, .frx) [data-o=match], #front [data-o=prematch]";
  let vt = null, tid = 0, slow = 0; const seen = new Set();
  function go(b, e, k) {
    const f = front(), tab = !!b.closest(".fmsub, .mntabs"), page = !!b.closest(".fpsubs");   // a section is another room, so the place itself moves past; a page of the same section is the same room, so only the page changes; a tab only fades
    H.dataset.mo = k === "deep" ? "deep" : tab ? "tab" : page ? "page" : "side"; H.style.setProperty("--mo-dx", (k === "next" ? 1 : k === "back" ? -1 : 0) * (tab || page ? 0 : 34) + "px"); H.style.setProperty("--mo-sy", f.scrollTop + "px");
    const hero = k === "deep" && (b.querySelector(".name") || b.querySelector(".tn, b, strong") || null), rate = k === "deep" && b.querySelector(".frrt, .frrate b") || null, run = () => { if (hero) hero.style.viewTransitionName = ""; if (rate) rate.style.viewTransitionName = ""; const ev = new MouseEvent("click", { bubbles: true, cancelable: true, view: window, clientX: e.clientX, clientY: e.clientY }); ev.__pl = ev.__mo = 1; b.dataset.vt = "1"; try { b.dispatchEvent(ev); } finally { delete b.dataset.vt; }
      if (hero) { const h = $$(".front h1, .front h2, .front .fpname").find(x => x.textContent.includes(hero.textContent.trim().split(" ").pop())); if (h) h.style.viewTransitionName = "pl-hero"; } if (rate) { const r = document.querySelector("#front .wpovr b"); if (r) r.style.viewTransitionName = "pl-rate"; } };
    H.classList.add("mo-nav"); if (hero) hero.style.viewTransitionName = "pl-hero"; if (rate) rate.style.viewTransitionName = "pl-rate"; const id = ++tid, t0 = performance.now();
    const v = vt = document.startViewTransition(run), q = () => {}; v.ready.catch(q); v.updateCallbackDone.catch(q);
    v.finished.catch(q).finally(() => { if (performance.now() - t0 > 2600 && !document.hidden) slow++; else if (slow) slow--; if (id !== tid) return; vt = null; H.classList.remove("mo-nav"); $$("[style*=view-transition-name]").forEach(x => x.style.viewTransitionName = ""); }); }

  /* ---------- the wipe ---------- */
  const COVER = 250; let wiping = false;
  function club() { if (window.ClubTheme) return ClubTheme.deep; const c = front() && front().querySelector(".fmlogo svg, .mnid svg"); if (!c) return "#1f5fbf"; for (const n of c.querySelectorAll("[fill]")) { const m = /^#([0-9a-f]{6})$/i.exec(n.getAttribute("fill")); if (!m) continue; const v = parseInt(m[1], 16), r = v >> 16, g = v >> 8 & 255, b = v & 255; if (Math.max(r, g, b) - Math.min(r, g, b) > 50) return "#" + m[1]; } return "#1f5fbf"; }
  function sheet() { let el = document.getElementById("mowipe"); if (!el) { el = document.createElement("div"); el.id = "mowipe"; el.setAttribute("aria-hidden", "true"); el.innerHTML = "<i></i><i></i><i></i><b></b>"; document.body.appendChild(el); } return el; }
  function wipe(o, fn) { if (calm() || wiping || !document.body.animate) { fn(); return; } wiping = true;
    const el = sheet();
    el.style.setProperty("--mo-club", o.color || club()); const T = el.querySelector("b"); T.innerHTML = ""; if (o.crest) T.appendChild(o.crest.cloneNode(true)); if (o.title) T.append(o.title); if (o.sub) { const s = document.createElement("small"); s.textContent = o.sub; T.appendChild(s); }
    el.classList.add("on"); sound("wipe"); const S = $$("i", el), A = "translateX(-135%) skewX(-14deg)", M = "translateX(0) skewX(-14deg)", Z = "translateX(135%) skewX(-14deg)", hold = o.title ? 520 : 60;
    S.forEach((c, i) => { c.getAnimations().forEach(a => a.cancel()); c.animate([{ transform: A }, { transform: M }], { duration: COVER, delay: [0, 24, 40][i], easing: "cubic-bezier(.32,.72,0,1)", fill: "both" }); });
    if (o.title) T.animate([{ opacity: 0, transform: "translateY(16px)" }, { opacity: 1, transform: "none" }], { duration: 260, delay: COVER, easing: "cubic-bezier(.22,1,.36,1)", fill: "both" });
    const done = () => { el.classList.remove("on"); wiping = false; }; setTimeout(done, 4000);   // whatever happens, the screen is given back
    setTimeout(() => { try { fn(); } catch (x) { console.error(x); } setTimeout(() => { if (o.title) T.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 140, fill: "both" });
      let n = 0; S.slice().reverse().forEach((c, i) => { const a = c.animate([{ transform: M }, { transform: Z }], { duration: 340, delay: 60 + [0, 26, 44][i], easing: "cubic-bezier(.65,0,.35,1)", fill: "both" }); a.onfinish = () => { if (++n === 3) done(); }; }); }, hold); }, COVER + 50); }

  /* ---------- kick-off: the two name boards of the match card grow into two doors in the clubs' colours, the crests go with them, and they open on the pitch ---------- */
  function doors(P, fn) { if (calm() || wiping || !document.body.animate) { fn(); return; } wiping = true; const el = sheet(); el.className = "on doors"; sound("wipe");
    const W = innerWidth, h = innerHeight, E = "cubic-bezier(.32,.72,0,1)", D = P.map((p, i) => { const d = document.createElement("div"); d.className = "door"; d.style.cssText = `left:${i ? 50 : 0}%;background:${p.paint};color:${p.ink}`; const n = document.createElement("b"); n.textContent = p.name; const c = document.createElement("span"); c.append(p.crest); d.append(c, n); el.append(d); return { d, c, n, p, i }; });
    for (const { d, c, n, p, i } of D) { const r = p.board; d.animate([r ? { clipPath: `inset(${r.top}px ${i ? W - r.right : W / 2 - r.right}px ${h - r.bottom}px ${i ? r.left - W / 2 : 0}px)` } : { clipPath: i ? "inset(0 0 0 100%)" : "inset(0 100% 0 0)" }, { clipPath: "inset(0 0 0 0)" }], { duration: 300, easing: E, fill: "both" });
      const to = c.getBoundingClientRect(), a = p.at; c.animate([a ? { transform: `translate(${a.left + a.width / 2 - to.left - to.width / 2}px, ${a.top + a.height / 2 - to.top - to.height / 2}px) scale(${a.width / to.width})` } : { transform: `translateX(${i ? 60 : -60}px)`, opacity: 0 }, { transform: "none", opacity: 1 }], { duration: 380, easing: E, fill: "both" }); n.animate([{ opacity: 0, transform: "translateY(14px)" }, { opacity: 1, transform: "none" }], { duration: 240, delay: 180, easing: "cubic-bezier(.22,1,.36,1)", fill: "both" }); }
    const done = () => { if (!D[0].d.isConnected) return; D.forEach(x => x.d.remove()); el.className = ""; wiping = false; }; setTimeout(done, 4000);
    setTimeout(() => { try { fn(); } catch (x) { console.error(x); } setTimeout(() => D.forEach(({ d, i }) => { const a = d.animate([{ transform: "none" }, { transform: `translateX(${i ? 101 : -101}%)` }], { duration: 420, easing: "cubic-bezier(.65,0,.35,1)", fill: "both" }); if (i) a.onfinish = done; }), 520); }, 380); }

  addEventListener("click", e => { const g = !e.__mo && e.target.closest && e.target.closest(".rvsum .go"); if (!g || calm() || !desk()) return; e.stopImmediatePropagation(); e.preventDefault(); wipe({}, () => { const ev = new MouseEvent("click", { bubbles: true, cancelable: true }); ev.__mo = ev.__pl = 1; g.dispatchEvent(ev); }); }, true);

  /* ---------- one listener for every press; on window, so it runs before the older ones ---------- */
  addEventListener("click", e => { if (e.__mo || e.__pl || !e.isTrusted && !window.moLive || !desk() || e.button || e.ctrlKey || e.metaKey || e.shiftKey || !front() || !front().classList.contains("fm")) return;
    const b = e.target.closest && e.target.closest("[data-o]"); if (!b || b.disabled || b.dataset.vt || b.closest("[role=dialog]:not(#front)")) return;   // #front itself is a dialog over the pitch: the old test for one stopped every menu transition from running
   
    if (BIG.has(b.dataset.o) && !document.body.classList.contains("inmatch")) { e.stopImmediatePropagation(); e.preventDefault(); const c = document.querySelector("#front .fmlogo svg"), duel = window.Frame && Frame.duel && Frame.duel(b.dataset.mid), open = duel ? f => doors(duel, f) : f => wipe({ title: "Match day", sub: b.title || "", crest: c }, f); open(() => { const ev = new MouseEvent("click", { bubbles: true, cancelable: true, view: window }); ev.__mo = ev.__pl = 1; (b.isConnected ? b : document.querySelector(`#front [data-o=enter][data-mid="${b.dataset.mid}"]`) || b).dispatchEvent(ev); }); return; }
    if (!b.matches(NAV)) return; if (b.classList.contains("on") && !b.matches(".fmsub button")) return; const k = kind(b); sound(k); if (b.dataset.o === "player" && b.closest(".frx, .mnpage")) return;   /* a player opens on the click itself, with nothing played in front of him */
    if (calm() || !document.startViewTransition || slow >= 3) return;   // a machine that cannot keep up gets instant pages instead of a slow slide
    if (vt) try { vt.skipTransition(); } catch (x) {}
    e.stopImmediatePropagation(); e.preventDefault(); go(b, e, k); }, true);

  // press and hover sounds; a page button's own cue plays on release, so only the click is heard on the way down
  addEventListener("pointerdown", e => { if (vt) try { vt.skipTransition(); } catch (x) {} H.classList.remove("mo-keys"); ring(null); const b = e.target.closest && e.target.closest("button, [data-o], [role=button], summary, select"); if (b && !b.disabled && desk()) sound("press"); }, { capture: true, passive: true });
  let hov = null; if (matchMedia("(hover: hover) and (pointer: fine)").matches) addEventListener("pointerover", e => { const b = e.target.closest && e.target.closest("button, [data-o]"); if (b === hov) return; hov = b; if (b && !b.disabled && b.closest("#front") && !b.closest("tr, table")) sound("hover"); }, { passive: true });

  /* ---------- keyboard: one ring that travels, so the eye never loses it ---------- */
  let rg = null; function ring(el) { if (!el) { rg && rg.classList.remove("on"); return; } if (!rg) { rg = document.createElement("div"); rg.id = "moring"; rg.setAttribute("aria-hidden", "true"); document.body.appendChild(rg); } const r = el.getBoundingClientRect(); if (!r.width) return ring(null); const first = !rg.classList.contains("on"); if (first) rg.style.transition = "none"; rg.style.transform = `translate(${r.left - 3}px, ${r.top - 3}px)`; rg.style.width = r.width + 2 + "px"; rg.style.height = r.height + 2 + "px"; rg.style.borderRadius = `calc(${getComputedStyle(el).borderRadius || "6px"} + 3px)`; if (first) { rg.offsetWidth; rg.style.transition = ""; } rg.classList.add("on"); }
  addEventListener("focusin", e => { const el = e.target; if (!desk() || !el.matches || !el.closest("#front") || el.matches("input, textarea, select") || !el.matches(":focus-visible")) return ring(null); if (!H.classList.contains("mo-keys")) return; ring(el); sound("hover"); });
  addEventListener("keydown", e => { if (/^(Tab|Arrow)/.test(e.key)) H.classList.add("mo-keys"); }, true); addEventListener("scroll", () => { if (rg && rg.classList.contains("on") && document.activeElement) ring(document.activeElement); }, { capture: true, passive: true });

  /* ---------- what appears on screen: tiles that answer the pointer, dialogs and notices that can be heard, the squad reveal dealt card by card ---------- */
  const TILE = "#front.fm .mkcard, #front.fm .rscard, #front.fm .ocard[data-o], #front.fm .tile[data-o], #front.fm section[data-o], #front.fm .drill, #front.fm .fpcard[data-o]";
  function tag(root) { $$(TILE, root).forEach(x => x.classList.add("mo-tile")); }
  new MutationObserver(L => { for (const m of L) for (const n of m.addedNodes) { if (n.nodeType !== 1) continue; if (n.id === "mowipe" || n.id === "moring") continue;
      if (n.matches(".gn")) { const t = [...n.classList].join(" ") + " " + (n.dataset.tone || ""); sound(/good/.test(t) ? "ok" : /bad/.test(t) ? "bad" : "note"); } else if (n.matches(".gp-rw")) sound("reward"); else if (n.matches("[role=dialog]")) sound("open");
      if (n.querySelectorAll) { const P = n.matches(".rvpitch") ? n : n.querySelector(".rvpitch"); if (P) $$(".rvrow", P).flatMap(r => [...r.children]).reverse().forEach((c, i) => c.style.setProperty("--i", i)); } } if (!raf) raf = requestAnimationFrame(() => { raf = 0; tag(document); }); }).observe(document.body, { childList: true, subtree: true }); let raf = 0;

  const MO = window.MO = { go, wipe, doors, sound, soundOn, kind, get busy() { return H.classList.contains("mo-nav"); }, seen, CUE }; tag(document);
})();
