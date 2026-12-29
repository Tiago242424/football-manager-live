/* WLF match day (agent/wlfmatch, 18 Dec 2026): pre-match, live overlay (scorebug, two commentators, event pop-ups, carrier label,
   bottom bar), match centre (Stats / Players / X-ray / Feed), assistant coach suggestions, half-time and full-time screens.
   Layout and behaviour follow World League Football; no WLF code, art, names or audio.
   Presentation only: it reads window.__fm.m and never touches the engine. Every input goes through __fm.cmd, the same
   deterministic input/script path as the old dock (solo: m.command; online: Online.send at a future tick), so replays and hashes are unchanged. */
(() => {
  "use strict";
  const F = () => window.__fm, $ = id => document.getElementById(id), B = document.body;
  const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const sur = n => String(n || "").replace(/^\S+\s/, ""), MIN = t => Math.max(1, Math.ceil((t || 0) / 60));
  const OL = () => window.__online || {}, ON = () => !!OL().on, AUTO = () => window.__wlfPre != null ? !!window.__wlfPre : !navigator.webdriver;
  const short = n => { const w0 = String(n || "").trim().split(/\s+/).filter(x => !/^(de|da|do|dos|das|fc|cf|sc|cd|ac|ud)$/i.test(x)), w1 = w0.filter(x => !/[.\d]/.test(x)), w = w1.length ? w1 : w0; return (w.length > 1 ? w[0][0] + w[w.length - 1].slice(0, 2) : (w[0] || "").slice(0, 3)).toUpperCase(); };
  const hsh = (...a) => { let h = 2166136261; for (const ch of a.join("|")) h = Math.imul(h ^ ch.charCodeAt(0), 16777619) >>> 0; return h; };
  const pick = (arr, ...k) => arr[hsh(...k) % arr.length];
  const VO = ["Rui", "Marta"];   // our own fictional commentary pair: play-by-play, colour

  /* the side's own club: crest and shirt as everywhere else in the game; a coloured disc with three letters when it is not a league club */
  const clubOf = t => { try { const O = window.__online, L = O && O.on && O._world().clubs, n = F().NAMES[t]; return L ? L.findIndex(c => c.name === n) : -1; } catch (e) { return -1; } }, CR = {};
  function crest(t, px) { const f = F(), i = clubOf(t), c = f.colors || {}; if (i < 0 && ON()) { const d = $(t ? "d1" : "d0"), v = d && d.querySelector("svg, img"); if (v) { const q = v.cloneNode(true); q.setAttribute("width", px); q.setAttribute("height", px); return `<i class="cr sv">${q.outerHTML}</i>`; } }   /* a club from abroad has no number of its own: its badge is the one the match was opened with */ if (i >= 0) try { const O = window.__online, C = O._world().clubs[i], sd = (O.state && O.state.seed) || 0, sp = (window.FMSoc && FMSoc.crestSpec(i)) || {}, k = i + "|" + px + "|" + sd + "|" + C.name + JSON.stringify(sp); return CR[k] || (CR[k] = `<i class="cr sv">${Badge.svg(Object.assign({ name: C.name, a: C.kit.a, b: C.kit.b, year: 1890 + (sd + i * 17) % 70, seed: sd, idx: i }, sp), px)}</i>`); } catch (e) {}
    return `<i class="cr" style="background:${t ? c.away : c.home}">${esc(short(f.NAMES[t]).slice(0, 3))}</i>`; }
  const near = (a, b) => { const v = h => [1, 3, 5].map(k => parseInt(String(h).slice(k, k + 2), 16) || 0), x = v(a), y = v(b); return Math.hypot(x[0] - y[0], x[1] - y[1], x[2] - y[2]) < 110; };
  const shirt = t => { const i = clubOf(t); if (i < 0 || !window.Kit3D || !Kit3D.ok) return ""; let k = "home"; if (t !== H()) try { const L = window.__online._world().clubs; if (near(L[clubOf(H())].kit.a, L[i].kit.a)) k = "away"; } catch (e) {} return `<span class="kt" data-kit3d="${i}" data-kind="${k}" data-w="300" data-h="320" data-view="three">${window.Kit && window.__kitLook ? (() => { try { return Kit.svg(window.__kitLook(i, k).kit, 200, "wlk" + t); } catch (e) { return ""; } })() : ""}</span>`; };
  const inkOn = h => { const v = [1, 3, 5].map(k => parseInt(String(h).slice(k, k + 2), 16) / 255 || 0).map(x => x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2] > .3 ? "#0f110d" : "#fff"; };

  /* ---------------- styles ---------------- */
  const CSS = `
  body.wlfm .dock, body.wlfm #qtac, body.wlfm #comm, body.wlfm #comm2, body.wlfm .score, body.wlfm #live, body.wlfm #advb { display: none !important; }
  body.wlfm.wlhold #comm { display: block !important; }
  body.wlpreon #bcintro, body.wlpreon #intro, body.wlpreon #st3skip, body.wlpreon .camhint { display: none !important; }
  #wlpre { z-index: 40; } #wlft { z-index: 30; }
  body.wlfm.wlfold .dock { display: flex !important; bottom: 76px !important; }
  .wl { --wb: #0f1722; --wb2: #162130; --wl: rgba(255,255,255,.09); --wi: #eef2f6; --wi2: #9aa7b5; --wa: #5fd068; --wh: var(--home, #2f7d4f); --wy: var(--away, #222); font: 500 13px/1.35 var(--wl-font, system-ui), sans-serif; color: var(--wi); font-variant-numeric: tabular-nums; }
  .wl button { font: inherit; color: inherit; cursor: pointer; } .wl small { color: var(--wi2); }
  .wlsb { position: fixed; z-index: 8; top: calc(10px + env(safe-area-inset-top, 0px)); left: calc(10px + env(safe-area-inset-left, 0px)); display: none; align-items: center; gap: 6px; pointer-events: none; }
  body.wlfm .wlsb { display: flex; }
  .wlsb .cr { width: 30px; height: 30px; border-radius: 50%; display: grid; place-items: center; font: 800 10px var(--wl-font, system-ui); border: 2px solid rgba(255,255,255,.8); box-shadow: 0 2px 8px rgba(0,0,0,.4); }
  .wlsb .tm { font: 800 19px/1 "Barlow Condensed", var(--wl-font, system-ui), system-ui; letter-spacing: .03em; color: #fff; text-shadow: 0 1px 3px rgba(0,0,0,.7); }
  .wlsb .sc { background: #0b1118; border: 2px solid rgba(255,255,255,.85); border-radius: 15px; padding: 3px 9px; font: 800 20px/1 "Barlow Condensed", system-ui; color: #fff; min-width: 46px; text-align: center; }
  .wlsb .ck { background: #fff; color: #0b1118; border-radius: 4px; padding: 4px 7px; font: 800 18px/1 "Barlow Condensed", system-ui; margin-left: 4px; min-width: 52px; text-align: center; }
  .wlsb .ck.ht { background: #0b1118; color: #fff; border: 1px solid #fff; }
  .wlbar { position: fixed; z-index: 9; left: 50%; transform: translateX(-50%); bottom: calc(10px + env(safe-area-inset-bottom, 0px)); display: none; align-items: center; gap: 6px; padding: 5px; border-radius: 22px; background: rgba(12,18,26,.78); backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px); max-width: calc(100vw - 16px); overflow-x: auto; scrollbar-width: none; box-shadow: 0 6px 22px rgba(0,0,0,.35); }
  body.wlfm .wlbar { display: flex; } .wlbar::-webkit-scrollbar { display: none; }
  .wlbar button { flex: none; height: 32px; border: 0; border-radius: 16px; background: #fff; color: #0b1118; padding: 0 12px; font: 700 12px var(--wl-font, system-ui); display: inline-flex; align-items: center; gap: 5px; white-space: nowrap; }
  .wlbar button.ic { width: 32px; padding: 0; justify-content: center; background: rgba(255,255,255,.92); }
  .wlbar button.on { background: #1c2a3a; color: #fff; outline: 2px solid #fff; } .wlbar button small { color: #5b6672; font-weight: 600; }
  .wlbar button.go { background: var(--wa); color: #08200c; } .wlbar .sp { width: 1px; height: 22px; background: rgba(255,255,255,.25); flex: none; }
  .wlbar svg { width: 16px; height: 16px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
  .wlac { position: fixed; z-index: 9; right: calc(12px + env(safe-area-inset-right, 0px)); bottom: calc(12px + env(safe-area-inset-bottom, 0px)); display: none; height: 34px; border-radius: 17px; border: 0; background: #fff; color: #0b1118; padding: 0 14px; font: 700 12px var(--wl-font, system-ui); box-shadow: 0 4px 14px rgba(0,0,0,.35); align-items: center; gap: 6px; }
  body.wlfm .wlac { display: inline-flex; } .wlac i { width: 8px; height: 8px; border-radius: 50%; background: #e0a020; display: none; } .wlac.new i { display: inline-block; }
  .wlpop { position: fixed; z-index: 12; bottom: 62px; left: 50%; transform: translateX(-50%); width: min(340px, calc(100vw - 20px)); background: #fff; color: #0b1118; border-radius: 14px; padding: 12px; box-shadow: 0 12px 34px rgba(0,0,0,.45); display: none; }
  .wlpop.on { display: block; } .wlpop h5 { margin: 8px 0 6px; font: 800 10px var(--wl-font, system-ui); letter-spacing: .08em; text-transform: uppercase; color: #5b6672; } .wlpop h5:first-child { margin-top: 0; }
  .wlpop .seg { display: grid; grid-auto-flow: column; grid-auto-columns: 1fr; gap: 4px; background: #eef1f4; border-radius: 8px; padding: 3px; }
  .wlpop .seg button { border: 0; background: none; border-radius: 6px; height: 32px; font: 700 12px var(--wl-font, system-ui); color: #0b1118; } .wlpop .seg button.on { background: #0b1118; color: #fff; }
  .wlpop .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; } .wlpop .grid button { border: 1px solid #d5dbe1; background: #fff; border-radius: 8px; min-height: 34px; font: 700 12px var(--wl-font, system-ui); color: #0b1118; padding: 4px 8px; text-align: left; }
  .wlpop .grid button:disabled { opacity: .4; } .wlpop p { margin: 4px 0; font-size: 12px; color: #3a4450; }
  .wlcm { position: fixed; z-index: 7; left: 50%; transform: translateX(-50%); bottom: 64px; width: min(460px, calc(100vw - 20px)); display: none; flex-direction: column; gap: 4px; pointer-events: none; }
  body.wlfm .wlcm { display: flex; }
  .wlcm .bb { display: grid; grid-template-columns: 26px 1fr; gap: 8px; align-items: start; background: rgba(255,255,255,.96); color: #0b1118; border-radius: 6px; padding: 6px 9px; box-shadow: 0 4px 14px rgba(0,0,0,.3); opacity: 0; transform: translateY(6px); transition: opacity .3s, transform .3s; }
  .wlcm .bb.on { opacity: 1; transform: none; } .wlcm .bb.c { background: rgba(232,236,240,.93); } .wlcm .bb.c p { font-style: italic; }
  .wlcm .bb > i svg { width: 14px; height: 14px; fill: none; stroke: #fff; stroke-width: 2; } .wlcm .bb > i { width: 26px; height: 26px; border-radius: 6px; background: #1f5fbf; color: #fff; display: grid; place-items: center; font: 800 9px var(--wl-font, system-ui); font-style: normal; } .wlcm .bb.c > i { background: #7b8794; }
  .wlcm b { display: block; font: 800 9px var(--wl-font, system-ui); letter-spacing: .08em; text-transform: uppercase; color: #5b6672; } .wlcm p { margin: 0; font: 600 12.5px/1.3 var(--wl-font, system-ui); }
  .wlev { position: fixed; z-index: 7; display: none; transform: translate(-50%, -130%); background: #fff; color: #0b1118; padding: 4px 9px; border-radius: 4px; font: 700 13px var(--wl-font, system-ui); box-shadow: 0 3px 10px rgba(0,0,0,.35); pointer-events: none; max-width: 70vw; text-align: center; }
  .wlev.on { display: block; animation: wlin .25s ease-out; } @keyframes wlin { from { opacity: 0; transform: translate(-50%, -100%); } }
  .wlnm { position: fixed; z-index: 6; display: none; transform: translate(-50%, -190%); font: 800 12px var(--wl-font, system-ui); color: #fff; text-shadow: 0 1px 3px #000, 0 0 2px #000; pointer-events: none; white-space: nowrap; }
  body.wlfm .wlnm.on { display: block; }
  .wlmc { position: fixed; z-index: 10; top: 54px; right: calc(10px + env(safe-area-inset-right, 0px)); width: min(380px, calc(100vw - 20px)); max-height: calc(100vh - 130px); display: none; flex-direction: column; background: #fff; color: #0b1118; border-radius: 10px; overflow: hidden; box-shadow: 0 14px 38px rgba(0,0,0,.45); }
  .wlmc.on { display: flex; } .wlmc .hd { display: flex; align-items: center; gap: 8px; padding: 8px 10px; background: #0f1722; color: #fff; font: 800 11px var(--wl-font, system-ui); letter-spacing: .08em; }
  .wlmc .hd span { margin-right: auto; } .wlmc .hd button { border: 0; background: rgba(255,255,255,.12); color: #fff; border-radius: 4px; padding: 4px 8px; font: 800 10px var(--wl-font, system-ui); letter-spacing: .06em; }
  .wlmc .tb { display: grid; grid-template-columns: repeat(5, 1fr); border-bottom: 1px solid #e3e7eb; } .wlmc .tb button { border: 0; background: none; height: 34px; font: 800 10.5px var(--wl-font, system-ui); letter-spacing: .07em; color: #5b6672; }
  .wlmc .tb button.on { background: #0f1722; color: #fff; } .wlmc .bd { overflow-y: auto; padding: 8px 10px 12px; flex: 1; }
  .wlmc .sub { display: grid; grid-template-columns: repeat(3, 1fr); gap: 4px; margin-bottom: 8px; } .wlmc .sub button { border: 1px solid #d5dbe1; background: #fff; border-radius: 4px; height: 26px; font: 800 10px var(--wl-font, system-ui); letter-spacing: .05em; color: #3a4450; } .wlmc .sub button.on { background: #0f1722; color: #fff; border-color: #0f1722; }
  .wlst { display: grid; grid-template-columns: 54px 1fr 54px; align-items: center; row-gap: 1px; } .wlst > b { font: 700 12.5px var(--wl-font, system-ui); } .wlst > b.r { text-align: right; }
  .wlst > span { text-align: center; font: 600 12px var(--wl-font, system-ui); color: #3a4450; padding: 5px 0 1px; } .wlst .br { grid-column: 1 / -1; display: grid; grid-template-columns: 1fr 1fr; gap: 3px; height: 3px; margin-bottom: 5px; }
  .wlst .br i { background: #e3e7eb; border-radius: 2px; position: relative; overflow: hidden; } .wlst .br i u { position: absolute; top: 0; bottom: 0; border-radius: 2px; } .wlst .br i:first-child u { right: 0; } .wlst .br i:last-child u { left: 0; }
  .wlst.dk > span { color: #c7d0da; } .wlst.dk .br i { background: rgba(255,255,255,.1); }
  .wlteams { display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; margin-bottom: 6px; font: 800 12px var(--wl-font, system-ui); } .wlteams b:last-child { text-align: right; } .wlteams small { font-weight: 700; }
  .wlpl { width: 100%; border-collapse: collapse; font-size: 12px; } .wlpl th { text-align: left; font: 800 9.5px var(--wl-font, system-ui); letter-spacing: .07em; color: #5b6672; padding: 6px 2px 3px; border-bottom: 1px solid #e3e7eb; } .wlpl td { padding: 4px 2px; border-bottom: 1px solid #f0f2f4; }
  .wlpl td.r { text-align: right; } .wlpl tr.off td { opacity: .45; } .wlpl em { font: 800 9px var(--wl-font, system-ui); font-style: normal; background: #eef1f4; border-radius: 3px; padding: 1px 4px; }
  .rt { display: inline-block; min-width: 30px; text-align: center; border-radius: 4px; font: 800 11px var(--wl-font, system-ui); padding: 2px 4px; color: #fff; background: #6b7785; } .rt.g { background: #2e9d4f; } .rt.gg { background: #1d7a3a; } .rt.o { background: #c7861d; } .rt.b { background: #b8433a; }
  .wlfd { list-style: none; margin: 0; padding: 0; } .wlfd li { display: grid; grid-template-columns: 30px 18px 1fr; gap: 6px; padding: 6px 0; border-bottom: 1px solid #f0f2f4; font-size: 12.5px; } .wlfd li b { font: 800 11px var(--wl-font, system-ui); color: #5b6672; } .wlfd li.c span { font-style: italic; color: #4b5663; } .wlfd li i { font-style: normal; text-align: center; }
  .wlx h6 { margin: 10px 0 4px; font: 800 10px var(--wl-font, system-ui); letter-spacing: .08em; text-transform: uppercase; color: #3a4450; display: flex; justify-content: space-between; align-items: center; } .wlx h6:first-child { margin-top: 0; }
  .wlx h6 .seg2 button, .wlh .seg2 button { border: 1px solid #c9d0d7; background: #fff; font: 800 9px var(--wl-font, system-ui); padding: 2px 6px; color: #3a4450; } .wlx h6 .seg2 button.on, .wlh .seg2 button.on { background: #0f1722; color: #fff; }
  .wlx svg, .wlh svg.ch { width: 100%; height: auto; display: block; }
  .wlz { display: grid; grid-template-columns: 30px repeat(3, 1fr); gap: 2px; font-size: 10.5px; } .wlz > b { font: 800 9px var(--wl-font, system-ui); color: #5b6672; text-align: center; letter-spacing: .05em; } .wlz > div { padding: 4px; border-radius: 3px; line-height: 1.35; } .wlz > em { font: 800 9px var(--wl-font, system-ui); font-style: normal; color: #5b6672; writing-mode: vertical-rl; transform: rotate(180deg); text-align: center; }
  .wlz q::before, .wlz q::after { content: none; } .wlz q { display: block; } .wlz q i { display: inline-block; width: 7px; height: 7px; border-radius: 2px; margin-right: 3px; }
  .wllanes { display: grid; grid-template-columns: 46px repeat(3, 1fr); gap: 3px; align-items: center; font: 700 11px var(--wl-font, system-ui); } .wllanes > div { border-radius: 3px; padding: 3px 5px; text-align: left; }
  .wlas { position: fixed; z-index: 11; right: calc(12px + env(safe-area-inset-right, 0px)); bottom: 56px; width: min(320px, calc(100vw - 24px)); background: #fff; color: #0b1118; border-radius: 10px; box-shadow: 0 14px 34px rgba(0,0,0,.45); display: none; overflow: hidden; }
  .wlas.on { display: block; animation: wlin2 .25s ease-out; } @keyframes wlin2 { from { opacity: 0; transform: translateY(10px); } }
  .wlas header { display: flex; align-items: center; gap: 6px; background: #0f1722; color: #fff; padding: 7px 10px; font: 800 10px var(--wl-font, system-ui); letter-spacing: .08em; text-transform: uppercase; } .wlas header span { margin-right: auto; } .wlas header button { border: 0; background: none; color: #fff; font-size: 14px; }
  .wlas .in { padding: 10px 12px 12px; } .wlas .in b { display: block; font: 800 14px var(--wl-font, system-ui); margin-bottom: 3px; } .wlas .in p { margin: 0 0 10px; font-size: 12.5px; color: #3a4450; }
  .wlas .ac { display: grid; grid-template-columns: 1fr auto; gap: 6px; } .wlas .ac button { height: 32px; border-radius: 16px; border: 1px solid #d5dbe1; background: #fff; font: 800 12px var(--wl-font, system-ui); padding: 0 14px; color: #0b1118; } .wlas .ac button.ok { background: var(--wa, #5fd068); border-color: transparent; color: #08200c; }
  body.wlfm #coach.on { right: calc(12px + env(safe-area-inset-right, 0px)) !important; left: auto !important; bottom: 56px !important; top: auto !important; width: min(320px, calc(100vw - 24px)) !important; background: #fff !important; color: #0b1118 !important; border-radius: 10px !important; transform: none !important; }
  body.wlfm #coach .eyebrow { color: #5b6672 !important; } body.wlfm #coach p { color: #0b1118 !important; }
  .wlov { position: fixed; inset: 0; z-index: 14; display: none; align-items: flex-start; justify-content: center; overflow-y: auto; padding: 56px 12px 70px; background: rgba(5,9,14,.55); }
  .wlov.on { display: flex; } .wlov.solid { background: #0b1118; padding-top: 12px; }
  .wlh { width: min(1120px, 100%); background: var(--wb); border: 1px solid var(--wl); border-radius: 10px; overflow: hidden; box-shadow: 0 20px 60px rgba(0,0,0,.5); }
  .wlh .wtop { display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 10px; padding: 10px 14px; background: #121c28; border-bottom: 1px solid var(--wl); }
  .wlh .wtop .t { display: flex; align-items: center; gap: 8px; font: 800 17px var(--wl-font, system-ui); min-width: 0; } .wlh .wtop .t:last-child { justify-content: flex-end; text-align: right; } .wlh .wtop .t span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .wlh .wtop .t small { font: 700 10px var(--wl-font, system-ui); background: rgba(255,255,255,.08); padding: 2px 5px; border-radius: 3px; color: var(--wi2); }
  .wlh .wtop .s { text-align: center; font: 800 26px/1 var(--wl-font, system-ui); } .wlh .wtop .s small { display: block; font: 800 10px var(--wl-font, system-ui); margin-top: 3px; background: #fff; color: #0b1118; border-radius: 3px; padding: 2px 6px; }
  .wlh .cr { width: 26px; height: 26px; border-radius: 50%; display: inline-grid; place-items: center; font: 800 9px var(--wl-font, system-ui); flex: none; border: 1.5px solid rgba(255,255,255,.7); }
  .wlh .strip { display: flex; flex-wrap: wrap; gap: 6px; justify-content: flex-end; padding: 6px 14px; border-bottom: 1px solid var(--wl); font: 700 11px var(--wl-font, system-ui); color: var(--wi2); } .wlh .strip b { color: var(--wi); } .wlh .strip .pm { background: rgba(95,208,104,.13); color: var(--wa); border-radius: 3px; padding: 2px 6px; }
  .wlh .cols { display: grid; grid-template-columns: 1.25fr 1fr 1fr; } .wlh .col { padding: 10px 12px; border-right: 1px solid var(--wl); min-width: 0; } .wlh .col:last-child { border-right: 0; }
  .wlh h4 { margin: 0 0 8px; font: 800 10.5px var(--wl-font, system-ui); letter-spacing: .08em; text-transform: uppercase; color: var(--wi2); display: flex; justify-content: space-between; align-items: center; gap: 6px; } .wlh h4 + h4, .wlh * + h4 { margin-top: 12px; }
  .wlh .pitch { position: relative; aspect-ratio: 105 / 68; background: repeating-linear-gradient(90deg, #1f6b3a 0 9.5%, #1b6135 9.5% 19%); border-radius: 4px; overflow: hidden; }
  .wlh .pitch svg.ln { position: absolute; inset: 0; width: 100%; height: 100%; } .wlh .pitch .pp { position: absolute; transform: translate(-50%, -50%); text-align: center; font: 700 9px/1.1 var(--wl-font, system-ui); color: #fff; text-shadow: 0 1px 2px #000; white-space: nowrap; }
  .wlh .pitch .pp i { display: block; width: 14px; height: 14px; margin: 0 auto 1px; border-radius: 50%; border: 1.5px solid #fff; font: 800 7.5px/11px var(--wl-font, system-ui); font-style: normal; color: #fff; }
  .wlh .pitch .pp u { text-decoration: none; display: inline-block; font: 800 8.5px var(--wl-font, system-ui); background: #0b1118; border-radius: 2px; padding: 0 2px; margin-bottom: 1px; }
  .wlh .lg { display: flex; justify-content: space-between; font: 700 10.5px var(--wl-font, system-ui); color: var(--wi2); margin-top: 5px; }
  .wlmc .wlevh { margin: 12px 0 4px; font: 800 10px var(--wl-font, system-ui); letter-spacing: .12em; color: var(--wi2); text-transform: uppercase; } .wlmc .wlevh small { color: #0b1118; margin-left: 6px; }
  .wlmc .wltl { list-style: none; margin: 0; padding: 0; } .wlmc .wltl li { display: grid; grid-template-columns: 30px 18px 1fr auto; gap: 6px; align-items: center; padding: 5px 0; border-bottom: 1px solid var(--wl); font-size: 12px; } .wlmc .wltl li b { color: var(--wi2); font: 800 11px var(--wl-font, system-ui); } .wlmc .wltl li em { font: 800 9px var(--wl-font, system-ui); font-style: normal; color: var(--wi2); } .wlmc .wltl li.ht { display: block; text-align: center; font: 800 9px var(--wl-font, system-ui); letter-spacing: .14em; color: var(--wi2); }
  .wlmc .wlshots { width: 100%; border-collapse: collapse; font-size: 12px; } .wlmc .wlshots th { font: 800 9px var(--wl-font, system-ui); letter-spacing: .1em; color: var(--wi2); text-align: left; padding: 4px 2px; } .wlmc .wlshots td { padding: 5px 2px; border-top: 1px solid var(--wl); vertical-align: top; } .wlmc .wlshots td small { display: block; color: var(--wi2); font-size: 10.5px; } .wlmc .wlshots .r { text-align: right; white-space: nowrap; } .wlmc .wlshots .dt { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 6px; vertical-align: 1px; }
  .wlmc .wlshots tr.o-goal td { font-weight: 800; } .wlmc .wlshots tr.o-goal { background: rgba(95,208,104,.12); } .wlmc .wlshots tr.o-goal td:last-child { color: #1f8a3a; } .wlmc .wlshots tr.o-post td:last-child { color: #a86b00; }
  .wlh .tl { list-style: none; margin: 0; padding: 0; } .wlh .tl li { display: grid; grid-template-columns: 30px 18px 1fr auto; gap: 6px; align-items: center; padding: 5px 0; border-bottom: 1px solid var(--wl); font-size: 12px; } .wlh .tl li b { color: var(--wi2); font: 800 11px var(--wl-font, system-ui); } .wlh .tl li.ht { grid-template-columns: 1fr; text-align: center; font: 800 10px var(--wl-font, system-ui); letter-spacing: .08em; color: var(--wi2); }
  .wlh .tl li em { font-style: normal; font: 800 9px var(--wl-font, system-ui); color: var(--wi2); }
  .wlh .sq { display: grid; grid-template-columns: 26px 1fr 34px 46px 30px; gap: 6px; align-items: center; padding: 5px 0; border-bottom: 1px solid var(--wl); font-size: 12px; } .wlh .sq > i { width: 24px; height: 24px; border-radius: 50%; display: grid; place-items: center; font: 800 9px var(--wl-font, system-ui); font-style: normal; background: #2b3a4a; }
  .wlh .sq u { text-decoration: none; display: block; height: 4px; border-radius: 2px; background: rgba(255,255,255,.1); overflow: hidden; } .wlh .sq u s { display: block; height: 100%; background: var(--wa); }
  .wlh .foot { display: grid; grid-template-columns: 1.25fr 1fr 1fr; border-top: 1px solid var(--wl); } .wlh .foot > div { padding: 10px 12px; }
  .wlh .sum { background: rgba(255,255,255,.04); border-radius: 6px; padding: 8px 10px; font-size: 12.5px; margin-bottom: 8px; } .wlh .sum b { color: var(--wi); }
  .wlh .tones { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; } .wlh .btn { height: 36px; border-radius: 6px; border: 1px solid rgba(255,255,255,.18); background: rgba(255,255,255,.06); color: var(--wi); font: 700 12.5px var(--wl-font, system-ui); padding: 0 10px; }
  .wlh .btn.on { background: #fff; color: #0b1118; } .wlh .btn:disabled { opacity: .45; } .wlh .btn.go { background: var(--wa); color: #08200c; border-color: transparent; font-weight: 800; } .wlh .btns { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; } .wlh .btns .go { grid-column: 1 / -1; height: 42px; }
  .wlh .x { border: 0; background: rgba(255,255,255,.1); color: #fff; border-radius: 4px; padding: 4px 8px; font: 800 10px var(--wl-font, system-ui); }
  .wlh .on2 { display: grid; grid-template-columns: 28px 1fr auto auto; gap: 8px; align-items: center; padding: 5px 0; border-bottom: 1px solid var(--wl); font-size: 12px; } .wlh .on2 b { font: 800 11px var(--wl-font, system-ui); color: var(--wi2); }
  .wlh .fthd { display: flex; align-items: center; gap: 10px; padding: 10px 14px; background: #121c28; border-bottom: 1px solid var(--wl); } .wlh .fthd b { font: 800 15px var(--wl-font, system-ui); } .wlh .fthd small { display: block; } .wlh .fthd > div { margin-right: auto; }
  .wlh .fthd .btn { height: 32px; } .wlh .fthd #ftgo { all: unset; box-sizing: border-box; height: 32px; padding: 0 14px; border-radius: 6px; background: var(--wa); color: #08200c; font: 800 12.5px var(--wl-font, system-ui); cursor: pointer; display: inline-flex; align-items: center; }
  body.wlfm #ft.on { display: none !important; } body.wlfm.wlftold #ft.on { display: block !important; z-index: 16; } body.wlfm.wlftold #wlft { display: none !important; }
  .wlpre { width: min(1120px, 100%); color: var(--wi); padding: 8px 0 20px; }
  .wlpre .hdr { display: grid; grid-template-columns: 1fr 200px 1fr; align-items: end; gap: 12px; text-align: center; margin-bottom: 10px; }
  .wlpre .hdr .cr { width: 64px; height: 64px; border-radius: 50%; display: grid; place-items: center; margin: 0 auto 6px; font: 800 18px var(--wl-font, system-ui); border: 3px solid rgba(255,255,255,.8); }
  .wlpre .hdr h2 { margin: 0; font: 800 28px/1.05 "Barlow Condensed", var(--wl-font, system-ui); } .wlpre .hdr small { font: 700 11px var(--wl-font, system-ui); letter-spacing: .06em; } .wlpre .ven { font: 700 11px/1.45 var(--wl-font, system-ui); letter-spacing: .05em; text-transform: uppercase; color: var(--wi2); }
  .wlpre .mid { display: grid; grid-template-columns: 1fr 200px 1fr; gap: 12px; align-items: center; }
  .wlpre .vp { position: relative; aspect-ratio: 68 / 72; background: repeating-linear-gradient(0deg, #24323f 0 10%, #1f2b37 10% 20%); border: 1px solid rgba(255,255,255,.12); border-radius: 6px; transform: perspective(900px) rotateX(14deg); transform-origin: 50% 100%; }
  .wlpre .vp svg { position: absolute; inset: 0; width: 100%; height: 100%; } .wlpre .vp .pp { position: absolute; transform: translate(-50%, -50%); text-align: center; font: 700 9.5px/1.15 var(--wl-font, system-ui); white-space: nowrap; }
  .wlpre .vp .pp i { display: grid; place-items: center; width: 22px; height: 22px; margin: 0 auto 2px; border-radius: 50%; font: 800 10px var(--wl-font, system-ui); font-style: normal; border: 1.5px solid rgba(255,255,255,.85); } .wlpre .vp .pp em { display: inline-block; font: 800 8px var(--wl-font, system-ui); font-style: normal; background: rgba(255,255,255,.1); border-radius: 2px; padding: 0 3px; color: var(--wi2); margin-top: 1px; }
  .wlpre .vp .pp.gk em { background: #e8c547; color: #0b1118; }
  .wlpre .acts { display: grid; gap: 7px; } .wlpre .acts button { height: 30px; border-radius: 15px; border: 1.5px solid #5fd068; background: #fff; color: #0b1118; font: 800 10.5px var(--wl-font, system-ui); letter-spacing: .07em; text-transform: uppercase; display: inline-flex; align-items: center; justify-content: center; gap: 5px; }
  .wlpre .acts button.ok { background: var(--wa); border-color: var(--wa); margin-top: 8px; } .wlpre .acts i.k { width: 12px; height: 12px; border-radius: 50%; border: 1px solid #999; display: inline-block; }
  .wlpre .info { margin: 12px auto 0; max-width: 560px; background: #fff; color: #0b1118; border-radius: 8px; padding: 10px 12px; font-size: 12.5px; display: none; } .wlpre .info.on { display: block; } .wlpre .info b { font: 800 13px var(--wl-font, system-ui); }
  @media (max-width: 900px) {
    .wlh .cols, .wlh .foot { grid-template-columns: 1fr; } .wlh .col { border-right: 0; border-bottom: 1px solid var(--wl); }
    .wlpre .hdr, .wlpre .mid { grid-template-columns: 1fr 1fr; } .wlpre .hdr > div:nth-child(2) { grid-column: 1 / -1; order: -1; } .wlpre .mid .acts { grid-column: 1 / -1; order: 3; grid-template-columns: 1fr 1fr; } .wlpre .acts button.ok { margin-top: 0; }
    .wlpre .hdr h2 { font-size: 20px; } .wlpre .hdr .cr { width: 44px; height: 44px; font-size: 13px; } .wlpre .vp .pp { font-size: 8px; } .wlpre .vp .pp i { width: 18px; height: 18px; font-size: 9px; } .wlpre .vp .pp span { display: none; }
  }
  @media (max-width: 600px) {
    .wlmc { top: auto; bottom: 56px; left: 8px; right: 8px; width: auto; max-height: 62vh; } .wlsb .tm { font-size: 15px; } .wlsb .cr { width: 24px; height: 24px; font-size: 8px; } .wlsb .sc { font-size: 15px; min-width: 40px; } .wlsb .ck { font-size: 13px; min-width: 44px; }
    .wlcm { bottom: 98px; } .wlac { bottom: 56px; height: 30px; } .wlbar { left: 8px; right: 8px; transform: none; max-width: none; } .wlas { bottom: 92px; } .wlov { padding: 8px 6px 70px; } .wlh .wtop .s { font-size: 20px; } .wlh .wtop .t { font-size: 13px; }
  }
  @media (prefers-reduced-motion: reduce) { .wlcm .bb, .wlev.on, .wlas.on { transition: none; animation: none; } }
  `;

  /* ---------------- DOM ---------------- */
  const ICON = { tac: '<path d="M4 20 20 4M14 4h6v6M4 4l6 6M14 14l6 6"/>', list: '<path d="M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01"/>', chart: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>', lay: '<path d="m12 3 9 5-9 5-9-5 9-5Z"/><path d="m3 13 9 5 9-5"/>', cam: '<path d="M3 7h4l2-3h6l2 3h4v13H3z"/><circle cx="12" cy="13" r="4"/>', set: '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1 7 17M17 7l2.1-2.1"/>', mic: '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>' };
  const svgI = k => `<svg viewBox="0 0 24 24" aria-hidden="true">${ICON[k]}</svg>`;
  function mount() {
    if ($("wlsb")) return; const st = document.createElement("style"); st.id = "wlfcss"; st.textContent = CSS; document.head.appendChild(st);
    const add = (html) => { const t = document.createElement("template"); t.innerHTML = html.trim(); const el = t.content.firstChild; B.appendChild(el); return el; };
    add(`<div class="wl wlsb" id="wlsb" role="status" aria-label="Score"></div>`);
    add(`<div class="wl wlcm" id="wlcm" aria-live="off"><div class="bb c" id="wlc1"><i>${svgI("mic")}</i><div><b>${VO[1]}</b><p></p></div></div><div class="bb" id="wlc0"><i>1'</i><div><b>${VO[0]}</b><p></p></div></div></div>`);
    add(`<div class="wl wlev" id="wlev" role="status"></div>`); add(`<div class="wl wlnm" id="wlnm" aria-hidden="true"></div>`);
    add(`<div class="wl wlbar" id="wlbar" role="toolbar" aria-label="Match controls">
      <button data-w="tac" aria-label="Tactics">${svgI("tac")}Tactics <small id="wlform">4-3-3</small></button>
      <button data-w="ment" id="wlment" aria-haspopup="true">Balanced</button>
      <button data-w="shout" aria-haspopup="true">${svgI("mic")}Touchline</button>
      <button data-w="ready" id="wlready" class="go" hidden>Ready</button><button data-w="talk" id="wltalk" class="go" hidden>Team talk</button>
      <span class="sp"></span>
      <button class="ic" data-w="pulse" aria-label="Match pulse">${svgI("list")}</button>
      <button class="ic" data-w="speed" id="wlspd" aria-label="Speed and viewing" aria-haspopup="true">1x</button>
      <button class="ic" data-w="mc" id="wlmcb" aria-label="Match centre">${svgI("chart")}</button>
      <button class="ic" data-w="xray" aria-label="X-Ray overlays">${svgI("lay")}</button>
      <button class="ic" data-w="cam" aria-label="Camera">${svgI("cam")}</button>
      <button class="ic" data-w="set" aria-label="Settings and more" aria-haspopup="true">${svgI("set")}</button></div>`);
    add(`<button class="wl wlac" id="wlac" aria-label="Assistant coach"><i></i>Assistant coach</button>`);
    add(`<div class="wl wlpop" id="wlpop" role="dialog" aria-label="Match options"></div>`);
    add(`<aside class="wl wlmc" id="wlmc" aria-label="Match centre"><div class="hd"><span>Match centre</span><button data-w="data">Match data</button><button data-w="mcx" aria-label="Close match centre">✕</button></div>
      <div class="tb" role="tablist">${[["Stats", 0], ["Events", 4], ["Players", 1], ["X-ray", 2], ["Feed", 3]].map(([x, i]) => `<button role="tab" data-mt="${i}">${x}</button>`).join("")}</div><div class="bd" id="wlmcb2"></div></aside>`);
    add(`<div class="wl wlas" id="wlas" role="alertdialog" aria-label="Assistant coach suggestion"></div>`);
    add(`<div class="wl wlov" id="wlov" role="dialog" aria-modal="true"></div>`);
    add(`<div class="wl wlov solid" id="wlft" role="dialog" aria-label="Full time"></div>`);
    add(`<div class="wl wlov solid" id="wlpre" role="dialog" aria-label="Pre-match"></div>`);
    B.addEventListener("click", onClick, true);
  }

  /* ---------------- tracker: everything the views show, derived from m (events, stats, positions) ---------------- */
  let T = null;
  const fresh = m => ({ m, evN: 0, xgSeen: [0, 0], fouls: [0, 0], corners: [0, 0], shots: [], feed: [], mom: [], zone: [[], []], zt: [], lanes: [[0, 0, 0], [0, 0, 0]], pos: {}, lastTick: -1, lastMin5: 0, kick: false, ht: false, ft: false, pre: false, tips: {}, subs: [], carrier: null });
  const H = () => (F() && F().flip) ? 1 : 0;
  const fx = (m, x) => m.half === 2 ? 105 - x : x;   // team 0's attacking frame: the engine swaps ends along x at half-time
  function rating(m, key, role) { const S = window.Sim; const e = m.ps && m.ps[key]; if (!S || !S.rating) return 6; try { return S.rating(e || {}, role); } catch (x) { return 6; } }
  const keyOf = p => p.name || p.team + "#" + p.num;

  function sample(m) {
    const f = F(), dt = m.lastTick < 0 ? 1 : 1; const tk = m.tick; if (tk === T.lastTick) return; const n = T.lastTick < 0 ? 1 : Math.min(50, tk - T.lastTick); T.lastTick = tk;
    const st = m.stats;
    // xG of each new shot: the rise in the team's xG since the last shot we saw
    while (T.evN < m.events.length) { const e = m.events[T.evN++]; onEvent(m, e, m.time - e.t < 25); }
    resolve(m);
    // fouls and corners have counters, not events
    for (const t of [0, 1]) {
      if (st.fouls[t] > T.fouls[t]) { const k = st.fouls[t] - T.fouls[t]; T.fouls[t] = st.fouls[t]; if (k < 3 && T.kick) foulEv(m, t); else T.fouls[t] = st.fouls[t]; }
      const cn = st.corners ? st.corners[t] : 0; if (cn > T.corners[t]) { T.corners[t] = cn; if (T.kick) line(m, 0, `Corner to ${f.NAMES[t]}.`, "⚑"); }
    }
    if (m.phase !== "play" && m.phase !== undefined && m.phase !== "restart") { /* still count */ }
    const b = m.ball || { x: 52.5, y: 34 }, bx = fx(m, b.x), bin = Math.floor(m.time / 300), lt = m.lastTeam;
    if (lt === 0 || lt === 1) {
      const mo = T.mom[bin] || (T.mom[bin] = 0); T.mom[bin] = mo + (bx > 70 ? 0.02 : bx < 35 ? -0.02 : 0) * n;
      const adv = lt === 0 ? bx : 105 - bx, side = lt === 0 ? b.y : 68 - b.y;
      if (adv > 62) T.lanes[lt][side < 22.6 ? 0 : side < 45.3 ? 1 : 2] += n;
      const zc = Math.min(2, Math.floor(bx / 35)), zr = Math.min(2, Math.floor(b.y / 22.67)), zi = zr * 3 + zc, minute = Math.floor(m.time / 60);
      T.zone[lt][zi] = (T.zone[lt][zi] || 0) + n; const zm = T.zt[minute] || (T.zt[minute] = [[], []]); zm[lt][zi] = (zm[lt][zi] || 0) + n;
    }
    if (tk % 5 === 0 || n > 1) for (const p of m.players) { if (p.off) continue; const a = T.pos[p.id] || (T.pos[p.id] = [0, 0, 0]); a[0] += fx(m, p.x); a[1] += p.y; a[2]++; }
    const m5 = Math.floor(m.time / 300); if (T.kick && m5 > T.lastMin5 && m.phase !== "full") { T.lastMin5 = m5; const mm = m5 * 5; if (mm !== 45 && mm < 90 && m.time % 2700 > 30) line(m, 0, pick([`${mm} minutes gone.`, `${mm} minutes on the clock.`, `We're ${mm} minutes in.`], mm), "⏱"); }
  }
  function nearest(m, t) { const b = m.ball; let best = null, d = 1e9; for (const p of m.players) { if (p.team !== t || p.off) continue; const q = (p.x - b.x) ** 2 + (p.y - b.y) ** 2; if (q < d) { d = q; best = p; } } return best; }
  function foulEv(m, t) { const f = F(), p = nearest(m, t), who = p ? (p.name || "No. " + p.num) : f.NAMES[t];
    const txt = pick([`${sur(who)} pushed his man`, `Foul by ${sur(who)}`, `${sur(who)} goes through the back`, `${sur(who)} clips his heels`], m.tick, who);
    line(m, 0, pick([`A foul by ${who}. Free kick.`, `${who} catches his man. The referee gives the free kick.`, `In the crowd ${sur(who)} pushes his man away with both hands. Foul.`], m.tick, who), "!"); pop(m, txt); }
  function line(m, v, text, ic) { const L = { t: m.time, v, text, ic: ic || "" }; T.feed.push(L); if (T.feed.length > 400) T.feed.shift(); bubble(v, text, MIN(m.time)); return L; }
  function onEvent(m, e, live) {
    const f = F(), N = f.NAMES, who = nm(m, e), s = sur(who), team = N[e.team] || "", opp = N[1 - e.team] || "", k = [e.t, e.type, e.num];
    const say = (v, arr, ic) => { if (!v && window.FMLook) arr = FMLook.lines(e, arr, { who: s, team, opp, names: [N[H()], N[1 - H()]], score: [m.score[H()], m.score[1 - H()]], t: e.t }); const L = { t: e.t, v, text: pick(arr, ...k, v), ic: ic || "" }; T.feed.push(L); if (live) bubble(v, L.text, MIN(e.t)); };
    const colour = (arr, p) => { if (hsh(...k, "c") % 100 < (p || 55)) say(1, arr); };
    switch (e.type) {
      case "shot": case "header": {
        const xg = Math.max(0.01, m.stats.xg[e.team] - T.xgSeen[e.team]); T.xgSeen[e.team] = m.stats.xg[e.team]; const head = e.type === "header";
        T.shots.push({ team: e.team, t: e.t, xg, onT: !!e.onT, goal: false, name: who }); const bin = Math.floor(e.t / 300); T.mom[bin] = (T.mom[bin] || 0) + (e.team ? -1 : 1) * xg * 3;
        const gr = window.GoalRead ? GoalRead.info(m, e) : null;   // the strike only; its outcome is said once the engine has decided it (resolve), so a goal is never called "over the crossbar" first
        say(0, gr ? GoalRead.strike(gr, s) : head ? [`Header, ${s}...`, `${s} gets his head to it...`] : [`${s} shoots...`, `${s} lets fly...`], "◌");
        (T.pend || (T.pend = [])).push({ e, xg, s, team, opp, live }); break; }
      case "goal": case "owngoal": { for (let i = T.shots.length - 1; i >= 0; i--) if (T.shots[i].team === e.team) { T.shots[i].goal = true; break; } const sc = sx(m);
        const gi = window.GoalRead ? GoalRead.info(m, e) : null;   // the finish the engine produced: header, penalty, 25-metre strike, tap-in...
        say(0, (gi ? GoalRead.goalLines(gi, s, team, opp) : e.type === "owngoal" ? [`Own goal! Disaster for ${opp}!`] : [`GOAL! ${who} scores for ${team}!`]).map(x => x + ` ${sc}.`), "⚽");
        say(1, [`What a moment for ${s}!`, `You could see that coming, ${VO[0]}. ${team} had been knocking on the door.`, `Clinical. That's what you pay strikers for.`, `The stadium is bouncing!`], "");
        if (live) pop(m, e.type === "owngoal" ? "Own goal" : (gi && gi.kind !== "finish" ? gi.tag.replace(/!$/, "") + "! " : "GOAL! ") + s); break; }
      case "save": say(0, [`Saved by ${s}!`, `${s} gets down well and keeps it out.`, `Great stop from ${s}!`], "🧤"); colour([`A save is worth a goal.`, `Top goalkeeping, that.`, `He read that all the way.`], 45); if (live) pop(m, "Saved! " + s); break;
      case "block": say(0, [`Blocked! ${s} throws himself in the way.`, `${s} gets a body on it. Blocked.`], "▣"); if (live) pop(m, "Blocked by " + s); break;
      case "offside": say(0, [`The flag comes up. ${s} was offside.`, `Play went on for a moment, but the flag is up: offside against ${s}.`, `Offside. ${team}'s attack ends with the flag.`], "⚐"); colour([`The defensive line worked well there.`, `He went a fraction too early, ${VO[0]}.`], 35); if (live) pop(m, "Offside: " + s); break;
      case "yellow": say(0, [`Yellow card. The referee cautions ${who}.`, `${who} goes into the book.`], "🟨"); colour([`I'd have been booked for that in my day, ${VO[0]}.`, `He has to be careful now.`, `No arguments there.`], 60); if (live) pop(m, "Booked: " + s); break;
      case "red": say(0, [`Red card! ${who} is sent off. ${team} are down to ten.`], "🟥"); say(1, [`That changes everything.`, `He's let his team-mates down there.`]); if (live) pop(m, "Sent off: " + s); break;
      case "penalty": say(0, [`Penalty to ${team}!`, `The referee points to the spot! Penalty to ${team}.`], "P"); say(1, [`That's a clear one for me.`, `Big moment coming up.`]); if (live) pop(m, "Penalty!"); break;
      case "sub": T.subs.push({ t: e.t, team: e.team, name: who, num: e.num }); say(0, [`Substitution for ${team}: ${who} comes on.`, `Change for ${team}. On comes ${who}.`], "⇄"); break;
      case "injury": say(0, [`${who} is down and needs treatment.`, `Concern for ${team}: ${s} is hurt.`], "✚"); break;
      case "talk": if (e.team === f.ME) say(0, [`${team}'s manager has words in the dressing room.`], "💬"); break;
      case "shout": if (e.team === f.ME) say(0, [`“${(window.Sim && Sim.SHOUTS && Sim.SHOUTS[e.num]) || e.num}!” from the touchline.`], "📣"); else say(0, [`${team}'s manager is on his feet, shouting instructions.`], "📣"); break;
      case "half": T.htMark = T.feed.length; say(0, [`The referee blows for half-time. ${sx(m, true)}.`], "⏸"); say(1, [`Plenty to talk about in the dressing rooms, ${VO[0]}.`, `A lot still to play for.`]); if (live) setTimeout(() => showHT(m), 900); break;
      case "full": say(0, [`Full time! ${sx(m)}.`, `The referee blows the final whistle. ${sx(m)}.`], "⏹"); say(1, [`What a game that was.`, `They'll be pleased with that, ${VO[0]}.`, `A fair result in the end, I'd say.`]); break;
    }
  }
  function resolve(m) {                              // a shot's outcome, said once GoalRead has the engine's verdict (goal, save and block have their own events)
    const P = T.pend; if (!P || !P.length || !window.GoalRead) return;
    for (let i = 0; i < P.length; i++) { const q = P[i], r = GoalRead.res(m, q.e); if (!r && m.time - q.e.t < 20) continue; P.splice(i--, 1); if (!r || r === "goal" || r === "saved" || r === "blocked") continue;
      const L = { t: q.e.t, v: 0, text: GoalRead.outcome(GoalRead.info(m, q.e), q.s), ic: "◌" }; if (!L.text) continue; T.feed.push(L); if (q.live) bubble(0, L.text, MIN(q.e.t));
      if (q.xg >= 0.3) { const k = [q.e.t, "miss"]; if (hsh(...k) % 100 < 80) { const t2 = pick([`He has to score there!`, `What a chance that was. ${q.s} will be kicking himself.`, `That's a big chance gone for ${q.team}.`], ...k); T.feed.push({ t: q.e.t, v: 1, text: t2, ic: "" }); if (q.live) bubble(1, t2, MIN(q.e.t)); } } } }
  function nm(m, e) { if (e.name) return e.name; const p = m.players.find(q => q.team === e.team && q.num === e.num); return p && p.name ? p.name : e.num ? "No. " + e.num : ""; }
  function sx(m) { const f = F(), h = H(), a = 1 - h; return `${f.NAMES[h]} ${m.score[h]}-${m.score[a]} ${f.NAMES[a]}`; }

  /* ---------------- live overlay ---------------- */
  const bub = [{ t: 0 }, { t: 0 }];
  function bubble(v, text, min) { const el = $(v ? "wlc1" : "wlc0"); if (!el) return; el.querySelector("p").textContent = text; if (!v) el.querySelector("i").textContent = min + "'"; el.classList.add("on"); bub[v].t = performance.now() + (v ? 6500 : 5000); }
  let evT = 0, evAt = null;
  function pop(m, text) { const el = $("wlev"); if (!el) return; el.textContent = text; el.classList.remove("on"); void el.offsetWidth; el.classList.add("on"); evT = performance.now() + 2600; { const l = F().frame2d; evAt = l ? { x: l.b[0], y: l.b[1] } : { x: m.ball.x, y: m.ball.y }; } placeEv(el, true); }
  function placeEv(el, fb) { if (place(el, evAt.x, evAt.y, fb)) return; const z = F().cz, p = z && F().m && !F().cam3d && z.at(evAt.x, evAt.y); if (p) { el.style.whiteSpace = "nowrap"; const hw = el.offsetWidth / 2 + 8; el.style.left = Math.max(hw, Math.min(innerWidth - hw, p[0])) + "px"; el.style.top = Math.max(110, Math.min(innerHeight - 130, p[1])) + "px"; } }   // the flat 2D view, zoomed or not
  function proj(x, y) { try { if (window.Stadium && Stadium.on && Stadium.mode !== "off") { const p = Stadium.project(x, y); if (p && isFinite(p[0])) return p; } } catch (e) {} return null; }
  function place(el, x, y, fb) { const p = proj(x, y); if (p) { el.style.left = p[0] + "px"; el.style.top = p[1] + "px"; return true; } if (fb) { el.style.left = "50%"; el.style.top = "34%"; } return false; }
  function scorebug(m) { const f = F(), h = H(), a = 1 - h, c = f.colors || {}, kc = t => t ? c.away : c.home, sb = $("wlsb");
    const ck = m.phase === "full" ? "FT" : (T && T.htOpen) ? "HT" : (() => { const go = window.__dots && window.__dots.go, s = Math.floor(go && go.m === m && go.t != null ? go.t : m.time); return String(Math.floor(s / 60)).padStart(2, "0") + ":" + String(s % 60).padStart(2, "0"); })();
    const sig = [f.NAMES[h], f.NAMES[a], m.score[h], m.score[a], ck].join("|"); if (sb.dataset.s === sig) return; sb.dataset.s = sig;
    const nm1 = (t, x) => `<b class="tm" style="--k:${kc(t)};--ki:${inkOn(kc(t))}" title="${esc(f.NAMES[t])}">${esc(short(f.NAMES[t]))}</b>`; sb.innerHTML = `${crest(h, 34)}${nm1(h)}<b class="sc">${m.score[h]}-${m.score[a]}</b>${nm1(a)}${crest(a, 34)}<b class="ck${ck === "HT" || ck === "FT" ? " ht" : ""}">${ck}</b>`; }
  function carrier(m) { const el = $("wlnm"), o = m.owner; if (!o || o.id == null || !m.players[o.id]) { el.classList.remove("on"); return; } const p = m.players[o.id]; if (!place(el, p.x, p.y)) { el.classList.remove("on"); return; } el.textContent = sur(p.name) || "No. " + p.num; el.classList.add("on"); }
  const MENT = ["Defensive", "Balanced", "Attacking"], PRESS = ["Low", "Medium", "High"];
  function barSync(m) { const f = F(), me = Math.max(0, f.ME), c = m.teams[me]; $("wlform").textContent = c.formation || ""; $("wlment").textContent = MENT[(c.mentality | 0) + 1] || "Balanced";
    const sp = f.speed; $("wlspd").textContent = ON() ? ({ key: "K", ext: "H", full: "E" }[OL().level] || "H") : (sp >= 64 ? "64x" : sp + "x");
    const rd = $("readyb"), tk = $("talkb"); $("wlready").hidden = !(rd && rd.style.display !== "none"); $("wltalk").hidden = !(tk && tk.style.display !== "none"); if (!$("wltalk").hidden) $("wltalk").textContent = tk.textContent;
    $("wlmcb").classList.toggle("on", $("wlmc").classList.contains("on")); }

  function hold() { const c = $("comm"), t = c && c.classList.contains("on") ? c.textContent : ""; B.classList.toggle("wlhold", !!(OL().holding || /^Kick-off in/.test(t))); }
  /* ---------------- popovers ---------------- */
  let popK = "";
  function popOpen(k) { const el = $("wlpop"); if (popK === k) { popK = ""; el.classList.remove("on"); return; } popK = k; popRender(); el.classList.add("on"); }
  function popRender() { const el = $("wlpop"), f = F(), m = f.m; if (!popK || !m) return; const me = Math.max(0, f.ME), c = m.teams[me], dis = f.ME < 0 || m.phase === "full" ? "disabled" : "";
    if (popK === "ment") el.innerHTML = `<h5>Mentality</h5><div class="seg">${MENT.map((x, i) => `<button data-w="setm" data-v="${i - 1}" class="${(c.mentality | 0) === i - 1 ? "on" : ""}" ${dis}>${x}</button>`).join("")}</div>
      <h5>Pressing</h5><div class="seg">${PRESS.map((x, i) => `<button data-w="setp" data-v="${i}" class="${(c.press | 0) === i ? "on" : ""}" ${dis}>${x}</button>`).join("")}</div><p>Changes reach the pitch at the next tick of the match, the same way for both managers.</p>`;
    else if (popK === "shout") { const S = (window.Sim && Sim.SHOUTS) || {}, ok = (m.engine || 0) >= 7; el.innerHTML = `<h5>Touchline shouts</h5>${ok ? `<div class="grid">${Object.entries(S).map(([k2, v]) => `<button data-w="sh" data-v="${k2}" ${dis}>${esc(v)}</button>`).join("")}</div>` : "<p>Shouts need the newer match engine.</p>"}<h5>More</h5><div class="grid"><button data-w="tweaks">Quick tweaks…</button><button data-w="subs">Substitutions…</button></div>`; }
    else if (popK === "speed") { const lv = ON() ? OL().level : (window.__wlfLevel || "ext"), sp = f.speed;
      el.innerHTML = `${ON() ? "" : `<h5>Speed</h5><div class="seg">${[[1, "1x"], [2, "2x"], [4, "4x"], [64, "Sim"]].map(([v, l]) => `<button data-w="sp" data-v="${v}" class="${sp === v ? "on" : ""}">${l}</button>`).join("")}</div>`}
      <h5>Viewing</h5><div class="seg">${[["key", "Key moments"], ["ext", "Highlights"], ["full", "Extended"]].map(([v, l]) => `<button data-w="lv" data-v="${v}" class="${lv === v ? "on" : ""}">${l}</button>`).join("")}</div>`; }
    else if (popK === "set") { const vis = id => { const b = $(id); if (!b || b.hidden) return false; if (b.style.display === "none") return false; if (ON() && /^(new|pp)$/.test(id)) return false; if (!ON() && id === "lobby") return false; return true; };
      const items = [["pp", F().paused ? "Resume" : "Pause"], ["st", "Team sheet"], ["anb", "Match analysis"], ["st3b", "Stadium / classic"], ["st3q", "3D quality"], ["mute", "Sound on/off"], ["tob", "Time-out"], ["prot", "Protest"], ["new", "Club hub"], ["lobby", "League lobby"]].filter(([id]) => vis(id));
      el.innerHTML = `<h5>Match</h5><div class="grid">${items.map(([id, l]) => `<button data-w="proxy" data-v="${id}">${l}</button>`).join("")}</div><h5>Camera</h5><div class="seg">${[[1, "Zoom on chances"], [0, "Always wide"]].map(([v, l]) => `<button data-w="cz" data-v="${v}" class="${F().cz && F().cz.on === !!v ? "on" : ""}">${l}</button>`).join("")}</div><h5>Layout</h5><div class="grid"><button data-w="old">${B.classList.contains("wlfold") ? "Hide" : "Show"} classic dock</button><button data-w="pre">Pre-match screen</button></div>`; }
  }
  function popClose() { popK = ""; const el = $("wlpop"); if (el) el.classList.remove("on"); }

  /* ---------------- match centre ---------------- */
  let mcTab = 0, xrSub = 0, momMode = "bars", zoneMode = "full", mcAt = 0;
  const pct = (a, b) => { const t = a + b; return t ? [Math.round(a / t * 100), 100 - Math.round(a / t * 100)] : [50, 50]; };
  function statRows(m) { const s = m.stats, x = m.x15, h = H(), a = 1 - h, pp = pct(s.poss[0], s.poss[1]), acc = t => s.passes[t] ? Math.round(s.passesOk[t] / s.passes[t] * 100) : 0;
    const big = t => x ? x.bigCh[t] : T.shots.filter(z => z.team === t && z.xg >= 0.3).length, avg = t => { const r = Object.entries(m.ps || {}).filter(([, e]) => e.team === t).map(([k2, e]) => { const p = m.players.find(q => keyOf(q) === k2); return rating(m, k2, p ? p.role : "CM"); }); return r.length ? r.reduce((u, v) => u + v, 0) / r.length : 6; };
    return [["Expected goals (xG)", s.xg, v => v.toFixed(2)], ["Possession", pp, v => v + "%"], ["Shots", s.shots], ["Shots on target", s.onTarget], ["Big chances", [big(0), big(1)]], ["Passes", s.passes], ["Pass accuracy", [acc(0), acc(1)], v => v + "%"],
      ["Key passes", x ? x.keyP : null], ["Corners", s.corners], ["Crosses", s.crosses], ["Fouls", s.fouls], ["Offsides", s.offsides], ["Yellow cards", s.yellow], ["Red cards", s.red], ["Saves", s.saves],
      ["Distance (km)", x ? x.km : null, v => v.toFixed(1)], ["Avg. rating", [avg(0), avg(1)], v => v.toFixed(1)]].filter(r => r[1]).map(r => [r[0], [r[1][h], r[1][a]], r[2]]); }
  function statsHTML(m, dark, only) { const f = F(), c = f.colors || {}, h = H(), kc = [h ? c.away : c.home, h ? c.home : c.away];
    return `<div class="wlst${dark ? " dk" : ""}">${statRows(m).filter(r => !only || only.includes(r[0])).map(([l, v, fm]) => { const tot = (+v[0] || 0) + (+v[1] || 0) || 1, w = i => Math.max(0, Math.min(100, (+v[i] || 0) / tot * 100)); return `<b>${fm ? fm(v[0]) : v[0]}</b><span>${l}</span><b class="r">${fm ? fm(v[1]) : v[1]}</b><div class="br"><i><u style="width:${w(0)}%;background:${kc[0]}"></u></i><i><u style="width:${w(1)}%;background:${kc[1]}"></u></i></div>`; }).join("")}</div>`; }
  function teamsHead(m) { const f = F(), h = H(), a = 1 - h; return `<div class="wlteams"><b>${esc(short(f.NAMES[h]))}</b><small>${m.phase === "full" ? "FT" : MIN(m.time) + "'"}</small><b>${esc(short(f.NAMES[a]))}</b></div>`; }
  const rc = r => r >= 8 ? "gg" : r >= 7 ? "g" : r >= 6.3 ? "" : r >= 5.5 ? "" : r >= 5.1 ? "o" : "b";
  function playersHTML(m) { const f = F(), h = H(), ev = {}; for (const e of m.events) { if (!/^(goal|yellow|red)$/.test(e.type)) continue; const k2 = e.name || e.team + "#" + e.num; (ev[k2] || (ev[k2] = [])).push(e.type === "goal" ? "⚽" : e.type === "yellow" ? "🟨" : "🟥"); }
    return [h, 1 - h].map(t => `<table class="wlpl"><tr><th colspan="2">${esc(f.NAMES[t])}</th><th>POS</th><th class="r">RAT</th></tr>${m.players.filter(p => p.team === t).sort((x, y) => (x.off - y.off)).map(p => { const r = rating(m, keyOf(p), p.role); return `<tr class="${p.off ? "off" : ""}"><td>${p.num}</td><td>${esc(p.name || "No. " + p.num)} ${(ev[keyOf(p)] || []).join("")}</td><td><em>${p.role}</em></td><td class="r"><span class="rt ${rc(r)}">${r.toFixed(1)}</span></td></tr>`; }).join("")}</table>`).join("<br>"); }
  function momSVG(m, W, Hh, dark) { const f = F(), c = f.colors || {}, h = H(), n = Math.max(18, Math.ceil(m.time / 300)), bw = (W - 10) / n, vals = Array.from({ length: n }, (_, i) => (T.mom[i] || 0) * (h ? -1 : 1)), mx = Math.max(0.5, ...vals.map(Math.abs)), mid = Hh / 2, g = dark ? "rgba(255,255,255,.15)" : "#d5dbe1";
    let s = `<line x1="5" y1="${mid}" x2="${W - 5}" y2="${mid}" stroke="${g}"/><line x1="${5 + 9 * bw}" y1="2" x2="${5 + 9 * bw}" y2="${Hh - 2}" stroke="${g}" stroke-dasharray="3 3"/>`;
    if (momMode === "line" && !dark) { let d = ""; vals.forEach((v, i) => { d += (i ? "L" : "M") + (5 + i * bw + bw / 2).toFixed(1) + " " + (mid - v / mx * (mid - 4)).toFixed(1); }); s += `<path d="${d}" fill="none" stroke="#0f1722" stroke-width="2"/>`; }
    else vals.forEach((v, i) => { const hh = Math.abs(v) / mx * (mid - 4); s += `<rect x="${(5 + i * bw + 1).toFixed(1)}" y="${(v > 0 ? mid - hh : mid).toFixed(1)}" width="${Math.max(1, bw - 2).toFixed(1)}" height="${hh.toFixed(1)}" rx="1" fill="${v > 0 ? (h ? c.away : c.home) : (h ? c.home : c.away)}" stroke="${dark ? "rgba(255,255,255,.4)" : "rgba(0,0,0,.25)"}" stroke-width=".5"/>`; });
    return `<svg class="ch" viewBox="0 0 ${W} ${Hh}" role="img" aria-label="Live momentum">${s}<text x="5" y="${Hh - 1}" font-size="7" fill="#8894a0">0'</text><text x="${W - 5}" y="${Hh - 1}" font-size="7" fill="#8894a0" text-anchor="end">${Math.max(90, MIN(m.time))}'</text></svg>`; }
  function xgSVG(m, W, Hh, dark) { const f = F(), c = f.colors || {}, h = H(), end = Math.max(90, MIN(m.time)) * 60, X = t => 22 + t / end * (W - 30), tot = [0, 0]; for (const s of T.shots) tot[s.team] += s.xg; const sc = [0, 1].map(t => tot[t] > 0 ? m.stats.xg[t] / tot[t] : 1); tot[0] = m.stats.xg[0]; tot[1] = m.stats.xg[1]; const mx = Math.max(1, tot[0], tot[1]) * 1.05, Y = v => Hh - 14 - v / mx * (Hh - 22), g = dark ? "rgba(255,255,255,.12)" : "#e3e7eb";
    let o = [0, 0.5, 1, 1.5, 2, 3].filter(v => v <= mx).map(v => `<line x1="22" y1="${Y(v)}" x2="${W - 8}" y2="${Y(v)}" stroke="${g}"/><text x="18" y="${Y(v) + 3}" font-size="7" fill="#8894a0" text-anchor="end">${v.toFixed(2)}</text>`).join("");
    o += `<line x1="${X(2700)}" y1="4" x2="${X(2700)}" y2="${Hh - 14}" stroke="#8894a0" stroke-dasharray="2 3"/>`; [0, 15, 30, 45, 60, 75, 90].forEach(mm => { o += `<text x="${X(mm * 60)}" y="${Hh - 3}" font-size="7" fill="#8894a0" text-anchor="middle">${mm}</text>`; });
    for (const t of [h, 1 - h]) { let cu = 0, d = `M${X(0)} ${Y(0)}`, gs = ""; for (const s of T.shots) { if (s.team !== t) continue; d += `H${X(s.t).toFixed(1)}`; cu += s.xg * sc[t]; d += `V${Y(cu).toFixed(1)}`; if (s.goal) gs += `<circle cx="${X(s.t).toFixed(1)}" cy="${Y(cu).toFixed(1)}" r="3" fill="#fff" stroke="${t ? c.away : c.home}" stroke-width="2"/>`; } d += `H${X(Math.min(end, m.time)).toFixed(1)}`;
      o += `<path d="${d}" fill="none" stroke="${t ? c.away : c.home}" stroke-width="2"${dark ? "" : ` style="filter:drop-shadow(0 0 .5px #000)"`}/>${gs}<text x="${W - 6}" y="${Y(cu) - 2}" font-size="9" font-weight="800" fill="${t === h ? (dark ? "#9be3a3" : "#1d7a3a") : (dark ? "#fff" : "#0b1118")}" text-anchor="end">${cu.toFixed(2)}</text>`; }
    return `<svg class="ch" viewBox="0 0 ${W} ${Hh}" role="img" aria-label="Expected goals as the match went">${o}</svg>`; }
  function zonesHTML(m) { const f = F(), c = f.colors || {}, h = H(), from = zoneMode === "full" ? 0 : Math.max(0, Math.floor(m.time / 60) - 15), sum = [[], []];
    if (zoneMode === "full") { sum[0] = T.zone[0]; sum[1] = T.zone[1]; } else for (let i = from; i < T.zt.length; i++) { const z = T.zt[i]; if (!z) continue; for (const t of [0, 1]) for (let j = 0; j < 9; j++) sum[t][j] = (sum[t][j] || 0) + (z[t][j] || 0); }
    const tot = t => sum[t].reduce((u, v) => u + (v || 0), 0) || 1, cell = (t, j) => Math.round((sum[t][j] || 0) / tot(t) * 100);
    // shown from the displayed home side: own third on the left; flip the grid when the home side is team 1
    const idx = (r, cc) => { const col2 = h ? 2 - cc : cc, row = h ? 2 - r : r; return row * 3 + col2; };
    let s = `<div class="wlz"><b></b><b>OWN 3RD</b><b>MID 3RD</b><b>ATT 3RD</b>`;
    for (let r = 0; r < 3; r++) { s += `<em>${["L", "C", "R"][r]}</em>`; for (let cc = 0; cc < 3; cc++) { const j = idx(r, cc), a = cell(h, j), b = cell(1 - h, j), heat = Math.min(0.6, (a + b) / 60); s += `<div style="background:rgba(15,23,34,${heat.toFixed(2)});color:${heat > .3 ? "#fff" : "#0b1118"}"><q><i style="background:${h ? c.away : c.home}"></i>${a}%</q><q><i style="background:${h ? c.home : c.away}"></i>${b}%</q></div>`; } }
    return s + "</div>"; }
  function lanesHTML(m, dark) { const f = F(), c = f.colors || {}, h = H(); return `<div class="wllanes">${[h, 1 - h].map(t => { const L = T.lanes[t], tt = L[0] + L[1] + L[2] || 1, p = L.map(v => Math.round(v / tt * 100)), kc = t ? c.away : c.home; return `<b>● ${esc(short(f.NAMES[t]))}</b>${p.map(v => `<div style="background:${kc};opacity:${(0.25 + v / 100 * 0.75).toFixed(2)};color:#fff">${v}%</div>`).join("")}`; }).join("")}</div>`; }
  function xrayHTML(m) { const f = F(), c = f.colors || {}, h = H();
    const sub = `<div class="sub">${["Overview", "Pitch", "Physical"].map((x, i) => `<button data-w="xs" data-v="${i}" class="${xrSub === i ? "on" : ""}">${x.toUpperCase()}</button>`).join("")}</div>`;
    if (xrSub === 0) return sub + `<div class="wlx"><h6>Live momentum <span class="seg2"><button data-w="mm" data-v="bars" class="${momMode === "bars" ? "on" : ""}">BARS</button><button data-w="mm" data-v="line" class="${momMode === "line" ? "on" : ""}">LINE</button></span></h6>${momSVG(m, 340, 80)}
      <h6>xG as the match went <small>● ${esc(short(f.NAMES[h]))} ● ${esc(short(f.NAMES[1 - h]))}</small></h6>${xgSVG(m, 340, 110)}
      <h6>Pitch zone pressure (3x3) <span class="seg2"><button data-w="zm" data-v="full" class="${zoneMode === "full" ? "on" : ""}">FULL</button><button data-w="zm" data-v="l15" class="${zoneMode === "l15" ? "on" : ""}">LAST 15'</button></span></h6>${zonesHTML(m)}
      <h6>Attacking lanes <small>L · C · R</small></h6>${lanesHTML(m)}</div>`;
    if (xrSub === 1) return sub + `<div class="wlx"><h6>Average positions</h6>${pitchHTML(m, false)}<h6>Shots <small>size = xG</small></h6>${shotPitch(m)}</div>`;
    const x = m.x15, km = t => x ? x.km[t].toFixed(1) + " km" : "–", st = t => { const ps = m.players.filter(p => p.team === t && !p.off); return Math.round(ps.reduce((u, p) => u + (p.stam != null ? p.stam : 1), 0) / (ps.length || 1) * 100); };
    return sub + `<div class="wlx"><h6>Distance covered</h6>${statsHTML(m, false, ["Distance (km)"]) || ""}<h6>Average stamina</h6><div class="wlst"><b>${st(h)}%</b><span>Team stamina</span><b class="r">${st(1 - h)}%</b></div>
      <h6>Lowest stamina (${esc(short(f.NAMES[Math.max(0, f.ME)]))})</h6>${squadPulse(m, false)}</div>`; }
  function shotPitch(m) { const f = F(), c = f.colors || {}, h = H(); return `<svg viewBox="0 0 105 68" style="background:#1f6b3a;border-radius:4px"><path d="M52.5 0V68M0 13.84H16.5V54.16H0M105 13.84H88.5V54.16H105" fill="none" stroke="rgba(255,255,255,.5)" stroke-width=".4"/>${T.shots.map(s => { const left = s.team === h ? false : true, x = left ? 6 + (s.t * 7) % 14 : 99 - (s.t * 7) % 14, y = 34 + ((s.t * 13) % 24) - 12; return `<circle cx="${x}" cy="${y}" r="${(1 + Math.sqrt(s.xg) * 5).toFixed(1)}" fill="${s.goal ? "#fff" : s.team ? c.away : c.home}" fill-opacity="${s.onT || s.goal ? 0.95 : 0.35}" stroke="#fff" stroke-width=".3"><title>${esc(s.name)} ${MIN(s.t)}' xG ${s.xg.toFixed(2)}</title></circle>`; }).join("")}</svg>`; }
  function feedHTML() { return `<ul class="wlfd">${T.feed.slice().reverse().map(L => `<li class="${L.v ? "c" : ""}"><b>${MIN(L.t)}'</b><i>${L.ic || (L.v ? "💬" : "·")}</i><span>${esc(L.text)}</span></li>`).join("")}</ul>`; }
  function mcRender(force) { const el = $("wlmc"), f = F(), m = f.m; if (!el || !el.classList.contains("on") || !m || !T) return; if (!force && performance.now() - mcAt < 700) return; mcAt = performance.now();
    el.querySelectorAll("[data-mt]").forEach(b => b.classList.toggle("on", +b.dataset.mt === mcTab)); const bd = $("wlmcb2"), y = bd.scrollTop;
    bd.innerHTML = mcTab === 0 ? teamsHead(m) + statsHTML(m) : mcTab === 1 ? playersHTML(m) : mcTab === 2 ? xrayHTML(m) : mcTab === 4 ? eventsHTML(m) : feedHTML(); bd.scrollTop = y; }
  const ST16 = { open: "Open play", cross: "Cross", counter: "Counter-attack", corner: "Corner", setpiece: "Set piece", fk: "Direct free kick", pen: "Penalty", rebound: "Rebound", long: "Long ball", through: "Through ball", cutback: "Cut-back" }, OUT16 = { goal: "Goal", saved: "Saved", blocked: "Blocked", post: "Woodwork", off: "Off target", on: "On target", live: "…" };
  function eventsHTML(m) {                          // the running match list: goals, cards and subs, then every attempt with its kind, xG and outcome (as WLF's match data lists them)
    const f = F(), c = f.colors || {}, h = H(), kc = t => t ? c.away : c.home, sh = m.events.filter(e => e.type === "shot" || e.type === "header"), gl = m.events.filter(e => /goal/.test(e.type));
    const outOf = (e, i) => window.GoalRead && GoalRead.info(m, e) ? ({ over: "off", wide: "off" }[GoalRead.res(m, e)] || GoalRead.res(m, e) || "live") : e.out ? e.out : gl.some(g => g.team === e.team && g.t >= e.t && g.t - e.t < 6 && !sh.slice(i + 1).some(x => x.team === e.team && x.t <= g.t)) ? "goal" : e.onT ? "on" : "off";
    const rows = sh.map((e, i) => ({ e, o: outOf(e, i) })).reverse().map(({ e, o }) => `<tr class="o-${o}"><td>${MIN(e.t)}'</td><td><i class="dt" style="background:${kc(e.team)}"></i>${esc(nm(m, e))}<small>${esc(ST16[e.st] || (e.type === "header" ? "Header" : "Open play"))}${e.type === "header" && e.st ? " · header" : ""}</small></td><td class="r">${e.xg != null ? e.xg.toFixed(2) : "–"}</td><td class="r">${OUT16[o] || ""}</td></tr>`).join("");
    return teamsHead(m) + `<h4 class="wlevh">Timeline</h4>` + timelineHTML(m).replace('<ul class="tl">', '<ul class="tl wltl">') + `<h4 class="wlevh">Shots <small>${sh.length}</small></h4>` + (rows ? `<table class="wlshots"><tr><th>MIN</th><th>PLAYER</th><th class="r">XG</th><th class="r">OUTCOME</th></tr>${rows}</table>` : `<p style="text-align:center;color:var(--wi2);font-size:12px;padding:12px 0">No shots yet.</p>`); }
  function mcOpen(v, tab) { const el = $("wlmc"); if (tab != null) mcTab = tab; el.classList.toggle("on", v == null ? !el.classList.contains("on") : v); mcRender(true); }

  /* ---------------- pitch / pulse / timeline (half-time, full-time, pulse overlay) ---------------- */
  function pitchHTML(m, dark) { const f = F(), c = f.colors || {}, h = H(); let s = `<div class="pitch"><svg class="ln" viewBox="0 0 105 68" preserveAspectRatio="none"><g fill="none" stroke="rgba(255,255,255,.45)" stroke-width=".35"><rect x=".5" y=".5" width="104" height="67"/><path d="M52.5 0V68M0 13.84H16.5V54.16H0M105 13.84H88.5V54.16H105M0 24.84H5.5V43.16H0M105 24.84H99.5V43.16H105"/><circle cx="52.5" cy="34" r="9.15"/></g></svg>`;
    const at = []; for (const p of m.players) { if (p.off) continue; const a = T.pos[p.id]; let x = a && a[2] ? a[0] / a[2] : fx(m, p.x), y = a && a[2] ? a[1] / a[2] : p.y; if (h) { x = 105 - x; y = 68 - y; } at.push({ p, x, y }); }
    for (let n = 0; n < 160; n++) for (let i = 0; i < at.length; i++) for (let j = i + 1; j < at.length; j++) { const A = at[i], B2 = at[j], dx = B2.x - A.x || .01 * (j - i), dy = B2.y - A.y || .01, ox = 13 - Math.abs(dx), oy = 10.6 - Math.abs(dy); if (ox <= 0 || oy <= 0) continue; if (oy / 10.6 < ox / 13) { const s = Math.sign(dy) * oy * .26; A.y -= s; B2.y += s; } else { const s = Math.sign(dx) * ox * .26; A.x -= s; B2.x += s; } for (const q of [A, B2]) { q.x = Math.max(6, Math.min(99, q.x)); q.y = Math.max(6, Math.min(62, q.y)); } }   // average places, moved apart only as far as the names need
    for (const { p, x, y } of at) { const r = rating(m, keyOf(p), p.role), kc = p.team ? c.away : c.home; s += `<div class="pp" style="left:${(x / 105 * 100).toFixed(1)}%;top:${(y / 68 * 100).toFixed(1)}%"><u>${r.toFixed(1)}</u><i style="background:${kc}">${p.num}</i>${esc(sur(p.name) || "No. " + p.num).slice(0, 11)}</div>`; }
    return s + `</div>`; }
  function gsub(m, e) { const gi = window.GoalRead ? GoalRead.info(m, e) : null, bits = [gi && gi.kind !== "finish" ? gi.cap + (gi.d && /screamer|freekick|curler|rocket/.test(gi.kind) ? " · " + gi.d + " m" : "") : "", e.assist ? "assist " + e.assist : ""].filter(Boolean); return bits.length ? `<br><small>${esc(bits.join(" · "))}</small>` : ""; }   // "Header · assist Silva"
  function timelineHTML(m) { const f = F(), h = H(), ic = { goal: "⚽", owngoal: "⚽", yellow: "🟨", red: "🟥", sub: "⇄", penalty: "P", injury: "✚" }, ev = m.events.filter(e => ic[e.type] || e.type === "half");
    if (!ev.some(e => ic[e.type])) return `<p style="text-align:center;color:var(--wi2);font-size:12px;padding:18px 0">No goals, cards or subs yet.</p>`;
    return `<ul class="tl">${ev.slice().reverse().map(e => e.type === "half" ? `<li class="ht">Half-time</li>` : `<li><b>${MIN(e.t)}'</b><span>${ic[e.type]}</span><span>${esc(nm(m, e))}${e.type === "sub" ? "<br><small>on</small>" : /goal/.test(e.type) ? gsub(m, e) : e.assist ? `<br><small>${esc(e.assist)}</small>` : ""}</span><em>${esc(short(f.NAMES[e.team]))}</em></li>`).join("")}</ul>`; }
  function squadPulse(m, dark) { const f = F(), me = Math.max(0, f.ME); return m.players.filter(p => p.team === me && !p.off && p.role !== "GK").sort((a, b) => (a.stam || 1) - (b.stam || 1)).slice(0, 3).map(p => { const r = rating(m, keyOf(p), p.role), st = Math.round((p.stam != null ? p.stam : 1) * 100);
    return `<div class="sq"><i>${p.num}</i><span>${esc(p.name || "No. " + p.num)}<br><small>${esc(short(f.NAMES[me]))} · ${p.role}</small></span><small>${st}</small><u><s style="width:${st}%"></s></u><span class="rt ${rc(r)}">${r.toFixed(1)}</span></div>`; }).join(""); }
  function pulseTop(m, label) { const f = F(), c = f.colors || {}, h = H(), a = 1 - h; return `<div class="wtop"><div class="t">${crest(h, 38)}<span>${esc(f.NAMES[h])}</span><small>${esc(m.teams[h].formation || "")}</small></div><div class="s">${m.score[h]} - ${m.score[a]}<small>${label}</small></div><div class="t"><small>${esc(m.teams[a].formation || "")}</small><span>${esc(f.NAMES[a])}</span>${crest(a, 38)}</div></div>`; }
  function potm(m) { let best = null; for (const [k2, e] of Object.entries(m.ps || {})) { const p = m.players.find(q => keyOf(q) === k2), r = rating(m, k2, p ? p.role : "CM"); if (!best || r > best.r) best = { r, name: k2.includes("#") ? "No. " + k2.split("#")[1] : k2, team: e.team }; } return best; }
  function pulseBody(m) { const f = F(), h = H(), pm = potm(m), avgR = t => { const r = m.players.filter(p => p.team === t && !p.off).map(p => rating(m, keyOf(p), p.role)); return (r.reduce((u, v) => u + v, 0) / (r.length || 1)).toFixed(1); };
    return `<div class="strip">${pm ? `<span class="pm">Star: <b>${esc(sur(pm.name))}</b> ${pm.r.toFixed(1)}</span>` : ""}<span>${esc(short(f.NAMES[h]))} subs left <b>${m.teams[h].subsLeft}</b></span><span>${esc(short(f.NAMES[1 - h]))} subs left <b>${m.teams[1 - h].subsLeft}</b></span></div>
      <div class="cols"><div class="col"><h4>Lineups &amp; shape</h4>${pitchHTML(m, true)}<div class="lg"><span>● ${esc(short(f.NAMES[h]))} avg rating ${avgR(h)}</span><span>${avgR(1 - h)} avg rating ${esc(short(f.NAMES[1 - h]))} ●</span></div></div>
      <div class="col"><h4>Match pulse <small>● ${esc(short(f.NAMES[h]))} ● ${esc(short(f.NAMES[1 - h]))}</small></h4>${statsHTML(m, true, ["Expected goals (xG)", "Possession", "Shots", "Shots on target", "Big chances", "Pass accuracy", "Corners", "Fouls", "Saves"])}
        <h4>Live momentum <small>0' – ${MIN(m.time)}'</small></h4>${momSVG(m, 300, 60, true)}<h4>Attacking lanes <small>L · C · R</small></h4>${lanesHTML(m, true)}</div>
      <div class="col"><h4>Timeline</h4>${timelineHTML(m)}<h4>Squad pulse</h4>${squadPulse(m, true)}</div></div>`; }

  /* pulse overlay (list button) */
  function showPulse() { const f = F(), m = f.m, el = $("wlov"); if (!m || !T) return; T.ovK = "pulse"; el.innerHTML = `<div class="wlh">${pulseTop(m, m.phase === "full" ? "FT" : clockTxt(m))}${pulseBody(m)}<div style="padding:8px 12px;text-align:right"><button class="x" data-w="ovx">Close</button></div></div>`; el.classList.add("on"); }
  const clockTxt = m => { const s = Math.floor(m.time); return String(Math.floor(s / 60)).padStart(2, "0") + ":" + String(s % 60).padStart(2, "0"); };

  /* half-time */
  const HT_TONES = [["Keep discipline", 0], ["Push harder", 2], ["Stay sharp", 1]];   // WLF's three dressing-room tones on our team-talk tones (Calm, Demand more, Encourage)
  function htSummary(m) { const f = F(), me = Math.max(0, f.ME), o = 1 - me, s = m.stats, pp = pct(s.poss[me], s.poss[o])[0], d = m.score[me] - m.score[o], dx = s.xg[me] - s.xg[o];
    const mood = d > 0 ? (dx < -0.3 ? "We're ahead, but they've had the better chances." : "Good half, boss. We're in front.") : d < 0 ? (dx > 0.3 ? "We deserve more than this. The goals will come." : "We have been second best. Something has to change.") : pp < 45 ? "They have us under pressure, boss." : pp > 55 ? "We've had plenty of the ball, boss." : "It's tight out there, boss.";
    return `<b>Assistant summary:</b> ${mood} Possession ${pp}%, shots ${s.shots[me]}-${s.shots[o]}, xG ${s.xg[me].toFixed(1)} to ${s.xg[o].toFixed(1)}.${pp < 45 ? " Let us tighten our block." : d < 0 ? " More bodies forward." : ""}`; }
  function talkGiven(m) { const f = F(), ht = m.events.find(e => e.type === "half"); return m.events.some(e => e.type === "talk" && e.team === f.ME && ht && e.t >= ht.t); }
  function showHT(m) { const f = F(); if (!T || T.m !== m || T.ht || m.phase === "full" || m.half === 2 && m.time > 2701 || !B.classList.contains("wlfm")) return; T.ht = true; T.htOpen = true; if (!ON() && !f.paused) { f.setPaused(true); T.htPaused = true; } popClose(); renderHT(); }
  function renderHT() { const f = F(), m = f.m, el = $("wlov"); if (!m || !T.htOpen) return; T.ovK = "ht"; const can = f.ME >= 0 && !talkGiven(m);
    el.innerHTML = `<div class="wlh">${pulseTop(m, "HT")}${pulseBody(m)}<div class="foot"><div><div class="sum">${htSummary(m)}</div><h4>Dressing room tone <small>(optional)</small></h4><div class="tones">${HT_TONES.map(([l, i]) => `<button class="btn" data-w="tone" data-v="${i}" ${can ? "" : "disabled"}>${l}</button>`).join("")}</div>${can ? "" : `<p style="font-size:11.5px;color:var(--wi2);margin:6px 0 0">${f.ME < 0 ? "Watching: no team talk." : "The players have heard you."}</p>`}</div><div></div>
      <div><div class="btns"><button class="btn" data-w="httac">Go to tactics</button><button class="btn" data-w="htdata">Match data</button><button class="btn go" data-w="ht2">Start the second half ›</button></div>${ON() ? `<p style="font-size:11.5px;color:var(--wi2);margin:6px 0 0">Online: the second half starts for both managers on the league clock.</p>` : ""}</div></div></div>`; el.classList.add("on"); }
  function closeHT(resume) { const f = F(); T.htOpen = false; $("wlov").classList.remove("on"); if (resume && T.htPaused) { T.htPaused = false; f.setPaused(false); } }

  /* full-time */
  let ftOld = null;
  function showFT(m) { const f = F(), el = $("wlft"), go = $("ftgo"); if (!go) return; const h = H(), a = 1 - h, c = f.colors || {}, pm = potm(m), cameOn = T.subs.length ? T.subs : m.events.filter(e => e.type === "sub").map(e => ({ t: e.t, team: e.team, name: e.name || "No. " + e.num, num: e.num }));
    const pomP = pm && m.players.find(p => keyOf(p) === pm.name);
    el.innerHTML = `<div class="wlh"><div class="fthd"><div><b>Full time</b><small>${esc(f.NAMES[h])} v ${esc(f.NAMES[a])}</small></div><button class="btn" data-w="ftdata">Match data</button><button class="btn" data-w="ftold">Report</button><span id="wlftgo"></span></div>
      ${pulseTop(m, "FT")}${window.FMWhy && FMWhy.slot ? FMWhy.slot() : ""}<div class="strip">${pm ? `<span class="pm">Player of the match <b>${esc(pm.name)}</b> ${esc(short(f.NAMES[pm.team] || ""))} <b>${pm.r.toFixed(1)}</b></span>` : ""}</div>
      <div class="cols"><div class="col"><h4>Lineups &amp; shape</h4>${pitchHTML(m, true)}<h4>Came on</h4>${cameOn.length ? cameOn.map(s => { const r = rating(m, s.name, (m.players.find(p => p.name === s.name) || {}).role || "CM"); return `<div class="on2"><b>${s.num || ""}</b><span>${esc(s.name)} <small>${esc(short(f.NAMES[s.team]))}</small></span><small>${Math.max(1, 90 - MIN(s.t))} min</small><span class="rt ${rc(r)}">${r.toFixed(1)}</span></div>`; }).join("") : `<p style="font-size:12px;color:var(--wi2)">No substitutions.</p>`}</div>
      <div class="col"><h4>Match pulse <small>● ${esc(short(f.NAMES[h]))} ● ${esc(short(f.NAMES[a]))}</small></h4>${statsHTML(m, true)}<h4>Match momentum</h4>${momSVG(m, 300, 60, true)}<h4>Expected goals flow (xG)</h4>${xgSVG(m, 300, 110, true)}</div>
      <div class="col"><h4>Timeline</h4>${timelineHTML(m)}</div></div></div>`;
    ftOld = { parent: go.parentNode, next: go.nextSibling, label: go.textContent }; $("wlftgo").appendChild(go); go.textContent = "Continue ›"; el.classList.add("on"); T.ftOpen = true; }
  function closeFT() { const el = $("wlft"), go = $("ftgo"); if (ftOld && go && ftOld.parent) { ftOld.parent.insertBefore(go, ftOld.next); go.textContent = ftOld.label; } ftOld = null; el.classList.remove("on"); B.classList.remove("wlftold"); if (T) T.ftOpen = false; }

  /* pre-match */
  function showPre(m) { const f = F(), el = $("wlpre"), h = H(), a = 1 - h, c = f.colors || {}; T.pre = true; T.preOpen = true; if (!ON() && !f.paused) { f.setPaused(true); T.prePaused = true; }
    const vp = t => { const ps = m.players.filter(p => p.team === t && !p.off), kc = t ? c.away : c.home;
      return `<div class="vp"><svg viewBox="0 0 68 72" preserveAspectRatio="none"><g fill="none" stroke="rgba(255,255,255,.18)" stroke-width=".4"><rect x="1" y="1" width="66" height="70"/><path d="M14 71V55H54V71M25 71V66H43V71M1 1H67"/><path d="M24 1a10 10 0 0 0 20 0"/></g></svg>${ps.map(p => {
        const FM = window.Sim && Sim.FORMATIONS && Sim.FORMATIONS[m.teams[t].formation], slot = FM && FM[p.id % 11];   // the formation's own slots, as WLF draws the shape
        const depth = slot ? slot[1] / 0.78 : Math.min(1, (t === 0 ? p.x : 105 - p.x) / 52.5), lat = slot ? slot[2] : (t === 0 ? p.y : 68 - p.y) / 68, top = 93 - Math.min(1, depth) * 84, left = 8 + lat * 84;
        return `<div class="pp${p.role === "GK" ? " gk" : ""}" style="left:${left.toFixed(1)}%;top:${top.toFixed(1)}%"><i style="background:${kc}">${p.num}</i><span>${esc(sur(p.name) || "")}</span><br><em>${p.role}</em></div>`; }).join("")}</div>`; };
    const venue = (() => { try { const g = f.G; return g && g.stadium && !f.flip ? g.stadium.name : f.NAMES[h] + " ground"; } catch (x) { return ""; } })();
    const kc = t => t ? c.away : c.home, side = (t, k) => `<section class="sd ${k}" style="--k:${kc(t)};--ki:${inkOn(kc(t))}"><header>${crest(t, 104)}<div><h2>${esc(f.NAMES[t])}</h2><small>${t === h ? "At home" : "Away"}, ${esc(m.teams[t].formation || "")}</small></div>${shirt(t)}</header>${vp(t)}</section>`;
    el.innerHTML = `<div class="wlpre">${side(h, "l")}<div class="ctr"><div class="ven"><b>${esc(venue)}</b><span>${ON() ? "League match, live" : "Match day"}</span></div>
      <div class="acts"><button class="ok" data-w="pok">Go out and play</button>${ON() ? "" : `<button data-w="pq">Quick sim</button>`}<button data-w="psq">Squad and tactics</button><button data-w="ptalk" ${f.ME < 0 ? "disabled" : ""}>Team talk</button><button data-w="popp">Opponent analysis</button><button data-w="poi">Opposition instructions</button><button data-w="popp2">Opponent</button><button data-w="pk">Kits <i class="k" style="background:${c.home}"></i><i class="k" style="background:${c.away}"></i></button><button data-w="pback">Back</button></div><div class="info" id="wlpinfo"></div></div>${side(a, "r")}</div>`; try { window.Kit3D && Kit3D.refresh && Kit3D.refresh(el); } catch (e) {}
    el.classList.add("on"); B.classList.add("wlpreon"); }
  function oppInfo(m) { const f = F(), me = Math.max(0, f.ME), o = 1 - me, c = m.teams[o], S = window.Sim, ps = m.players.filter(p => p.team === o && !p.off).map(p => ({ p, ov: S && S.overall && p.a ? (() => { try { return S.overall(p.a, p.role); } catch (x) { return 0; } })() : 0 })).sort((a, b) => b.ov - a.ov).slice(0, 3);
    return `<b>${esc(f.NAMES[o])}</b> · ${esc(c.formation || "")} · ${MENT[(c.mentality | 0) + 1]} · pressing ${PRESS[c.press | 0] || "Medium"}<br>Key men: ${ps.map(x => esc(x.p.name || "No. " + x.p.num) + " (" + x.p.role + ")").join(", ")}.<br><small>Set marking and pressing on them in Squad and tactics.</small>`; }
  function closePre(resume) { const f = F(); T.preOpen = false; $("wlpre").classList.remove("on"); B.classList.remove("wlpreon"); if (resume && T.prePaused) { T.prePaused = false; f.setPaused(false); } }

  /* ---------------- assistant coach ---------------- */
  let asCur = null, asT = 0;
  function recent(m, t, mins) { const from = Math.max(0, Math.floor(m.time / 60) - mins); let a = 0, b = 0; for (let i = from; i < T.zt.length; i++) { const z = T.zt[i]; if (!z) continue; a += z[t].reduce((u, v) => u + (v || 0), 0); b += z[1 - t].reduce((u, v) => u + (v || 0), 0); } return a + b ? a / (a + b) : 0.5; }
  function suggest(m, ask) { const f = F(), me = f.ME; if (me < 0 || m.phase === "full") return null; const c = m.teams[me], o = 1 - me, min = m.time / 60, d = m.score[me] - m.score[o], half = m.half || 1;
    const oppPos = Math.round(recent(m, o, 15) * 100), oppSh = T.shots.filter(s => s.team === o && s.t > m.time - 900).length, ps = m.players.filter(p => p.team === me && !p.off), stam = ps.reduce((u, p) => u + (p.stam != null ? p.stam : 1), 0) / (ps.length || 1);
    const S = [];
    if (min > 12 && oppPos >= 60 && (c.press | 0) < 2) S.push({ id: "ph" + half, cat: "Pressing", title: "Pressing: High", text: `They are on top: ${oppPos}% of the ball and ${oppSh} shot${oppSh === 1 ? "" : "s"} in the last ${Math.min(15, Math.round(min))} minutes.`, act: [["press", 2]] });
    if (min > 60 && d <= 0 && ((c.mentality | 0) < 1 || (c.press | 0) !== 1)) S.push({ id: "am", cat: "Mentality", title: "Attacking - Pressing: Medium", text: d < 0 ? "We are behind; let us push more men forward and keep our shape behind the ball." : "Scores are level; let us push harder for a winner.", act: [["mentality", 1], ["press", 1]] });
    if (min > 78 && d >= 1 && (c.mentality | 0) > -1) S.push({ id: "dl", cat: "Mentality", title: "Defensive - Pressing: Low", text: `We lead with ${Math.max(1, Math.round(90 - min))} minutes left. Sit deeper and protect it.`, act: [["mentality", -1], ["press", 0]] });
    if (min > 55 && stam < 0.55 && (c.press | 0) === 2) S.push({ id: "pm" + half, cat: "Pressing", title: "Pressing: Medium", text: `The legs are going (${Math.round(stam * 100)}% average stamina). Ease the press before we pay for it.`, act: [["press", 1]] });
    if (min > 20 && recent(m, me, 15) > 0.62 && T.shots.filter(s => s.team === me && s.t > m.time - 900).length === 0 && !(c.tw && c.tw.urgent) && (m.engine || 0) >= 7) S.push({ id: "ur" + half, cat: "Touchline", title: "Shout: Demand more", text: "Lots of the ball but no shots in fifteen minutes. Ask for more urgency.", act: [["shout", "demand"]] });
    const pickS = S.find(s => ask || !T.tips[s.id]); return pickS || null; }
  function asShow(s, ask) { const el = $("wlas"); if (!s) { if (!ask) return; el.innerHTML = `<header><span>Assistant coach</span><button data-w="asx" aria-label="Close">✕</button></header><div class="in"><b>No changes needed</b><p>${esc(htLine())}</p><div class="ac"><span></span><button data-w="asx">OK</button></div></div>`; el.classList.add("on"); asT = performance.now() + 7000; return; }
    asCur = s; T.tips[s.id] = 1; el.innerHTML = `<header><span>${esc(s.cat)}</span><button data-w="asx" aria-label="Dismiss">✕</button></header><div class="in"><b>${esc(s.title)}</b><p>${esc(s.text)}</p><div class="ac"><button class="ok" data-w="asy">Apply</button><button data-w="asx">Dismiss</button></div></div>`; el.classList.add("on"); $("wlac").classList.remove("new"); asT = performance.now() + 22000; }
  function htLine() { const m = F().m, me = Math.max(0, F().ME); if (!m) return ""; const p = Math.round(recent(m, me, 15) * 100); return `We have had ${p}% of the ball in the last fifteen minutes. The plan is working; stay with it.`; }
  function asTick(m) { const el = $("wlas"); if (el.classList.contains("on")) { if (performance.now() > asT) el.classList.remove("on"); return; } if ($("coach") && $("coach").classList.contains("on")) return;
    if (m.tick % 250 || T.htOpen || T.preOpen || F().paused) return; const s = suggest(m); if (s) { if (F().speed > 8 && !ON()) { $("wlac").classList.add("new"); return; } asShow(s); } }

  /* ---------------- clicks ---------------- */
  function onClick(e) { const b = e.target.closest("[data-w],[data-mt],#wlac"); if (!b || !b.closest(".wl")) { if (popK && !e.target.closest("#wlpop")) popClose(); return; }
    const f = F(), m = f && f.m, w = b.dataset.w, v = b.dataset.v; if (!m) return; e.stopPropagation();
    if (b.id === "wlac") { const s = suggest(m, true); return asShow(s, true); }
    if (b.dataset.mt != null) { mcTab = +b.dataset.mt; return mcRender(true); }
    const cmd = (k2, v2) => f.cmd(k2, v2);
    switch (w) {
      case "tac": popClose(); f.setSheet(true); return f.setTab("tactics");
      case "ment": case "shout": case "speed": case "set": return popOpen(w);
      case "setm": cmd("mentality", +v); f.say("Mentality: " + MENT[+v + 1].toLowerCase() + "."); return setTimeout(popRender, 60);
      case "setp": cmd("press", +v); f.say("Pressing: " + PRESS[+v].toLowerCase() + "."); return setTimeout(popRender, 60);
      case "sh": cmd("shout", v); popClose(); return;
      case "tweaks": popClose(); { const x = $("twkb"); if (x) x.click(); } return;
      case "subs": popClose(); f.setSheet(true); return f.setTab("squad");
      case "sp": f.setSpeed(+v); return popRender();
      case "lv": window.__wlfLevel = v; try { OL().setLevel && OL().setLevel(v); } catch (x) {} return popRender();
      case "cz": if (F().cz) F().cz.set(+v); return popRender();
      case "proxy": popClose(); { const x = $(v); if (x) x.click(); } return;
      case "old": B.classList.toggle("wlfold"); return popRender();
      case "pre": popClose(); return showPre(m);
      case "ready": { const x = $("readyb"); if (x) x.click(); } return;
      case "talk": { const x = $("talkb"); if (x) x.click(); } return;
      case "pulse": popClose(); return showPulse();
      case "mc": popClose(); return mcOpen();
      case "mcx": return mcOpen(false);
      case "data": case "htdata": case "ftdata": if (window.MatchWall && innerWidth > 1100 && MatchWall.open()) return; if (w === "ftdata" || w === "data") { const x = $("anb"); if (x && w !== "data") return x.click(); } if (w === "htdata") { closeHT(false); } return mcOpen(true, 0);
      case "xray": { const x = $("xrb"); if (x) x.click(); } return;
      case "cam": { const x = $("cam"); if (x) x.click(); } return;
      case "xs": xrSub = +v; return mcRender(true);
      case "mm": momMode = v; return mcRender(true);
      case "zm": zoneMode = v; return mcRender(true);
      case "asy": if (asCur) { for (const [k2, v2] of asCur.act) cmd(k2, v2); f.say(asCur.title + "."); } asCur = null; $("wlas").classList.remove("on"); return;
      case "asx": asCur = null; $("wlas").classList.remove("on"); return;
      case "ovx": T.ovK = ""; $("wlov").classList.remove("on"); return;
      case "tone": if (talkGiven(m)) return; cmd("talk", +v); b.classList.add("on"); f.say("Team talk: " + b.textContent + "."); $("wlov").querySelectorAll("[data-w=tone]").forEach(x => x.disabled = true); return;
      case "httac": closeHT(false); f.setSheet(true); return f.setTab("tactics");
      case "ht2": return closeHT(true);
      case "ftold": B.classList.add("wlftold"); return;
      case "pk": return info("<b>Kit</b><br>Home and away colours are set for this match. Change your kits in Club › Kit.");
      case "psq": closePre(false); f.setSheet(true); return f.setTab("squad");
      case "poi": closePre(false); f.setSheet(true); return f.setTab("tactics");
      case "popp": case "popp2": return info(oppInfo(m));
      case "ptalk": closePre(false); setTimeout(() => { const x = $("talkb"); if (x) x.click(); }, 50); return;
      case "pok": { if (ON() || !window.Immerse) return closePre(true); const p = T.prePaused; T.prePaused = false; closePre(false); return Immerse.intro(() => { if (p) F().setPaused(false); }); }   // the broadcast card, then kick-off
      case "pq": closePre(true); return f.setSpeed(64);
      case "pback": closePre(false); { const x = ON() ? $("lobby") : $("new"); if (x) x.click(); } return;
    } }
  function info(html) { const el = $("wlpinfo"); if (!el) return; el.innerHTML = html; el.classList.add("on"); }

  /* ---------------- main loop ---------------- */
  function active() { const f = F(); if (!f || !f.m) return false; const hub = $("hub"), front = $("front"); if (hub && hub.classList.contains("on")) return false; if (front && front.classList.contains("on") && getComputedStyle(front).display !== "none") return false; return true; }
  function loop() { requestAnimationFrame(loop); const f = F(); if (!f) return; if (T && T.ftOpen && $("ft") && !$("ft").classList.contains("on")) closeFT();   /* Continue was pressed: the page closes even though the match screen is already gone */ mount(); const on = active(); B.classList.toggle("wlfm", on); const m = f.m; if (!m) return; if (T && T.htOpen && T.m === m && m.half === 2 && m.time > 2701) closeHT(true);   /* the second half is under way: the half-time page never covers live play */
    if (!T || T.m !== m) { if (T && T.ftOpen) closeFT(); T = fresh(m); if (m.tick > 0) T.kick = true; }
    try { if (!T.kick && m.tick > 0) { T.kick = true; line(m, 1, pick([`Cheers, ${VO[0]}! Can't wait for this one. I've got a feeling there'll be goals!`, `Big one today, ${VO[0]}. Both sides will fancy it.`], F().NAMES.join())); line(m, 0, `The whistle goes and the game is on. ${F().NAMES[H()]} get us under way.`, "⏵"); }
      sample(m); } catch (x) { console.warn("wlfm", x); }
    if (!on) { if (T.preOpen) closePre(false); return; }
    if (!T.pre && m.tick < (ON() ? 1 : 30) && m.phase !== "full" && AUTO()) showPre(m); else if (m.tick > 0) T.pre = true;   // solo: a slow first frame may already have run a few ticks
    scorebug(m); barSync(m); hold(); mcRender(false); if (popK === "set" || popK === "ment") { /* keep */ }
    const now = performance.now(); for (const v of [0, 1]) if (bub[v].t && now > bub[v].t) { bub[v].t = 0; $(v ? "wlc1" : "wlc0").classList.remove("on"); }
    if (evT && now > evT) { evT = 0; $("wlev").classList.remove("on"); } else if (evT && evAt) placeEv($("wlev"), false);
    if (m.phase !== "full") { try { asTick(m); } catch (x) {} }
    if (T.htOpen && m.half === 2 && m.time > 2700 + 400 && ON()) closeHT(false);   // online: the league clock moved on
    if (T.ovK === "ht" && T.htOpen && (m.tick % 25 === 0)) { /* keep content steady while open */ }
    const ft = $("ft"); if (ft && ft.classList.contains("on") && m.phase === "full" && !T.ftOpen) { T.ft = true; showFT(m); } else if (T.ftOpen && ft && !ft.classList.contains("on")) closeFT();
  }
  window.WLFM = { get T() { return T; }, showPre: () => F() && F().m && showPre(F().m), showHT: () => { if (T) { T.ht = false; showHT(F().m); } }, pulse: () => showPulse(), mc: (t, sub) => { if (sub != null) xrSub = sub; mcOpen(true, t); }, ask: () => F() && F().m && T ? suggest(F().m, true) : null, suggest: ask => { const m = F().m; const s = suggest(m, ask); asShow(s, true); return s; }, statRows: mm => statRows(mm || F().m), tip: s2 => asShow(s2) };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", () => requestAnimationFrame(loop)); else requestAnimationFrame(loop);
})();
