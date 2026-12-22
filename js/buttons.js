/* buttons.js: button accuracy + glow classes for css/buttons.css. No engine/economy changes.
   1. tags buttons in #front for the glow (bt-glow / bt-fill / bt-cta, --bt-r, --bt-g = own tint when saturated, else accent)
   2. hit slop: an invisible child grows targets under 40 px (desktop) / 44 px (touch) without changing their look,
      clamped so it never reaches into a neighbouring clickable
   3. press guard: :active scale shrinks the box ~1.5 % per side; a press that starts on a button and ends inside its
      original rect still clicks that button instead of falling through to the parent
   4. double-fire: a second click of the same double-click on an action button is dropped (steppers excepted)
   5. grounds labels: overlapping map labels are stacked so each stays clickable */
(() => {
  "use strict";
  const CL = 'button, [data-o], [role="button"], [role="tab"], summary';
  const CTA = '.fmgo, .go, .cgo, .rsbuy, [data-o="enter"], .trhero button';
  const NOGLOW = '.gw button, .ofcspot, .grlab, .mndot, .tabbar button, .u27-khint, .wsnav button, tr, td, th';
  const front = () => document.getElementById("front");
  const coarse = () => matchMedia("(pointer: coarse)").matches || innerWidth <= 700;
  const seen = new WeakSet();
  const rgba = s => { const m = s.match(/[\d.]+/g); return m ? m.map(Number).concat(m.length < 4 ? [1] : []) : [0, 0, 0, 0]; };
  const sat = ([r, g, b]) => { const mx = Math.max(r, g, b), mn = Math.min(r, g, b); return mx ? (mx - mn) / mx : 0; };

  function tagAll(L) { const W = [];   // read every style, then write
    for (const e of L) { if (seen.has(e)) continue; const s = getComputedStyle(e); if (s.display === "none") continue; seen.add(e); if (e.tagName !== "BUTTON" || e.matches(NOGLOW)) continue;
      const bg = s.backgroundColor.startsWith("color(") ? [47, 214, 115, .9] : rgba(s.backgroundColor), cls = [], glow = getComputedStyle(e, "::before").content === "none"; if (s.position === "static") cls.push("bt-pos"); if (glow) cls.push("bt-glow"); if (bg[3] > .04 && s.boxShadow === "none") cls.push("bt-fill"); if (e.matches(CTA)) cls.push("bt-cta");
      W.push([e, cls, glow ? s.borderTopLeftRadius : "", glow && bg[3] > .5 && sat(bg) > .35 && !e.matches(".fmgo") ? `rgb(${bg[0]},${bg[1]},${bg[2]})` : ""]); }
    for (const [e, cls, r, g] of W) { if (cls.length) e.classList.add(...cls); if (r) e.style.setProperty("--bt-r", r); if (g) e.style.setProperty("--bt-g", g); } }

  // hit slop for small targets: everything is measured first and changed afterwards, so the browser lays the page out once, not once per button
  const SLOP = new WeakMap();
  function slop(f) {
    const min = coarse() ? 44 : 40, all = [], rs = [];
    for (const e of f.querySelectorAll(CL)) { const r = e.getBoundingClientRect(); if (r.width && r.height) { all.push(e); rs.push(r); } }
    // neighbours are looked up by height band, not by comparing every pair
    const BAND = 64, bands = new Map(); rs.forEach((r, i) => { for (let b = Math.floor((r.top - min) / BAND); b <= Math.floor((r.bottom + min) / BAND); b++) { const L = bands.get(b); if (L) L.push(i); else bands.set(b, [i]); } });
    const todo = [];
    all.forEach((e, i) => { const r = rs[i];
      if (e.matches("tr, td, th, .grlab, .ofcspot") || (r.width >= min && r.height >= min)) { if (SLOP.get(e)) todo.push([e, null]); return; }
      const need = d => Math.max(0, (min - d) / 2); let t = need(r.height), bm = t, l = need(r.width), rt = l; const done = new Set();
      for (let b = Math.floor(r.top / BAND); b <= Math.floor(r.bottom / BAND); b++) for (const j of bands.get(b) || []) {   // stop half-way to any neighbour so the slop never steals its clicks
        if (j === i || done.has(j)) continue; done.add(j); const o = rs[j], hOv = o.left < r.right && o.right > r.left, vOv = o.top < r.bottom && o.bottom > r.top; if (!hOv && !vOv || all[j].contains(e) || e.contains(all[j])) continue;
        if (hOv && o.bottom <= r.top) t = Math.min(t, (r.top - o.bottom) / 2); if (hOv && o.top >= r.bottom) bm = Math.min(bm, (o.top - r.bottom) / 2);
        if (vOv && o.right <= r.left) l = Math.min(l, (r.left - o.right) / 2); if (vOv && o.left >= r.right) rt = Math.min(rt, (o.left - r.right) / 2); }
      const css = t + bm + l + rt ? `--bt-st:${-t}px;--bt-sb:${-bm}px;--bt-sl:${-l}px;--bt-sr:${-rt}px` : null; if ((SLOP.get(e) || null) !== css || css && !(e.lastElementChild && e.lastElementChild.classList.contains("bt-slop"))) todo.push([e, css, css && !e.classList.contains("bt-pos") && getComputedStyle(e).position === "static"]); });
    for (const [e, css, st] of todo) { let k = e.querySelector(":scope > .bt-slop"); if (!css) { if (k) k.remove(); SLOP.delete(e); continue; } if (st) e.classList.add("bt-pos"); if (!k) { k = document.createElement("span"); k.className = "bt-slop"; k.setAttribute("aria-hidden", "true"); e.append(k); } k.style.cssText = css; SLOP.set(e, css); }
  }

  // grounds: stack overlapping labels (independent `translate` keeps the projection transform intact)
  function grounds() {
    const ls = [...document.querySelectorAll("#front .grlab")].filter(e => e.offsetParent); if (ls.length < 2) return;
    ls.forEach(e => e.style.translate = ""); const rs = ls.map(e => e.getBoundingClientRect()), placed = [];
    ls.map((e, i) => [e, rs[i]]).sort((a, b) => a[1].left - b[1].left).forEach(([e, r]) => {
      let dy = 0; const hit = d => placed.some(p => Math.min(p.right, r.right) - Math.max(p.left, r.left) > 0 && Math.min(p.bottom, r.bottom + d) - Math.max(p.top, r.top + d) > -4);
      while (hit(dy) && dy > -400) dy -= r.height + 6;
      if (dy) e.style.translate = `0 ${dy}px`; placed.push({ left: r.left, right: r.right, top: r.top + dy, bottom: r.bottom + dy });
    });
  }

  let q = 0;
  function pass() {
    q = 0; const f = front(); if (!f || document.hidden) return; if (f.offsetWidth === 0) return;
    slop(f); tagAll(f.querySelectorAll("button")); grounds(); if (mo) mo.takeRecords();   // its own additions are not a reason to run again
  }
  const idle = window.requestIdleCallback ? f => requestIdleCallback(f, { timeout: 250 }) : f => setTimeout(f, 30); let mo = null;
  const soon = () => { if (!q) q = requestAnimationFrame(() => idle(pass)); };
  function boot() {
    const f = front(); if (!f) return setTimeout(boot, 400);
    (mo = new MutationObserver(soon)).observe(f, { childList: true, subtree: true }); addEventListener("resize", soon); soon();
    setInterval(() => { if (document.querySelector("#front .grlab")) grounds(); }, 700);   // the map camera moves labels
  }

  // press guard + double-fire
  let press = null, lastEl = null, lastT = 0;
  addEventListener("pointerdown", e => {
    const el = e.target.closest && e.target.closest(CL); press = el ? { el, r: el.getBoundingClientRect() } : null;
  }, true);
  addEventListener("click", e => {
    const p = press; press = null;
    if (p && p.el.isConnected && !(p.el === e.target || p.el.contains(e.target)) && e.isTrusted) {
      const { r } = p; if (e.clientX >= r.left - 2 && e.clientX <= r.right + 2 && e.clientY >= r.top - 2 && e.clientY <= r.bottom + 2) {
        e.stopImmediatePropagation(); e.preventDefault(); p.el.click(); return;
      }
    }
    const el = e.target.closest && e.target.closest("[data-o]");
    if (el && e.isTrusted && e.detail > 1 && el === lastEl && performance.now() - lastT < 450) {
      const t = (el.textContent || "").trim();
      if (!(t.length <= 2 || /^[+\-−‹›]/.test(t) || el.hasAttribute("data-repeat"))) { e.stopImmediatePropagation(); e.preventDefault(); return; }
    }
    lastEl = el; lastT = performance.now();
  }, true);

  window.btAudit = pass;
  if (document.readyState === "loading") addEventListener("DOMContentLoaded", boot); else boot();
})();
