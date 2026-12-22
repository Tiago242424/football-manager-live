/* gfx.js: how much 3D this computer can carry. Loaded before the game so that the stadium, the grounds, the press room and the menus ask one place.
   The player's own choice (options, Display, Stadium detail) always wins. With "Automatic" the game starts from what the graphics chip says, then listens to the
   real time between pictures during a match: first it draws fewer pixels, and if that is not enough the next match opens one step lower. It never touches the match. */
(() => {
  "use strict";
  const L = ["low", "med", "high"], get = k => { try { return localStorage.getItem(k); } catch (e) { return null; } }, set = (k, v) => { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch (e) {} };
  let chip = null;
  function probe() { if (chip) return chip; chip = { gl: false, soft: false, name: "" }; try { const c = document.createElement("canvas"), g = c.getContext("webgl2"); if (g) { const x = g.getExtension("WEBGL_debug_renderer_info"); chip.gl = true; chip.name = String(x ? g.getParameter(x.UNMASKED_RENDERER_WEBGL) : ""); chip.soft = /swiftshader|llvmpipe|software|basic render/i.test(chip.name); const l = g.getExtension("WEBGL_lose_context"); l && l.loseContext(); } } catch (e) {} return chip; }
  const choice = () => { const q = get("fm-st3q"); return L.includes(q) ? q : null; };
  function start() { const c = probe(); if (!c.gl || c.soft || Math.min(screen.width, screen.height) < 600) return "low"; if (/intel/i.test(c.name) && !/arc|iris\s*(\(tm\))?\s*xe/i.test(c.name) || /mali|adreno|powervr/i.test(c.name)) return "med"; return "high"; }
  const auto = () => { const a = get("fm-gfxauto"); return L.includes(a) ? a : start(); };
  /* the watch on a running 3D view: feed it the clock of every picture; it answers a pixel ratio when that should change. Slow means under 42 pictures a second for about two seconds, twice */
  function watch(ratio) { let last = 0, t = 0, n = 0, bad = 0, r = ratio, age = 0; return { get ratio() { return r; }, frame(now) { const d = now - last; last = now; if (choice() || d <= 0 || d > 400) return 0; age += d; if (age < 4000) return 0; t += d; if (++n < 90) return 0; const avg = t / n; t = n = 0; if (avg < 24) { bad = 0; return 0; } if (++bad < 2) return 0; bad = 0;
    if (r > .76) { r = r > 1.5 ? 1.5 : r > 1.25 ? 1.25 : r > 1 ? 1 : .75; return r; } const i = L.indexOf(auto()); if (i > 0) set("fm-gfxauto", L[i - 1]); return 0; } }; }
  window.GFX = { level: () => choice() || auto(), choice, auto, watch, get chip() { return probe(); }, choose: q => { set("fm-st3q", L.includes(q) ? q : null); if (!L.includes(q)) set("fm-gfxauto", null); } };
})();
