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
  const NOGLOW = '.ofcspot, .grlab, .mndot, .tabbar button, .u27-khint, .wsnav button, tr, td, th';
  const front = () => document.getElementById("front");
  const coarse = () => matchMedia("(pointer: coarse)").matches || innerWidth <= 700;
  const seen = new WeakSet();
  const rgba = s => { const m = s.match(/[\d.]+/g); return m ? m.map(Number).concat(m.length < 4 ? [1] : []) : [0, 0, 0, 0]; };
  const sat = ([r, g, b]) => { const mx = Math.max(r, g, b), mn = Math.min(r, g, b); return mx ? (mx - mn) / mx : 0; };

  function tag(e) {
    if (seen.has(e) || !e.isConnected) return; const s = getComputedStyle(e); if (s.display === "none") return; seen.add(e);
    if (e.tagName !== "BUTTON" || e.matches(NOGLOW)) return;
    if (s.position === "static") e.classList.add("bt-pos");
    const bg = s.backgroundColor.startsWith("color(") ? [47, 214, 115, .9] : rgba(s.backgroundColor);
    if (getComputedStyle(e, "::before").content === "none") {
      e.classList.add("bt-glow"); e.style.setProperty("--bt-r", s.borderTopLeftRadius);
      if (bg[3] > .5 && sat(bg) > .35 && !e.matches(".fmgo")) e.style.setProperty("--bt-g", `rgb(${bg[0]},${bg[1]},${bg[2]})`);
    }
    if (bg[3] > .04 && s.boxShadow === "none") e.classList.add("bt-fill");
    if (e.matches(CTA)) e.classList.add("bt-cta");
  }

  // hit slop for small targets
  function slop(f) {
    const min = coarse() ? 44 : 40;
    const all = [...f.querySelectorAll(CL)].filter(e => e.offsetParent || getComputedStyle(e).position === "fixed");
    const rs = all.map(e => e.getBoundingClientRect());
    all.forEach((e, i) => {
      const r = rs[i]; let k = e.querySelector(":scope > .bt-slop");
      if (!r.width || e.matches("tr, td, th, .grlab, .ofcspot") || (r.width >= min && r.height >= min)) { if (k) k.remove(); return; }
      if (getComputedStyle(e).position === "static") e.classList.add("bt-pos");
      const need = d => Math.max(0, (min - d) / 2);
      let t = need(r.height), bm = t, l = need(r.width), rt = l;
      rs.forEach((o, j) => {   // stop half-way to any neighbour so the slop never steals its clicks
        if (j === i || !o.width || all[j].contains(e) || e.contains(all[j])) return;
        const hOv = o.left < r.right && o.right > r.left, vOv = o.top < r.bottom && o.bottom > r.top;
        if (hOv && o.bottom <= r.top) t = Math.min(t, (r.top - o.bottom) / 2);
        if (hOv && o.top >= r.bottom) bm = Math.min(bm, (o.top - r.bottom) / 2);
        if (vOv && o.right <= r.left) l = Math.min(l, (r.left - o.right) / 2);
        if (vOv && o.left >= r.right) rt = Math.min(rt, (o.left - r.right) / 2);
      });
      if (!(t + bm + l + rt)) { if (k) k.remove(); return; }
      if (!k) { k = document.createElement("span"); k.className = "bt-slop"; k.setAttribute("aria-hidden", "true"); e.append(k); }
      k.style.cssText = `--bt-st:${-t}px;--bt-sb:${-bm}px;--bt-sl:${-l}px;--bt-sr:${-rt}px`;
    });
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
    q = 0; const f = front(); if (!f) return;
    f.querySelectorAll("button").forEach(tag); slop(f); grounds();
  }
  const soon = () => { if (!q) q = requestAnimationFrame(() => setTimeout(pass, 0)); };
  function boot() {
    const f = front(); if (!f) return setTimeout(boot, 400);
    new MutationObserver(soon).observe(f, { childList: true, subtree: true }); addEventListener("resize", soon); soon();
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
