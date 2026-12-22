// Finds mods that are already on this computer: in every Steam library, and in the game's own Mods folder. Reads folder names and small manifests only.
// Where Steam lives on each system: r2modmanPlus (MIT) and Valve's own layout; libraryfolders.vdf format: vdf-parser (MIT, Rossen Georgiev and p0358), read here by a smaller parser of our own.
"use strict";
const fs = require("fs"), fsp = fs.promises, path = require("path"), os = require("os");
const WLF = "3852224054";   // "Full Mod Football 2026" by Ugandali, on World League Football's Workshop. Its number and nothing else of it is in the game.

/* Valve's KeyValues text: "key" "value" and "key" { ... }, // comments, \\ and \" inside quotes. Never throws; gives back what it understood */
function parseVdf(t) { const root = Object.create(null), st = [root]; let key = null, i = 0, n = 0; t = String(t).slice(0, 4e6); const tok = () => { for (;;) { while (i < t.length && /[\s\ufeff]/.test(t[i])) i++; if (t[i] === "/" && t[i + 1] === "/") { while (i < t.length && t[i] !== "\n") i++; continue; } if (t[i] === "[") { while (i < t.length && t[i] !== "]") i++; i++; continue; } break; }
    if (i >= t.length) return null; const c = t[i]; if (c === "{" || c === "}") { i++; return { p: c }; } let s = ""; if (c === '"') { i++; while (i < t.length && t[i] !== '"') { if (t[i] === "\\" && i + 1 < t.length) { i++; s += t[i] === "n" ? "\n" : t[i] === "t" ? "\t" : t[i]; } else s += t[i]; i++; } i++; } else while (i < t.length && !/[\s{}"]/.test(t[i])) s += t[i++]; return { s }; };
  for (let k; (k = tok()) && n++ < 2e5;) { const top = st[st.length - 1]; if (k.p === "{") { if (key == null || st.length > 32) break; const o = top[key] && typeof top[key] === "object" ? top[key] : Object.create(null); top[key] = o; st.push(o); key = null; } else if (k.p === "}") { if (st.length > 1) st.pop(); key = null; } else if (key == null) key = k.s; else { top[key] = k.s; key = null; } } return root; }
const low = (o, k) => { if (!o || typeof o !== "object") return undefined; for (const x of Object.keys(o)) if (x.toLowerCase() === k) return o[x]; };
const dir = async p => { try { return (await fsp.stat(p)).isDirectory(); } catch (e) { return false; } }, ls = p => fsp.readdir(p, { withFileTypes: true }).catch(() => []);

/* the places Steam itself is installed. FML_STEAM (tests) replaces them all */
function steamRoots(env = process.env, plat = process.platform, home = os.homedir()) { if (env.FML_STEAM != null) return env.FML_STEAM.split(path.delimiter).filter(Boolean); const L = [];
  if (plat === "win32") { try { const out = require("child_process").execFileSync("reg", ["query", "HKCU\\Software\\Valve\\Steam", "/v", "SteamPath"], { encoding: "utf8", windowsHide: true, timeout: 3000 }), m = /SteamPath\s+REG_SZ\s+(.+)/.exec(out); if (m) L.push(path.normalize(m[1].trim())); } catch (e) {} for (const k of ["ProgramFiles(x86)", "ProgramFiles"]) if (env[k]) L.push(path.join(env[k], "Steam")); L.push("C:\\Program Files (x86)\\Steam"); }
  else if (plat === "darwin") L.push(path.join(home, "Library/Application Support/Steam"));
  else L.push(path.join(home, ".local/share/Steam"), path.join(home, ".steam/steam"), path.join(home, ".steam/root"), path.join(home, ".var/app/com.valvesoftware.Steam/.local/share/Steam"), path.join(home, "snap/steam/common/.local/share/Steam")); return L; }
async function libraries(roots) { const out = [], seen = new Set(), add = async p => { let r; try { r = await fsp.realpath(p); } catch (e) { return; } if (seen.has(r) || !await dir(path.join(r, "steamapps"))) return; seen.add(r); out.push(r); };
  for (const r of roots) { await add(r); for (const f of ["steamapps/libraryfolders.vdf", "config/libraryfolders.vdf"]) { let v; try { v = parseVdf(await fsp.readFile(path.join(r, f), "utf8")); } catch (e) { continue; } const L = low(v, "libraryfolders") || {}; for (const k of Object.keys(L)) { if (!/^\d+$/.test(k)) continue; const p = typeof L[k] === "string" ? L[k] : low(L[k], "path"); if (typeof p === "string" && path.isAbsolute(p)) await add(p); } } } return out; }

/* Workshop folders that hold a World League Football mod. The known item first; its neighbours are the same game's other mods (Lower Leagues & Academies and the like) */
async function find(roots = steamRoots()) { const libs = await libraries(roots), items = [], apps = new Set(); let game = false; const take = async d => { try { const st = await fsp.stat(path.join(d, "wlf-mod.json")); if (!st.isFile()) return false; if (!items.includes(d)) items.push(d); return true; } catch (e) { return false; } };
  for (const lib of libs) { const S = path.join(lib, "steamapps"), C = path.join(S, "workshop", "content"); for (const e of await ls(S)) if (/^appmanifest_\d+\.acf$/.test(e.name)) { try { const m = parseVdf(await fsp.readFile(path.join(S, e.name), "utf8")), a = low(m, "appstate"); if (/^world league football\b/i.test(low(a, "name") || "")) { game = true; apps.add(String(low(a, "appid"))); } } catch (x) {} }
    for (const a of await ls(C)) if (a.isDirectory() && /^\d+$/.test(a.name) && await take(path.join(C, a.name, WLF))) { apps.add(a.name); game = true; } }
  for (const lib of libs) for (const a of apps) { if (!/^\d+$/.test(a)) continue; const d = path.join(lib, "steamapps", "workshop", "content", a); let n = 0; for (const e of await ls(d)) if (e.isDirectory() && /^\d+$/.test(e.name) && n++ < 500) await take(path.join(d, e.name)); }
  return { steam: libs.length > 0, game, items }; }
module.exports = { WLF, parseVdf, steamRoots, libraries, find };
