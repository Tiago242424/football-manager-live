// Desktop shell. The game is the same index.html as the website, read from this folder over app://game, so it opens at once and without a browser around it.
// The page has no access to the computer: it can only ask for the few things in preload.js, and each request is checked here.
"use strict";
const { app, BrowserWindow, Menu, clipboard, dialog, ipcMain, net, protocol, shell, screen } = require("electron");
const fs = require("fs"), fsp = fs.promises, path = require("path"), { pathToFileURL } = require("url");
const ROOT = path.join(__dirname, "game"), HOME = "app://game/index.html", BUILD = (() => { try { return JSON.parse(fs.readFileSync(path.join(ROOT, "build.json"), "utf8")); } catch (e) { return { version: app.getVersion(), rules: 0 }; } })();
if (process.env.FML_USERDATA) app.setPath("userData", process.env.FML_USERDATA);   // tests keep their own profile
const U = app.getPath("userData"), PREFS = path.join(U, "window.json"), MODS = path.join(U, "mods"), LOG = path.join(U, "log.txt");
const log = t => { try { if (fs.existsSync(LOG) && fs.statSync(LOG).size > 5e5) fs.renameSync(LOG, LOG + ".old"); fs.mkdirSync(U, { recursive: true }); fs.appendFileSync(LOG, new Date().toISOString() + " " + t + "\n"); } catch (e) {} };
const steam = require("./steamlink").connect(log);
if (steam.relaunch) app.exit(0);
if (!app.requestSingleInstanceLock()) app.exit(0);
protocol.registerSchemesAsPrivileged([{ scheme: "app", privileges: { standard: true, secure: true, supportFetchAPI: true, stream: true, codeCache: true } }]);
app.commandLine.appendSwitch("disable-component-update");   // the game itself never asks Google for anything
let win = null, prefs = { w: 1440, h: 900, full: true, zoom: 1 }; try { Object.assign(prefs, JSON.parse(fs.readFileSync(PREFS, "utf8"))); } catch (e) {}
const keep = () => { try { fs.mkdirSync(U, { recursive: true }); fs.writeFileSync(PREFS, JSON.stringify(prefs)); } catch (e) {} };

