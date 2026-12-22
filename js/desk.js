/* desk.js: what a game needs around the match when it is played on a computer or a Steam Deck. Presentation only: nothing here writes to a match or to the league.
   DK.options   one options screen: display, sound, controls, mods (desktop app), about
   DK.pad       controller: the d-pad and left stick move the focus to the nearest thing in that direction, A presses, B goes back, bumpers change page
   DK.net       says when the league server cannot be reached, and when it is back
   DK.perf      frame times and slow presses, kept on this device; F3 shows them live, "Copy report" puts them in a bug report
   DK.kits      "Clear kits": when two shirts are close in lightness, the away side changes, so the teams can be told apart without colour
   Every feature works in a browser too; window.__fmlApp (steam/preload.js) adds fullscreen, quit, Steam and the Mods folder.
   Read before writing: tinykeys, joypad.js, stats-gl, web-vitals (MIT / Apache-2.0). Nothing copied. */
(() => {
  "use strict";
  const H = document.documentElement, B = document.body, A0 = window.__fmlApp || null, $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const D = A0 && { state: Object.assign({}, A0.start), fullscreen: A0.fullscreen, zoom: A0.zoom, quit: A0.quit, copy: A0.copy, achieve: A0.achieve, keyboard: A0.keyboard, on: A0.on };
  const get = (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } }, set = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };
  const esc = v => String(v == null ? "" : v).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const front = () => document.getElementById("front"), inMatch = () => B.classList.contains("inmatch"), snd = n => { try { window.MO && MO.sound(n); } catch (e) {} };
  const vis = el => { if (!el || el.disabled || el.closest("[hidden],[inert]")) return false; const r = el.getBoundingClientRect(); if (r.width < 4 || r.height < 4) return false; const c = getComputedStyle(el); return c.visibility !== "hidden" && c.pointerEvents !== "none"; };

  /* ---------- a short line at the bottom of the screen ---------- */
  let sayT = 0; function say(t, tone) { let el = $("#dksay"); if (!el) { el = document.createElement("div"); el.id = "dksay"; el.setAttribute("role", "status"); B.appendChild(el); } el.textContent = t; el.dataset.tone = tone || ""; el.classList.add("on"); clearTimeout(sayT); if (tone !== "hold") sayT = setTimeout(() => el.classList.remove("on"), 2600); }
  const unsay = () => { const el = $("#dksay"); if (el) el.classList.remove("on"); };

  /* ---------- fullscreen ---------- */
  const isFull = () => D ? !!D.state.fullscreen : !!document.fullscreenElement;
  async function full(v) { v = v == null ? !isFull() : v; try { if (D) D.state.fullscreen = await D.fullscreen(v); else if (v) await H.requestFullscreen(); else await document.exitFullscreen(); } catch (e) { say("Full screen is not available here"); } if (opt) draw(); }

  /* ---------- clear kits ---------- */
  const lum = c => { const m = /^#?([0-9a-f]{6})$/i.exec(c || ""); if (!m) return null; const v = parseInt(m[1], 16), f = x => { x /= 255; return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }, y = .2126 * f(v >> 16) + .7152 * f(v >> 8 & 255) + .0722 * f(v & 255); return y > .008856 ? 116 * Math.cbrt(y) - 16 : 903.3 * y; };   // lightness 0-100, the part of a colour every kind of colour vision keeps
  function kits(a, b) { if (get("fml-clearkits", "0") !== "1" || !a || !b) return b; const la = lum(a.c1), lb = lum(b.c1); if (la == null || lb == null || Math.abs(la - lb) >= 40) return b;
    const light = la < 55; return Object.assign({}, b, light ? { c1: "#f4f6f8", c2: "#14181c", num: "c2" } : { c1: "#14181c", c2: "#f4f6f8", num: "c2" }); }
  function hookKits() { const f = window.__fm; if (!f || !f.setLook || f.setLook.dk) return; const o = f.setLook, w = (a, b, ...r) => o(a, kits(a, b), ...r); w.dk = 1; try { f.setLook = w; } catch (e) {} } hookKits();

  /* ---------- calm motion: the same as the system setting, from inside the game (the switch itself is read first thing in index.html) ---------- */
  const calmOn = () => get("fml-calm", "0") === "1";

  /* ---------- the league server: two failed calls in a row say so, the next good one takes it back ---------- */
  const net = { fails: 0, down: false, lastOk: 0 }, host = () => { try { return new URL(window.FML_CONFIG.url).host; } catch (e) { return ""; } };
  function netBad() { if (++net.fails >= 2 && !net.down) { net.down = true; H.classList.add("dk-off"); say("Connection lost. Reconnecting…", "hold"); } }
  function netOk() { net.fails = 0; net.lastOk = Date.now(); if (net.down) { net.down = false; H.classList.remove("dk-off"); say("Back online", "ok"); snd("ok"); } }
  if (window.fetch && !window.fetch.dk) { const f0 = window.fetch.bind(window), w = (...a) => { const p = f0(...a); let u = ""; try { u = typeof a[0] === "string" ? a[0] : a[0].url || String(a[0]); } catch (e) {}
      const h = host(); if (h && u.includes(h)) p.then(r => r.status >= 502 && r.status <= 504 ? netBad() : netOk(), e => { if (!e || e.name !== "AbortError") netBad(); }); return p; }; w.dk = 1; window.fetch = w; }
  addEventListener("offline", () => { net.fails = 2; netBad(); });

  /* ---------- how the game runs on this machine ---------- */
  const PF = { fr: new Float32Array(600), n: 0, long: [], press: [], hud: null, on: false };
  try { new PerformanceObserver(l => { for (const e of l.getEntries()) { const s = (e.scripts || []).slice().sort((a, b) => b.duration - a.duration)[0]; PF.long.push({ ms: Math.round(e.duration), at: Math.round(e.startTime), scr: scr(), by: s ? (s.sourceFunctionName || s.invoker || "").slice(0, 60) : "" }); if (PF.long.length > 60) PF.long.sort((a, b) => b.ms - a.ms).length = 40; } }).observe({ type: "long-animation-frame", buffered: true }); } catch (e) {}
  try { new PerformanceObserver(l => { for (const e of l.getEntries()) if (e.interactionId) { PF.press.push({ ms: e.duration, scr: scr(), on: e.target ? (e.target.dataset && e.target.dataset.o || e.target.tagName) : "" }); if (PF.press.length > 400) PF.press.splice(0, 100); } }).observe({ type: "event", durationThreshold: 16, buffered: true }); } catch (e) {}
  function scr() { return inMatch() ? "match" : front() ? front().dataset.scr || "start" : "start"; }
  const pct = (a, p) => a.length ? a.slice().sort((x, y) => x - y)[Math.min(a.length - 1, Math.floor(a.length * p))] : 0;
  const frames = () => Array.from(PF.fr.subarray(0, Math.min(PF.n, 600)));
  let last = 0; function tick(t) { if (!PF.on) return; if (last) PF.fr[PF.n++ % 600] = t - last; last = t; if (PF.hud && PF.n % 15 === 0) { const f = frames().slice(), m = pct(f, .5); PF.hud.textContent = `${m ? Math.round(1000 / m) : 0} fps · slowest 1% ${pct(f, .99).toFixed(0)} ms · press ${pct(PF.press.map(x => x.ms), .75)} ms`; } requestAnimationFrame(tick); }
  function hud(v) { PF.on = v == null ? !PF.on : v; if (PF.on) { if (!PF.hud) { PF.hud = document.createElement("div"); PF.hud.id = "dkhud"; PF.hud.setAttribute("aria-hidden", "true"); B.appendChild(PF.hud); } PF.hud.hidden = false; PF.n = 0; last = 0; requestAnimationFrame(tick); } else if (PF.hud) PF.hud.hidden = true; }
  const errs = []; addEventListener("error", e => { if (e.message) errs.push(new Date().toISOString().slice(11, 19) + " " + e.message + " " + String(e.filename || "").split("/").pop() + ":" + e.lineno); if (errs.length > 20) errs.shift(); }); addEventListener("unhandledrejection", e => { const r = e.reason; errs.push(new Date().toISOString().slice(11, 19) + " " + (r && r.message || r)); if (errs.length > 20) errs.shift(); });
  function report() { const b = window.FML_BUILD || {}; return ["Game " + (b.version || "web") + " · rules " + (b.rules || "?") + " · " + (D ? D.state.platform + (D.state.steam ? " · Steam" : "") : "browser"), navigator.userAgent, `Window ${innerWidth}×${innerHeight} at ${devicePixelRatio}x · ${navigator.hardwareConcurrency || "?"} cores · screen "${scr()}"`,
      `Press to response, 75%: ${pct(PF.press.map(x => x.ms), .75)} ms (${PF.press.length} presses)`, "Slowest frames: " + (PF.long.slice().sort((x, y) => y.ms - x.ms).slice(0, 6).map(x => `${x.ms} ms ${x.scr}${x.by ? " " + x.by : ""}`).join("; ") || "none over 50 ms"), "League server: " + (net.down ? "not reachable" : net.lastOk ? "last answer " + Math.round((Date.now() - net.lastOk) / 1000) + " s ago" : "not used yet"), "Errors: " + (errs.join(" | ") || "none")].join("\n"); }

  /* ---------- options ---------- */
  let opt = null, tab = "display", back = null;
  const TABS = [["display", "Display"], ["sound", "Sound"], ["match", "Match"], ["controls", "Controls"]].concat([["mods", "Mods"], ["about", "About"]]);
  const seg = (k, cur, L) => `<div class="dkseg" role="radiogroup">${L.map(([v, t]) => `<button role="radio" aria-checked="${String(cur) === String(v)}" data-dk="${k}" data-v="${v}">${t}</button>`).join("")}</div>`;
  const row = (t, help, c) => `<div class="dkrow"><div><b>${t}</b>${help ? `<p>${help}</p>` : ""}</div>${c}</div>`, onoff = (k, v) => seg(k, v ? 1 : 0, [[1, "On"], [0, "Off"]]);
  const range = (k, v, label) => `<label class="dkrange"><input type="range" min="0" max="100" step="5" value="${v}" data-dk="${k}" aria-label="${label}"><output>${v}</output></label>`;
  const KEYS = [["Ctrl K", "Go to any screen or player"], ["Tab and arrows", "Move around a page"], ["Enter", "Press"], ["Esc", "Back, or options"], ["Space", "Pause a match"], ["1 2 3", "Match speed"], ["R", "Replay the last chance"], ["F11", "Full screen"], ["F3", "Frame rate"]];
  const PADS = [["A", "Press"], ["B", "Back"], ["X", "Go to… (match: replay)"], ["Y", "Continue (match: pause)"], ["LB RB", "Previous and next section"], ["LT RT", "Previous and next tab (match: speed)"], ["Left stick, d-pad", "Move"], ["Right stick", "Scroll"], ["Menu", "Options"], ["View", "Inbox"]];
  function body() {
    if (tab === "display") return row("Full screen", "", onoff("full", isFull())) + (D ? row("Interface size", "Bigger text and buttons on a TV or a Steam Deck.", seg("zoom", D.state.zoom || 1, [[.85, "85%"], [1, "100%"], [1.15, "115%"], [1.3, "130%"]])) : "") + row("Colours", "", seg("theme", get("fm-theme", "blue") === "light" ? "light" : "blue", [["blue", "Dark"], ["light", "Light"]])) + row("Calm motion", "Pages change at once, without slides or sweeps.", onoff("calm", calmOn())) + row("Stadium detail", "Lower it if matches stutter.", seg("st3q", get("fm-st3q", "high"), [["low", "Low"], ["med", "Medium"], ["high", "High"]]));
    if (tab === "sound") return row("Match volume", "Crowd, whistle and ball.", range("vol", Math.round(100 * parseFloat(get("fml-vol", ".7")) || 0), "Match volume")) + row("Interface sounds", "Clicks, page turns and notices.", onoff("uisnd", get("fml-uisnd", "1") !== "0"));
    if (tab === "match") return row("Zoom on big chances", "Push moves in slowly, Soft moves less, Cut jumps straight in.", seg("zoomstyle", get("fm-zoomstyle", "push"), [["push", "Push"], ["soft", "Soft"], ["cut", "Cut"]])) + row("Clear kits", "Gives the away side a light or dark shirt when the two are hard to tell apart. Helps with colour blindness.", onoff("clearkits", get("fml-clearkits", "0") === "1"));
    if (tab === "controls") return `<div class="dkkeys"><section><h3>Controller</h3><dl>${PADS.map(([k, t]) => `<div><dt><kbd>${k}</kbd></dt><dd>${t}</dd></div>`).join("")}</dl></section><section><h3>Keyboard</h3><dl>${KEYS.map(([k, t]) => `<div><dt><kbd>${k}</kbd></dt><dd>${t}</dd></div>`).join("")}</dl></section></div>` + row("Controller vibration", "On goals and big chances.", onoff("rumble", get("fml-rumble", "1") === "1"));
    if (tab === "mods") return window.FMods ? FMods.options() : "";   // the shelf itself is js/mods.js
    const b = window.FML_BUILD || {}; return row("Version", esc((b.version || "Web") + (b.rules ? " · rules " + b.rules : "")), "") + row("Report a problem", "Copies the version, the slowest moments and recent errors. No names or messages.", '<button class="dkb" data-dk="copy">Copy report</button>') + row("Credits and licences", "The open-source work inside the game.", '<button class="dkb" data-dk="credits">Show</button>') + (D ? row("Leave the game", "", '<button class="dkb" data-dk="quit">Quit to desktop</button>') : ""); }
  function draw(focus) { if (!opt) return; const a = document.activeElement, key = a && opt.contains(a) && a.dataset.dk ? [a.dataset.dk, a.dataset.v] : null;
    opt.innerHTML = `<div class="dkbox"><header><h2>Options</h2><button class="dkx" data-dk="close" aria-label="Close options">Close</button></header><nav role="tablist" aria-label="Options">${TABS.map(([k, t]) => `<button role="tab" aria-selected="${k === tab}" data-dk="tab" data-v="${k}">${t}</button>`).join("")}</nav><div class="dkbody" role="tabpanel">${body()}</div></div>`;
    const f = key && $$("[data-dk]", opt).find(x => x.dataset.dk === key[0] && (x.dataset.v || "") === (key[1] || "")) || focus && $('[role=tab][aria-selected=true]', opt); if (f) f.focus({ preventScroll: true }); }
  let wasPaused = null;
  function options(t) { if (opt) return close(); if (t) tab = t; back = document.activeElement; opt = document.createElement("div"); opt.id = "dkopt"; opt.setAttribute("role", "dialog"); opt.setAttribute("aria-modal", "true"); opt.setAttribute("aria-label", "Options"); B.appendChild(opt); draw(true); snd("open"); requestAnimationFrame(() => opt && opt.classList.add("on")); }
  function close() { if (!opt) return; const el = opt; opt = null; el.classList.remove("on"); el.inert = true; snd("close"); setTimeout(() => el.remove(), 170); const t = back && back.isConnected && back !== B ? back : $$('#front [data-o=wsset0], #dkgear').find(vis); if (t) t.focus({ preventScroll: true }); }
  async function act(k, v) {
    if (k === "tab") { tab = v; draw(true); snd("tab"); return; } if (k === "close") return close(); if (k === "full") return full(v === "1"); if (k === "quit") return D.quit();
    if (k === "zoom") { D.state.zoom = await D.zoom(+v); return draw(); } if (k === "calm") { set("fml-calm", v); H.classList.toggle("calm", v === "1"); window.fmlCalm && window.fmlCalm(v === "1"); return draw(); }
    if (k === "theme") { if (get("fm-theme", "blue") !== v) { const f = front(), t = f && f.classList.contains("fm") && document.createElement("button"); if (t) { t.dataset.o = "theme"; t.hidden = true; f.appendChild(t); t.click(); t.remove(); } else set("fm-theme", v); } return draw(); }
    if (k === "st3q") { set("fm-st3q", v); say("Used from the next match"); return draw(); } if (k === "uisnd") { set("fml-uisnd", v); $$("[data-kf=uisnd]").forEach(b => b.setAttribute("aria-pressed", v === "1")); snd("ok"); return draw(); }
    if (k === "zoomstyle") { set("fm-zoomstyle", v); try { const z = window.__fm && window.__fm.cz; if (z && z.setStyle) z.setStyle(v); } catch (e) {} return draw(); }
    if (k === "clearkits" || k === "rumble") { set("fml-" + k, v); if (k === "clearkits") say("Used from the next match"); else rumble(.6, 180); return draw(); }
    if (k === "copy") { const t = report(); try { if (D) await D.copy(t); else await navigator.clipboard.writeText(t); say("Report copied", "ok"); } catch (e) { say("The report could not be copied"); } return; }
    if (k === "credits") { try { const t = await (await fetch("licences.txt")).text(); $(".dkbody", opt).innerHTML = '<pre class="dkpre" tabindex="0"></pre>'; $(".dkpre", opt).textContent = t; } catch (e) { say("The licences file is missing"); } return; }
    if (k === "shelf") { close(); return FMods.open(); } }
  addEventListener("click", e => { if (!opt) return; const b = e.target.closest && e.target.closest("#dkopt [data-dk]"); if (b && b.tagName !== "INPUT") { e.stopPropagation(); act(b.dataset.dk, b.dataset.v); } else if (e.target === opt) close(); }, true);
  addEventListener("input", e => { const i = e.target; if (!opt || !i.dataset || i.dataset.dk !== "vol") return; i.nextElementSibling.textContent = i.value; const s = document.getElementById("bcvol"); if (s) { s.value = i.value; s.dispatchEvent(new Event("input")); } set("fml-vol", String(i.value / 100)); });
  // the gear in the top bar opens this screen (index.html, "wsset0"); on the start screen, before there is a bar, a small button does
  function cog() { const f = front(), have = $("#dkgear"), want = f && !f.classList.contains("fm") && !inMatch() && vis(f); if (!want) { if (have) have.hidden = true; return; } if (have) { have.hidden = false; return; } const b = document.createElement("button"); b.id = "dkgear"; b.type = "button"; b.className = "dkb"; b.textContent = "Options"; b.onclick = () => options(); B.appendChild(b); }
  let cr = 0; new MutationObserver(() => { if (!cr) cr = requestAnimationFrame(() => { cr = 0; cog(); }); }).observe(B, { childList: true, subtree: true, attributes: true, attributeFilter: ["class"] }); cog();

  /* ---------- going back: the top layer closes first, then the page before ---------- */
  const LAYER = '#dkopt, .u27-cmd:not([hidden]), [role=dialog]:not(#front):not([hidden]), dialog[open]';
  const layer = () => $$(LAYER).filter(vis).pop() || null, shut = l => $$("button", l).find(b => vis(b) && (/^(close|cancel|not now|skip|dismiss|back|done|×|✕)$/i.test((b.getAttribute("aria-label") || b.textContent).trim()) || /^close/i.test(b.getAttribute("aria-label") || "")));
  function goBack() { if (opt) return close(); const l = layer(); if (l) { if (l.matches(".u27-cmd")) { ui27Palette.close(); return; } const b = shut(l); if (b) return b.click(); key("Escape"); return; } const b = $$('#front [data-o="wsback"]').find(vis); if (b && !inMatch()) press(b); else options(); }
  function key(k) { (document.activeElement || B).dispatchEvent(new KeyboardEvent("keydown", { key: k, code: k, bubbles: true, cancelable: true })); }
  addEventListener("keydown", e => { if (e.key === "F11" || (e.key === "Enter" && e.altKey)) { if (D || e.altKey) { e.preventDefault(); full(); } return; } if (e.key === "F3") { e.preventDefault(); hud(); return; }
    if (opt) { if (e.key === "Escape") { e.preventDefault(); e.stopImmediatePropagation(); close(); } else if (e.key === "Tab") { const L = $$("button, input, [tabindex='0']", opt).filter(vis), i = L.indexOf(document.activeElement); if (e.shiftKey ? i <= 0 : i === L.length - 1) { e.preventDefault(); L[e.shiftKey ? L.length - 1 : 0].focus(); } }
      else if (/^Arrow(Left|Right)$/.test(e.key) && document.activeElement.matches("[role=tab], [role=radio]")) { const L = [...document.activeElement.parentNode.children], n = L[(L.indexOf(document.activeElement) + (e.key === "ArrowRight" ? 1 : -1) + L.length) % L.length]; e.preventDefault(); n.focus(); n.click(); } if (e.key === " " || /^[123snrSNR/]$/.test(e.key)) e.stopPropagation(); return; }
    if (e.key === "Escape" && D && e.isTrusted && !layer() && !/^(INPUT|TEXTAREA|SELECT)$/.test((e.target || {}).tagName || "")) { e.preventDefault(); options(); } }, true);

  /* ---------- controller ---------- */
  const SEL = 'button, a[href], input:not([type=hidden]), select, textarea, summary, [data-o], [role=button], [tabindex="0"]', DEAD = .55;
  const pad = { on: false, prev: [], dir: "", next: 0, bar: null, kind: "xbox", taps: 0 };
  function pool() { const l = layer(), root = l || (inMatch() ? B : front() && front().classList.contains("fm") || front() ? front() || B : B); return $$(SEL, root).filter(el => vis(el) && !(el.parentElement && el.parentElement.closest("button")) && onTop(el)); }
  function onTop(el) { const r = el.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight) return !!el.closest("#front, #dkopt, [role=dialog]"); const t = document.elementFromPoint(Math.max(1, Math.min(innerWidth - 2, r.left + r.width / 2)), Math.max(1, Math.min(innerHeight - 2, r.top + r.height / 2))); return !t || el === t || el.contains(t) || t.contains(el) || !!(t.closest && t.closest("#moring, #dkpad, #dkhud")); }
  // the nearest thing that way: distance along the push, plus a heavier price for being off to the side, and none for things that overlap the lane
  function near(from, L, dir) { const a = from.getBoundingClientRect(), hz = dir === "left" || dir === "right", s = dir === "right" || dir === "down" ? 1 : -1; let best = null, bv = 1e9;
    for (const el of L) { if (el === from || el.contains(from) || from.contains(el)) continue; const b = el.getBoundingClientRect(), edge = hz ? (s > 0 ? b.left - a.right : a.left - b.right) : (s > 0 ? b.top - a.bottom : a.top - b.bottom), mid = hz ? s * ((b.left + b.right) / 2 - (a.left + a.right) / 2) : s * ((b.top + b.bottom) / 2 - (a.top + a.bottom) / 2);
      if (mid <= 2 || edge < -Math.min(hz ? a.width : a.height, hz ? b.width : b.height) * .6) continue; const lo = hz ? Math.max(a.top, b.top) : Math.max(a.left, b.left), hi = hz ? Math.min(a.bottom, b.bottom) : Math.min(a.right, b.right), side = hi > lo ? 0 : lo - hi, off = Math.abs(hz ? (b.top + b.bottom - a.top - a.bottom) / 2 : (b.left + b.right - a.left - a.right) / 2), v = Math.max(0, edge) + side * 2.6 + off * .18; if (v < bv) { bv = v; best = el; } } return best; }
  let cur = null;
  function focus(el) { cur = el; if (!el.hasAttribute("tabindex") && !el.matches("button, a, input, select, textarea, summary")) el.tabIndex = -1; H.classList.add("mo-keys", "dk-pad"); el.focus({ preventScroll: true }); const r = el.getBoundingClientRect(); if (r.top < 90 || r.bottom > innerHeight - 70) el.scrollIntoView({ block: "center", behavior: calmOn() ? "auto" : "smooth" }); mark(el); }
  function mark() { $$(".dkcur").forEach(x => x.classList.remove("dkcur")); if (cur) cur.classList.add("dkcur"); }
  function move(dir) { const L = pool(); if (!L.length) return null; let f = cur && cur.isConnected && vis(cur) && L.includes(cur) ? cur : L.includes(document.activeElement) ? document.activeElement : null;
    if (f && f.matches("input[type=range]") && (dir === "left" || dir === "right")) { f.value = +f.value + (dir === "right" ? +f.step || 1 : -(+f.step || 1)); f.dispatchEvent(new Event("input", { bubbles: true })); return f; }
    if (!f) { f = L.find(x => x.matches(".fmgo, .go, [aria-selected=true]")) || L.find(x => x.getBoundingClientRect().top > 60) || L[0]; focus(f); snd("hover"); return f; } const n = near(f, L, dir); if (n) { focus(n); snd("hover"); } return n; }
  function press(el) { const r = el.getBoundingClientRect(), o = { bubbles: true, cancelable: true, view: window, clientX: r.left + r.width / 2, clientY: r.top + r.height / 2 }; const was = window.moLive; window.moLive = true; try { el.dispatchEvent(new PointerEvent("pointerdown", o)); el.dispatchEvent(new PointerEvent("pointerup", o)); el.click(); } finally { window.moLive = was; } }   // moLive: the page change runs as it does for a mouse
  function step(sel, d) { const L = $$(sel).filter(vis); if (L.length < 2) return; const i = Math.max(0, L.findIndex(b => b.matches(".on, [aria-current=page], [aria-current=true], [aria-selected=true]"))), n = L[(i + d + L.length) % L.length]; press(n); cur = null; }
  const go = o => { const b = $$(`#front [data-o="${o}"]`).find(vis); if (b) press(b); };
  function button(i) { pad.taps++; const M = inMatch() && !layer(), F = window.__fm;
    if (i === 0) { if (cur && cur.isConnected && vis(cur)) { const el = cur; if (el.matches("input:not([type=range]), textarea")) { el.focus(); if (D) D.keyboard(el.getBoundingClientRect().toJSON()); } else press(el); } else move("down"); }
    else if (i === 1) goBack(); else if (i === 9) options(); else if (i === 8) { if (!M) go("inbox"); }
    else if (i === 2) { if (M) key("r"); else if (window.ui27Palette && !opt) ui27Palette.open(); }
    else if (i === 3) { if (M && F) F.setPaused(!F.paused); else { const b = $$("#front .fmgo, #front .go").find(vis); if (b) press(b); } }
    else if (i === 4 || i === 5) { const d = i === 5 ? 1 : -1; if (opt) { const k = TABS.findIndex(t => t[0] === tab); act("tab", TABS[(k + d + TABS.length) % TABS.length][0]); } else if (!M && !layer()) step("#front .wstop .wssec button, #front .fmtop nav button", d); }
    else if (i === 6 || i === 7) { const d = i === 7 ? 1 : -1; if (M && F) { const S = [1, 8, 64], k = S.reduce((a, s, j) => Math.abs(s - F.speed) < Math.abs(S[a] - F.speed) ? j : a, 0), n = S[Math.max(0, Math.min(2, k + d))]; F.setSpeed(n); say(["Normal speed", "Fast", "Fastest"][S.indexOf(n)]); } else if (!opt && !layer()) step("#front .fmsub button, #front .mntabs button, #front .fpsubs button", d); }
    else if (i >= 12 && i <= 15) move(["up", "down", "left", "right"][i - 12]); }
  function rumble(s, ms) { if (get("fml-rumble", "1") !== "1" || !pad.on) return; try { for (const g of navigator.getGamepads()) if (g && g.vibrationActuator) g.vibrationActuator.playEffect("dual-rumble", { duration: ms, strongMagnitude: s, weakMagnitude: s * .6 }); } catch (e) {} }
  let felt = { goal: false, zoom: false }; function feel() { const z = inMatch() && window.__fm && window.__fm.cz; if (!z) { felt.goal = felt.zoom = false; return; } const g = !!z.moment, V = z.V, c = !!(V && V.z > 1.3) && !z.replaying; if (g && !felt.goal) rumble(1, 550); else if (c && !felt.zoom && !g) rumble(.35, 160); felt.goal = g; felt.zoom = c; }   // what is on screen, not what the engine knows, so a goal is never given away
  function bar() { if (!pad.bar) { pad.bar = document.createElement("div"); pad.bar.id = "dkpad"; pad.bar.setAttribute("aria-hidden", "true"); B.appendChild(pad.bar); } const G = pad.kind === "ps" ? { A: "✕", B: "○", X: "□", Y: "△", M: "Options", LB: "L1", RB: "R1" } : { A: "A", B: "B", X: "X", Y: "Y", M: "Menu", LB: "LB", RB: "RB" };
    const L = opt || layer() ? [["A", "Select"], ["B", "Close"]] : inMatch() ? [["Y", "Pause"], ["X", "Replay"], ["M", "Options"]] : [["A", "Select"], ["B", "Back"], ["LB", ""], ["RB", "Section"], ["X", "Go to"], ["Y", "Continue"], ["M", "Options"]], h = L.map(([k, t]) => `<span><kbd data-k="${k}">${G[k]}</kbd>${t}</span>`).join(""); if (pad.bar.innerHTML !== h) pad.bar.innerHTML = h; }
  function read(now) { const g = [...navigator.getGamepads()].find(x => x && x.connected && x.buttons.length > 9); if (!g) { off(); return; } if (!document.hasFocus()) return void requestAnimationFrame(read);
    feel(); const b = g.buttons.map(x => x.pressed || x.value > .5); b.forEach((v, i) => { if (v && !pad.prev[i]) { live(); if (i < 12 || i > 15) button(i); } }); pad.prev = b;
    const x = g.axes[0] || 0, y = g.axes[1] || 0, dir = b[12] ? "up" : b[13] ? "down" : b[14] ? "left" : b[15] ? "right" : Math.max(Math.abs(x), Math.abs(y)) < DEAD ? "" : Math.abs(x) > Math.abs(y) ? (x > 0 ? "right" : "left") : y > 0 ? "down" : "up";
    if (dir !== pad.dir) { pad.dir = dir; pad.next = now + 380; if (dir) { live(); move(dir); } } else if (dir && now > pad.next) { pad.next = now + 95; move(dir); }
    const sy = g.axes[3] || 0; if (Math.abs(sy) > .2) { live(); const l = opt ? $(".dkbody", opt) : layer() || front(); if (l) l.scrollTop += sy * Math.abs(sy) * 26; } if (H.classList.contains("dk-pad")) bar(); requestAnimationFrame(read); }
  function live() { if (!H.classList.contains("dk-pad")) { H.classList.add("dk-pad"); bar(); } }
  function off() { if (pad.on) { pad.on = false; H.classList.remove("dk-pad"); say("Controller disconnected"); if (inMatch() && window.__fm && !window.__fm.paused && !(window.Online && Online.on)) window.__fm.setPaused(true); } }
  addEventListener("gamepadconnected", e => { pad.kind = /054c|playstation|dualsense|dualshock/i.test(e.gamepad.id) ? "ps" : "xbox"; if (pad.on) return; pad.on = true; pad.prev = e.gamepad.buttons.map(() => true); live(); requestAnimationFrame(read); });
  for (const t of ["mousemove", "pointerdown"]) addEventListener(t, e => { if (e.isTrusted && (t === "pointerdown" || Math.abs(e.movementX) + Math.abs(e.movementY) > 2) && H.classList.contains("dk-pad")) { H.classList.remove("dk-pad"); cur = null; mark(); } }, { passive: true, capture: true });

  /* ---------- the desktop app: Steam achievements from the club's own milestones, and a build that is too old to play ---------- */
  const ACH = [/^win1$/, /^win3$/, /^win5$/, /^cs1$/, /^cs3$/, /^title/, /^promo/, /^cup\d/, /^cupsf$/, /^rec/, /^deal1$/, /^acad3$/, /^acad5$/, /^yprom$/, /^wk_debut$/, /^wk_goal$/, /^wk_10$/, /^wk_break$/], ANAME = ["FIRST_WIN", "THREE_WINS", "FIVE_WINS", "CLEAN_SHEET", "THREE_CLEAN_SHEETS", "CHAMPIONS", "PROMOTED", "CUP_WINNERS", "CUP_SEMI", "RECORD_SIGNING", "FIRST_DEAL", "ACADEMY_3", "ACADEMY_5", "ACADEMY_GRADUATE", "WONDERKID_DEBUT", "WONDERKID_GOAL", "WONDERKID_TEN", "WONDERKID_BREAKTHROUGH"];
  const achOf = k => { const i = ACH.findIndex(r => r.test(k)); return i < 0 ? null : ANAME[i]; }, sent = new Set();
  function achieve() { if (!D || !D.state.steam || document.hidden || inMatch()) return; try { const G = window.FMMk && FMMk.debug, c = G ? G.club() : -1, L = c >= 0 ? G.achievements(c) : []; for (const a of L) { const n = achOf(a.k); if (n && !sent.has(n)) { sent.add(n); D.achieve(n); } } } catch (e) {} }
  function stale(d) { if ($("#dkold")) return; const el = document.createElement("div"); el.id = "dkold"; el.setAttribute("role", "alertdialog"); el.setAttribute("aria-modal", "true"); el.setAttribute("aria-label", "Update needed"); el.innerHTML = `<div class="dkbox"><h2>An update is ready</h2><p>The league now plays by newer rules than this copy of the game (${esc(d.mine)}, the league has ${esc(d.live)}). Quit, let ${D && D.state.steam ? "Steam" : "the game"} update, then come back. Your club is safe.</p><div class="dkacts"><button class="dkb go" data-q>Quit and update</button></div></div>`; B.appendChild(el); $("[data-q]", el).onclick = () => D.quit(); $("[data-q]", el).focus(); }
  if (D) { H.classList.add("dk-app"); setInterval(achieve, 60000); D.on("fullscreen", v => { D.state.fullscreen = v; if (opt) draw(); }); D.on("stale", stale); }

  window.DK = { options, close, say, full, hud, report, pad, move, button, near, pool, kits, lum, net, achOf, ANAME, stale, rumble, goBack, get open() { return !!opt; }, get cur() { return cur; } };
})();
