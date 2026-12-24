/* clubtheme.js: the club is the brand. Turns the manager's own kit colours into the few colours the menus use, corrected in OKLCH so that
   text is always readable (4.5:1 or better) whatever colours he picked. Presentation only.
     ClubTheme.apply(a, b)   set the theme from two kit colours; with no arguments it reads the signed-in club (js/frame.js) or the crest in the bar
     ClubTheme.make(a, b)    the same colours as an object, without touching the page (used by the test)
     ClubTheme.color/.ink    the accent and the text colour that goes on it;  .deep/.deepInk  the true shirt colour for large painted areas
   Colour conversions and the chroma search are ported from culori 4 (src/oklab, src/lrgb, src/clamp.js), MIT, Copyright (c) 2018 Dan Burzo.
   Two ideas come from reading other repos: contrast-driven colour (adobe/leonardo, Apache-2.0) and greys paired with an accent (radix-ui/colors, MIT). */
(() => {
  "use strict";
  // ---- culori: sRGB <-> linear <-> OKLab ----
  const toL = c => c <= .04045 ? c / 12.92 : Math.pow((c + .055) / 1.055, 2.4), toG = c => c > .0031308 ? 1.055 * Math.pow(c, 1 / 2.4) - .055 : c * 12.92;
  function hexOklch(h) { const v = parseInt(h.slice(1), 16), r = toL((v >> 16 & 255) / 255), g = toL((v >> 8 & 255) / 255), b = toL((v & 255) / 255);
    const L = Math.cbrt(.412221469470763 * r + .5363325372617348 * g + .0514459932675022 * b), M = Math.cbrt(.2119034958178252 * r + .6806995506452344 * g + .1073969535369406 * b), S = Math.cbrt(.0883024591900564 * r + .2817188391361215 * g + .6299787016738222 * b);
    const l = .210454268309314 * L + .7936177747023054 * M - .0040720430116193 * S, a = 1.9779985324311684 * L - 2.4285922420485799 * M + .450593709617411 * S, q = .0259040424655478 * L + .7827717124575296 * M - .8086757549230774 * S;
    return { l, c: Math.hypot(a, q), h: Math.atan2(q, a) }; }
  function lin({ l, c, h }) { const a = c * Math.cos(h), b = c * Math.sin(h), L = Math.pow(l + .3963377773761749 * a + .2158037573099136 * b, 3), M = Math.pow(l - .1055613458156586 * a - .0638541728258133 * b, 3), S = Math.pow(l - .0894841775298119 * a - 1.2914855480194092 * b, 3);
    return [4.0767416360759574 * L - 3.3077115392580616 * M + .2309699031821044 * S, -1.2684379732850317 * L + 2.6097573492876887 * M - .3413193760026573 * S, -.0041960761386756 * L - .7034186179359362 * M + 1.7076146940746117 * S]; }
  const inside = p => p.every(x => x >= -1e-4 && x <= 1.0001);
  function fit(q) { if (inside(lin(q))) return q; let lo = 0, hi = q.c; while (hi - lo > .0004) { const m = (lo + hi) / 2; inside(lin({ l: q.l, c: m, h: q.h })) ? lo = m : hi = m; } return { l: q.l, c: lo, h: q.h }; }   // culori clampChroma: the most chroma this lightness and hue can show
  const hex = q => "#" + lin(fit(q)).map(x => Math.round(Math.max(0, Math.min(1, toG(Math.max(0, x)))) * 255).toString(16).padStart(2, "0")).join("");
  // ---- contrast (WCAG 2) ----
  const lum = h => { const v = parseInt(h.slice(1), 16); return .2126 * toL((v >> 16 & 255) / 255) + .7152 * toL((v >> 8 & 255) / 255) + .0722 * toL((v & 255) / 255); };
  const contrast = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  // the greys of css/frame.css: floodlit concrete. RAISED is the lightest surface text sits on, so passing there passes everywhere
  const FLOOR = "#0a0e17", PANEL = "#111725", RAISED = "#212b3f", INK = "#f5f7fc", DARK = "#060911", MIN = 4.6;
  const isHex = h => /^#[0-9a-f]{6}$/i.test(h || "");
  function readable(q, on, min) { let k = { l: q.l, c: q.c, h: q.h }; for (let i = 0; i < 90 && contrast(hex(k), on) < min; i++) k.l = Math.min(.97, k.l + .008); return k; }   // lighter until it reads: hue stays the club's, chroma only gives way to the screen's limits
  function mix(a, b, t) { const A = [1, 3, 5].map(i => parseInt(a.slice(i, i + 2), 16)), B = [1, 3, 5].map(i => parseInt(b.slice(i, i + 2), 16)); return "#" + A.map((x, i) => Math.round(x * (1 - t) + B[i] * t).toString(16).padStart(2, "0")).join(""); }
  function make(a, b) {
    const none = !isHex(a); a = isHex(a) ? a.toLowerCase() : "#e6e5da"; b = isHex(b) ? b.toLowerCase() : "#f5f7fc"; const A = hexOklch(a), B = hexOklch(b), grey = q => q.c < .045 || q.l < .16;
    const main = grey(A) && !grey(B) ? B : A, other = main === A ? B : A;   // a white, black or grey first colour hands the accent to the second one
    const acc = readable(grey(main) ? { l: Math.max(.9, main.l), c: Math.min(main.c, .012), h: main.h } : { l: Math.max(.6, Math.min(.88, main.l)), c: Math.max(.09, main.c), h: main.h }, RAISED, MIN), color = hex(acc);
    let two = grey(other) ? { l: .93, c: .01, h: 1.75 } : readable({ l: Math.max(.6, Math.min(.88, other.l)), c: other.c, h: other.h }, RAISED, MIN); if (Math.abs(two.l - acc.l) < .1 && Math.hypot(two.c * Math.cos(two.h) - acc.c * Math.cos(acc.h), two.c * Math.sin(two.h) - acc.c * Math.sin(acc.h)) < .06) two = { l: .93, c: .01, h: 1.75 };
    // paint: the true shirt colour on large areas. Lifted off the floor if it is almost black; nudged until black or white text reads on it
    let D = none ? { l: .29, c: .012, h: 2.0 } : { l: Math.max(.3, A.l), c: A.c, h: A.h }, deep = hex(D), W = "#ffffff", ink = contrast(deep, W) >= MIN ? W : contrast(deep, DARK) >= MIN ? DARK : ""; for (let i = 0; !ink && i < 40; i++) { D = { l: D.l + (D.l < .62 ? -.006 : .006), c: D.c, h: D.h }; deep = hex(D); ink = contrast(deep, W) >= MIN ? W : contrast(deep, DARK) >= MIN ? DARK : ""; }
    const cInk = contrast(color, DARK) >= MIN ? hex({ l: .17, c: Math.min(.03, acc.c), h: acc.h }) : W;
    // fills are painted in the true shirt colour when that stands out from the panels; otherwise in the readable one
    const paint = contrast(deep, PANEL) >= 1.9, fill = paint ? deep : color, fillInk = paint ? (ink || W) : cInk;
    // good, careful and bad keep their distance from the club: each has a home colour and may move along its own part of the wheel (and in lightness) until it cannot be taken for the club's
    const lab = q => [q.l, q.c * Math.cos(q.h), q.c * Math.sin(q.h)], gap = (p, q) => { const x = lab(p), y = lab(q); return Math.hypot(x[0] - y[0], x[1] - y[1], x[2] - y[2]); }, rad = d => d * Math.PI / 180;
    function mean(l, c, h, from, to) { let best = null, score = -1e9; const F = hexOklch(fill); for (let dh = from; dh <= to; dh += 3) for (const dl of [0, .06, -.05, .11]) { const q = fit({ l: l + dl, c, h: rad(dh) }); if (contrast(hex(q), RAISED) < 4.5) continue; const g = Math.min(gap(q, acc), gap(q, F)), v = Math.min(g, .13) * 40 - Math.abs(dh - h) * .035 - Math.abs(dl) * 4; if (v > score) { score = v; best = q; } } return hex(best); }
    const good = mean(.75, .13, 150, 128, 172), care = mean(.80, .14, 80, 62, 106), poor = mean(.72, .15, 30, 4, 44);
    return { fill, fillInk, good, care, poor, color, ink: cInk, two: hex(two), deep, deepInk: ink || W, deep2: hex({ l: Math.max(.2, D.l - .07), c: D.c, h: D.h }), dim: mix(PANEL, color, .17), wash: mix(FLOOR, deep, .22), a, b, neutral: none }; }
  let cur = make(), last = "";
  function apply(a, b) {
    if (a === undefined) { const F = window.Frame, k = F && F.kitColours && F.kitColours(); if (k) { a = k[0]; b = k[1]; } else { const s = document.querySelector("#front .fmlogo svg"), L = s ? [...new Set([...s.querySelectorAll("[fill]")].map(n => n.getAttribute("fill")).filter(isHex))] : []; a = L[0]; b = L[1]; } }
    const key = a + "|" + b; if (key === last) return cur; last = key; cur = make(a, b); const st = document.documentElement.style, set = (k, v) => st.setProperty(k, v);
    set("--club", cur.color); set("--club-ink", cur.ink); set("--club-2", cur.two); set("--club-deep", cur.deep); set("--club-deep-2", cur.deep2); set("--club-deep-ink", cur.deepInk); set("--club-dim", cur.dim); set("--club-wash", cur.wash); set("--club-line", cur.color + "73"); set("--club-fill", cur.fill); set("--club-fill-ink", cur.fillInk); set("--good", cur.good); set("--care", cur.care); set("--poor", cur.poor); set("--mo-club", cur.deep);
    dispatchEvent(new CustomEvent("clubtheme", { detail: cur })); return cur; }
  window.ClubTheme = { apply, make, contrast, get now() { return cur; }, hexOklch, get color() { return cur.color; }, get ink() { return cur.ink; }, get two() { return cur.two; }, get deep() { return cur.deep; }, get deepInk() { return cur.deepInk; }, get dim() { return cur.dim; }, surfaces: { FLOOR, PANEL, RAISED }, inks: { INK, DARK } };
  apply(null, null);   // no club yet: chalk on concrete
})();