const HOSTS = (() => { try { const m = /url:\s*"(https:\/\/[^"]+)"/.exec(fs.readFileSync(path.join(ROOT, "config.js"), "utf8")); const h = new URL(m[1]).host; return [`https://${h}`, `wss://${h}`]; } catch (e) { return []; } })();
const CSP = `default-src 'self'; script-src 'self' 'unsafe-inline' blob:; worker-src 'self' blob:; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self' data:; media-src 'self' data: blob:; connect-src 'self' data: blob: ${HOSTS.join(" ")} https://api.github.com https://raw.githubusercontent.com; object-src 'none'; base-uri 'self'; form-action 'none'; frame-src 'none'`;

// ---------- mods: folders the player put in Mods, and what he subscribed to on the Workshop ----------
const OKFILE = /\.(json|png|jpe?g|webp|txt|md)$/i, found = new Map();
async function modInfo(dir, source) { for (const f of ["wlf-mod.json", "manifest.json"]) { try { const p = path.join(dir, f), st = await fsp.stat(p); if (st.size > 1e6) continue; const m = JSON.parse(await fsp.readFile(p, "utf8")); if (m.format !== "wlf-mod" && m.format !== "fml-mod") continue; const real = await fsp.realpath(dir), id = Buffer.from(real).toString("base64url").slice(-40); found.set(id, real); const s = (v, n) => String(v == null ? "" : v).slice(0, n); return { id, name: s(m.name, 120) || path.basename(dir), author: s(m.author, 80), version: s(m.modVersion || m.version, 20), source }; } catch (e) {} } return null; }
async function modList() { found.clear(); await fsp.mkdir(MODS, { recursive: true }); const out = [], seen = new Set(), look = async (d, src, deep) => { const m = await modInfo(d, src); if (m) { if (!seen.has(m.id)) { seen.add(m.id); out.push(m); } return; } if (deep > 0) for (const e of await fsp.readdir(d, { withFileTypes: true }).catch(() => [])) if (e.isDirectory()) await look(path.join(d, e.name), src, deep - 1); };
  await look(MODS, "folder", 2); for (const d of steam.workshop()) await look(d, "workshop", 1); return out.sort((a, b) => a.name.localeCompare(b.name)); }
async function modFiles(id) { const root = found.get(String(id)); if (!root) throw new Error("unknown mod"); const out = [], walk = async (d, rel, n) => { if (n > 6) return; for (const e of await fsp.readdir(d, { withFileTypes: true })) { if (e.isDirectory()) await walk(path.join(d, e.name), rel + e.name + "/", n + 1); else if (e.isFile() && OKFILE.test(e.name)) { out.push(rel + e.name); if (out.length > 250000) throw new Error("too many files"); } } }; await walk(root, "", 0); return out; }
const inside = (root, p) => p === root || p.startsWith(root + path.sep);
async function serve(req) {
  const u = new URL(req.url); if (u.host !== "game" || req.method !== "GET" && req.method !== "HEAD") return new Response("", { status: 403 }); let rel; try { rel = decodeURIComponent(u.pathname).replace(/^\/+/, "") || "index.html"; } catch (e) { return new Response("", { status: 400 }); } if (rel.includes("\0")) return new Response("", { status: 400 });
  let root = ROOT; const m = /^__mod\/([\w-]+)\/(.+)$/.exec(rel); if (m) { root = found.get(m[1]); rel = m[2]; if (!root || !OKFILE.test(rel)) return new Response("", { status: 404 }); }
  let p = path.normalize(path.join(root, rel)); if (!inside(root, p)) return new Response("", { status: 403 });
  try { if (m) { p = await fsp.realpath(p); if (!inside(root, p)) return new Response("", { status: 403 }); } const r = await net.fetch(pathToFileURL(p).toString()); const h = new Headers(r.headers); h.set("X-Content-Type-Options", "nosniff"); if (/\.html$/.test(p)) h.set("Content-Security-Policy", CSP); return new Response(r.body, { status: 200, headers: h }); } catch (e) { return new Response("", { status: 404 }); }
}

// ---------- is this copy too old for the league? The website carries the rules number that the server plays by. ----------
async function checkRules() { const src = process.env.FML_RULES_URL || (BUILD.live ? BUILD.live.replace(/\/$/, "") + "/build.json" : ""); if (!src || !win) return; try { const r = await net.fetch(src, { cache: "no-store", signal: AbortSignal.timeout(8000) }); if (!r.ok) return; const j = await r.json(); if (Number.isInteger(j.rules) && j.rules > BUILD.rules && win) { log(`rules ${BUILD.rules}, league ${j.rules}`); win.webContents.send("dk:stale", { mine: BUILD.rules, live: j.rules }); } } catch (e) { log("rules check: " + e.message); } }

function open() {
  const d = screen.getPrimaryDisplay().workAreaSize; win = new BrowserWindow({ width: Math.min(prefs.w, d.width), height: Math.min(prefs.h, d.height), minWidth: 1024, minHeight: 640, fullscreen: !!prefs.full, show: false, backgroundColor: "#0b0f12", title: require("./package.json").productName, icon: path.join(ROOT, "icon-512.png"), autoHideMenuBar: true,
    webPreferences: { preload: path.join(__dirname, "preload.js"), contextIsolation: true, sandbox: true, nodeIntegration: false, webviewTag: false, spellcheck: false, additionalArguments: ["--fml=" + Buffer.from(JSON.stringify({ platform: process.platform, steam: steam.on, name: steam.name, zoom: prefs.zoom, fullscreen: !!prefs.full, version: BUILD.version })).toString("base64")] } });
  const W = win.webContents; win.once("ready-to-show", () => { win.show(); W.setZoomFactor(prefs.zoom || 1); });
  W.on("did-finish-load", () => { W.setZoomFactor(prefs.zoom || 1); checkRules(); }); W.setVisualZoomLevelLimits(1, 1).catch(() => {});
  W.setWindowOpenHandler(({ url }) => { if (/^https:\/\//.test(url)) shell.openExternal(url); return { action: "deny" }; });
  for (const ev of ["will-navigate", "will-redirect"]) W.on(ev, (e, u) => { if (!String(u || e.url).startsWith("app://game/")) e.preventDefault(); });
  W.session.setPermissionRequestHandler((_, p, cb) => cb(["clipboard-sanitized-write", "fullscreen", "pointerLock"].includes(p)));
  for (const [ev, v] of [["enter-full-screen", true], ["leave-full-screen", false]]) win.on(ev, () => { prefs.full = v; keep(); W.send("dk:fullscreen", v); });
  win.on("close", () => { if (!win.isFullScreen()) { const b = win.getNormalBounds(); prefs.w = b.width; prefs.h = b.height; } keep(); }); win.on("closed", () => { win = null; });
  let fell = 0; W.on("render-process-gone", (_, x) => { log("page stopped: " + x.reason); if (x.reason === "clean-exit" || !win) return; if (++fell < 3) return W.reload(); dialog.showErrorBox("The game stopped", "Your club is safe on the league server. Start the game again.\n\nDetails: " + LOG); app.quit(); });
  W.on("unresponsive", () => log("page not responding")); W.loadURL(HOME);
}
const mine = e => win && e.senderFrame && e.senderFrame === win.webContents.mainFrame && e.senderFrame.url.startsWith("app://game/"), on = (k, f) => ipcMain.handle("dk:" + k, (e, ...a) => { if (!mine(e)) throw new Error("refused"); return f(...a); });
on("fullscreen", v => { win.setFullScreen(!!v); return !!v; }); on("zoom", v => { prefs.zoom = Math.min(1.5, Math.max(.75, +v || 1)); win.webContents.setZoomFactor(prefs.zoom); keep(); return prefs.zoom; });
on("quit", () => { app.quit(); }); on("copy", t => { clipboard.writeText(String(t).slice(0, 20000)); }); on("achieve", n => { if (/^[A-Z0-9_]{3,40}$/.test(n)) steam.achieve(n); }); on("keyboard", r => { if (r && Number.isFinite(r.x)) steam.keyboard(r); });
on("mods.list", modList); on("mods.files", modFiles); on("mods.open", async () => { await fsp.mkdir(MODS, { recursive: true }); return shell.openPath(MODS); });

process.on("uncaughtException", e => log("main: " + (e.stack || e))); app.on("second-instance", () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } }); app.on("window-all-closed", () => app.quit()); app.on("web-contents-created", (_, c) => c.on("will-attach-webview", e => e.preventDefault()));
app.whenReady().then(() => { if (process.platform === "darwin") Menu.setApplicationMenu(Menu.buildFromTemplate([{ role: "appMenu" }, { role: "editMenu" }, { role: "windowMenu" }])); else Menu.setApplicationMenu(null); protocol.handle("app", serve); open(); setInterval(checkRules, 15 * 60000); });
