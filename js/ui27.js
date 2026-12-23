/* ui27.js: second polish pass using snippets from the game-ui-polish skill. Credits in css/ui27.css and docs/CREDITS.md.
   Hooks existing selectors through one MutationObserver; navigation reuses the app's own [data-o] click delegation. */
(() => {
  "use strict";
  const RM = matchMedia("(prefers-reduced-motion: reduce)"), calm = () => RM.matches;
  const front = () => document.getElementById("front");
  const vis = el => !!el && el.getClientRects().length > 0 && getComputedStyle(el).visibility !== "hidden";

  /* ---------- Command palette (shadcn Command / cmdk), Ctrl/Cmd+K or "/" ---------- */
  const SCREENS = [
    ["Overview", "overview", "Home"], ["Journey", "ff-journey", "Home"], ["Stadium", "fpstad", "Club"], ["Squad", "squad", "Team"], ["Training", "training", "Team"], ["Player stats", "stats", "Team"],
    ["Dynamics", "dynamics", "Team"], ["Medical", "medact", "Team"], ["Transfer market", "market", "Club"], ["Academy", "mkacad", "Club"],
    ["Finances", "finances", "Club"], ["Club", "club", "Club"], ["Grounds & facilities", "grounds", "Club"], ["Kits & crest", "kits", "Club"],
    ["Calendar & fixtures", "calendar", "Season"], ["Inbox", "inbox", "Season"], ["Manager skills", "skills", "Manager"], ["League lobby", "lobby", "League"], ["Mods", "mods", "Game"]];
  function go(o) {
    const own = [...document.querySelectorAll(`[data-o="${o}"]`)].find(b => vis(b) && !b.dataset.c && !b.dataset.pid && !b.dataset.mid);
    if (own) return own.click();
    const f = front(); if (!f) return; const t = document.createElement("button"); t.dataset.o = o; t.hidden = true; f.prepend(t); t.click(); t.remove();
  }
  let pal, sel = 0, shown = [], ret = null;
  function items() {
    const ps = [...document.querySelectorAll('#front [data-o="player"][data-pid]')].slice(0, 400).map(b => [(b.querySelector(".tn, .name, b, strong") || b).textContent.trim(), null, "Player", b.dataset.pid])
      .filter((x, i, a) => x[0] && x[0].length < 40 && a.findIndex(y => y[3] === x[3]) === i);
    return SCREENS.map(s => [s[0], s[1], s[2]]).concat(ps);
  }
  function draw() {
    const q = pal.querySelector("input").value.toLowerCase().trim(), ul = pal.querySelector("ul");
    const all = items(), order = q && window.MV && MV.rank(all.map(i => i[0] + " " + i[2]), q); shown = (order ? order.map(k => all[k]) : all.filter(i => !q || (i[0] + " " + i[2]).toLowerCase().includes(q))).slice(0, 40); sel = Math.min(sel, Math.max(0, shown.length - 1));
    ul.innerHTML = shown.length ? shown.map((i, k) => `<li role="option" id="u27o${k}" data-k="${k}" aria-selected="${k === sel}"><span></span><small>${i[2]}</small></li>`).join("") : '<li aria-disabled="true">No matches</li>';
    ul.querySelectorAll("li[data-k] span").forEach((s, k) => s.textContent = shown[k][0]);
    pal.querySelector("input").setAttribute("aria-activedescendant", shown.length ? "u27o" + sel : "");
    const a = ul.querySelector('[aria-selected="true"]'); a && a.scrollIntoView({ block: "nearest" });
  }
  function pick(k) {
    const i = shown[k]; if (!i) return; close();
    if (i[3]) { const b = [...document.querySelectorAll(`#front [data-o="player"][data-pid="${i[3]}"]`)][0]; b && b.click(); } else go(i[1]);
  }
  function open() {
    if (!pal) {
      pal = document.createElement("div"); pal.className = "u27-cmd"; pal.hidden = true; pal.setAttribute("role", "dialog"); pal.setAttribute("aria-modal", "true"); pal.setAttribute("aria-label", "Go to");
      pal.innerHTML = '<div class="u27-cbox"><input class="u27-cin" placeholder="Go to a screen or player…" aria-label="Go to a screen or player" role="combobox" aria-controls="u27list" aria-expanded="true" autocomplete="off" spellcheck="false"><ul class="u27-clist" id="u27list" role="listbox"></ul><div class="u27-cfoot"><span><kbd>↑</kbd> <kbd>↓</kbd> move</span><span><kbd>↵</kbd> open</span><span><kbd>Esc</kbd> close</span></div></div>';
      document.body.appendChild(pal); const inp = pal.querySelector("input");
      inp.addEventListener("input", () => { sel = 0; draw(); });
      inp.addEventListener("keydown", e => {
        if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); if (shown.length) { sel = (sel + (e.key === "ArrowDown" ? 1 : -1) + shown.length) % shown.length; draw(); } }
        else if (e.key === "Enter") { e.preventDefault(); pick(sel); } else if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); close(); }
      });
      pal.addEventListener("click", e => { const l = e.target.closest("li[data-k]"); if (l) pick(+l.dataset.k); else if (e.target === pal) close(); });
    }
    ret = document.activeElement; pal.hidden = false; const inp = pal.querySelector("input"); inp.value = ""; sel = 0; draw(); inp.focus();
  }
  function close() { if (!pal || pal.hidden) return; pal.hidden = true; if (ret && ret.focus && document.contains(ret)) ret.focus(); }
  window.ui27Palette = { open, close };
  addEventListener("keydown", e => {
    const typing = /^(INPUT|TEXTAREA|SELECT)$/.test((e.target || {}).tagName || "") || (e.target && e.target.isContentEditable);
    if (((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") || (e.key === "/" && !typing && !e.metaKey && !e.ctrlKey)) {
      if (!document.querySelector("#front.fm")) return; e.preventDefault(); pal && !pal.hidden ? close() : open();
    }
  });
  function hint() {
    const on = vis(document.querySelector("#front.fm")) && ![...document.querySelectorAll("#wlsb, .wlov")].some(vis);
    let h = document.querySelector(".u27-khint");
    if (on && !h) { h = document.createElement("button"); h.type = "button"; h.className = "u27-khint"; h.innerHTML = `Go to… <kbd>${/Mac|iPhone|iPad/.test(navigator.platform) ? "⌘" : "Ctrl"} K</kbd>`; h.onclick = open; document.body.appendChild(h); }
    if (h) h.hidden = !on;
  }

  /* ---------- Shimmer: one primary match CTA per screen ---------- */
  function shimmer() {
    const f = front(); if (!f || calm()) return;
    const cur = f.querySelector(".u27-shim"); if (cur && vis(cur)) return; cur && cur.classList.remove("u27-shim");
    const b = [...f.querySelectorAll('button.go[data-o="enter"], button.go[data-o="prematch"], .mnhero button.go')].find(vis); b && b.classList.add("u27-shim");
  }

  /* ---------- Blur-fade stagger on fresh screen sections ---------- */
  const seen = new WeakSet();
  function blurFade() {
    const f = front(); if (!f || calm()) return; let i = 0;
    f.querySelectorAll(".mnmain > section, .mnside > section, .mnhome > *, .fdash > div").forEach(s => {
      if (seen.has(s)) return; seen.add(s); s.style.setProperty("--u27-d", Math.min(i++ * 40, 280) + "ms"); s.classList.add("u27-bf");
      s.addEventListener("animationend", () => { s.classList.remove("u27-bf"); s.style.removeProperty("--u27-d"); }, { once: true });
    });
  }

  /* ---------- Animated list: new lines in chat, negotiation and inbox lists ---------- */
  const LISTS = ".mkmsgs, .msgs, .lbchat, .flchat, .mninbox tbody";
  const listSeen = new WeakSet();
  function lists(added) {
    if (calm()) return;
    added.forEach(n => { if (n.nodeType !== 1 || !n.parentElement) return; const l = n.parentElement.closest(LISTS);
      if (l && listSeen.has(l) && n.parentElement.matches(LISTS + ", " + LISTS.split(", ").map(s => s + " > *").join(", "))) { n.classList.add("u27-new"); n.addEventListener("animationend", () => n.classList.remove("u27-new"), { once: true }); } });
    document.querySelectorAll(LISTS).forEach(l => listSeen.add(l));
  }

  /* ---------- Loader dots after "Loading…" labels ---------- */
  function loaders() {
    const f = front(); if (!f) return;
    f.querySelectorAll("p, span, div, small").forEach(el => {
      if (el.children.length || el.dataset.u27l || !/^(Loading|Saving|Connecting|Simulating)\b.*…$/.test(el.textContent.trim())) return;
      el.dataset.u27l = 1; el.setAttribute("aria-busy", "true"); el.insertAdjacentHTML("beforeend", '<span class="u27-dots" aria-hidden="true"><i></i><i></i><i></i></span>');
    });
  }

  /* ---------- Spotlight follows the pointer on KPI tiles and market cards ---------- */
  document.addEventListener("pointermove", e => {
    const c = e.target.closest && e.target.closest("#front.fm .mnk, #front.fm .mkcard"); if (!c) return;
    const r = c.getBoundingClientRect(); c.style.setProperty("--u27-mx", (e.clientX - r.left) + "px"); c.style.setProperty("--u27-my", (e.clientY - r.top) + "px");
  }, { passive: true });

  /* ---------- Tooltips for icon-only buttons (first after 400 ms, peers instantly) ---------- */
  let tip, tipT, lastHide = 0;
  function showTip(b) {
    if (!tip) { tip = document.createElement("div"); tip.className = "u27-tip"; tip.setAttribute("role", "tooltip"); document.body.appendChild(tip); }
    tip.textContent = b.getAttribute("aria-label"); const r = b.getBoundingClientRect(), peer = performance.now() - lastHide < 500;
    tip.classList.toggle("peer", peer); tip.style.left = Math.max(8, Math.min(innerWidth - tip.offsetWidth - 8, r.left + r.width / 2 - tip.offsetWidth / 2)) + "px";
    tip.style.top = (r.bottom + 8 + tip.offsetHeight > innerHeight ? r.top - tip.offsetHeight - 8 : r.bottom + 8) + "px"; tip.classList.add("on");
  }
  function hideTip() { clearTimeout(tipT); if (tip && tip.classList.contains("on")) { tip.classList.remove("on"); lastHide = performance.now(); } }
  const iconOnly = b => b && b.getAttribute("aria-label") && !b.textContent.trim().replace(/\d+/g, "");
  document.addEventListener("pointerover", e => {
    if (e.pointerType !== "mouse") return; const b = e.target.closest && e.target.closest("button[aria-label], a[aria-label]");
    if (!iconOnly(b)) return hideTip(); clearTimeout(tipT); const peer = performance.now() - lastHide < 500; tipT = setTimeout(() => showTip(b), peer ? 0 : 400);
  });
  document.addEventListener("pointerout", e => { if (e.target.closest && e.target.closest("button[aria-label], a[aria-label]") && !(e.relatedTarget && e.target.contains(e.relatedTarget))) hideTip(); });
  document.addEventListener("focusin", e => { const b = e.target; if (b.matches && b.matches(":focus-visible") && iconOnly(b)) showTip(b); });
  document.addEventListener("focusout", hideTip); addEventListener("scroll", hideTip, { passive: true, capture: true });

  /* ---------- Ripple on touch presses ---------- */
  document.addEventListener("pointerdown", e => {
    if (e.pointerType === "mouse" || calm()) return; const b = e.target.closest && e.target.closest("#front .btn, #front .go, #front .cgo, .dock button"); if (!b) return;
    const r = b.getBoundingClientRect(), s = Math.max(r.width, r.height) * 2, i = document.createElement("i"); i.className = "u27-rip";
    i.style.cssText = `width:${s}px;height:${s}px;left:${e.clientX - r.left - s / 2}px;top:${e.clientY - r.top - s / 2}px`;
    if (getComputedStyle(b).position === "static") b.style.position = "relative"; if (getComputedStyle(b).overflow === "visible") b.style.overflow = "hidden";
    b.appendChild(i); setTimeout(() => i.remove(), 600);
  }, { passive: true });

  /* ---------- One observer, batched to a frame ---------- */
  let q = false, added = [];
  function tick() { q = false; const a = added; added = []; lists(a); blurFade(); shimmer(); loaders(); hint(); }
  function boot() {
    new MutationObserver(ms => { ms.forEach(m => m.addedNodes.forEach(n => added.push(n))); if (!q) { q = true; requestAnimationFrame(tick); } })
      .observe(document.body, { childList: true, subtree: true });
    tick();
  }
  document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", boot) : boot();
})();
