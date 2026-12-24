// Headless shim: runs the game's own script with no DOM, feeds it a world's event rows, and reads econ() out.
// Used by the Supabase Edge Function fml-econ and by tests. Nothing here changes a rule: every number comes from index.html's code.
const noop = () => {};
let MAIN = "", SIMSRC = "";
// load the game's code from index.html text (the Edge Function fetches the live page, so it always runs the code browsers run)
export function load(html) { const sim = html.match(/<script id="simsrc" type="text\/plain">([\s\S]*?)<\/script>/), main = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]).find(b => b.includes("window.__online = Online;"));
  if (!sim || !main) throw new Error("index.html: game script not found"); MAIN = main; SIMSRC = sim[1]; return srcHash(MAIN); }
export function srcHash(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return (h >>> 0).toString(16); }
export const loaded = () => !!MAIN;
function fakeEl() { const f = function () { return P; }; const P = new Proxy(f, {
  get(_, k) { if (k === Symbol.toPrimitive) return h => h === "number" ? 0 : ""; if (k === Symbol.iterator) return function* () {}; if (k === "length" || k === "childElementCount") return 0;
    if (k === "then") return undefined; if (k === "textContent") return k === "textContent" ? "" : P; if (k === "style" || k === "dataset" || k === "classList") return P;
    if (["querySelector", "getElementById", "closest"].includes(k)) return () => null; if (["querySelectorAll", "getElementsByTagName", "getElementsByClassName"].includes(k)) return () => [];
    if (k === "getBoundingClientRect") return () => ({ x: 0, y: 0, width: 0, height: 0, left: 0, top: 0, right: 0, bottom: 0 }); return P; },
  set() { return true; }, apply() { return P; }, construct() { return P; }, has() { return true; } }); return P; }
function memStore() { const m = new Map(); return { getItem: k => m.has(k) ? m.get(k) : null, setItem: (k, v) => m.set(k, String(v)), removeItem: k => m.delete(k), clear: () => m.clear(), key: i => [...m.keys()][i] ?? null, get length() { return m.size; } }; }
// a read-only stand-in for supabase-js: serves the given rows; every write is refused (the engine never writes)
function fakeSb(rows, onEnd) { const q = () => { const st = { gt: 0 }; const b = { select: () => b, eq: () => b, gt: (_, v) => { st.gt = v; return b; }, order: () => b, limit: n => { st.n = n; return b; },
    then: (ok, no) => { const data = rows.filter(r => r.id > st.gt).slice(0, st.n || 1000); if (data.length < (st.n || 1000) && onEnd) onEnd(); return Promise.resolve({ data, error: null }).then(ok, no); }, insert: () => Promise.resolve({ error: { message: "read-only engine" } }) }; return b; };
  return { from: q, channel: () => { const c = { on: () => c, subscribe: () => c, send: noop }; return c; }, removeChannel: noop, rpc: () => Promise.resolve({ data: null, error: null }),
    auth: { getSession: () => Promise.resolve({ data: { session: null } }), onAuthStateChange: () => ({ data: { subscription: { unsubscribe: noop } } }), signInAnonymously: () => Promise.resolve({ data: {}, error: null }) } }; }

export async function boot(rows, clock, code) {
  const hook = MAIN.includes("_connect: c =>"); let done = false;
  const el = fakeEl(), doc = new Proxy({}, { get(_, k) { if (k === "getElementById") return id => id === "simsrc" ? { textContent: SIMSRC } : el; if (k === "querySelector") return () => el;
      if (k === "querySelectorAll") return () => []; if (k === "cookie" || k === "title" || k === "visibilityState") return k === "visibilityState" ? "hidden" : ""; if (k === "readyState") return "complete"; return el; }, set() { return true; } });
  const realNow = Date.now, D = function (...a) { return a.length ? new Date(...a) : new Date(clock()); }; Object.setPrototypeOf(D, Date); D.prototype = Date.prototype; D.now = () => clock(); D.UTC = Date.UTC; D.parse = Date.parse;
  const own = { IC: () => "", document: doc, localStorage: memStore(), sessionStorage: memStore(), location: { search: hook ? "" : "?settle=" + code, hash: "", href: "http://engine/", pathname: "/", host: "engine", origin: "http://engine", reload: noop, replace: noop },
    navigator: { userAgent: "fml-engine", language: "en", languages: ["en"], onLine: true, maxTouchPoints: 0, hardwareConcurrency: 1, clipboard: {}, vibrate: noop }, history: { replaceState: noop, pushState: noop },
    setInterval: () => 0, clearInterval: noop, setTimeout: () => 0, clearTimeout: noop, requestAnimationFrame: () => 0, cancelAnimationFrame: noop, requestIdleCallback: () => 0,
    addEventListener: noop, removeEventListener: noop, dispatchEvent: noop, matchMedia: () => ({ matches: false, addEventListener: noop, addListener: noop }), getComputedStyle: () => el, innerWidth: 1280, innerHeight: 900, devicePixelRatio: 1,
    Date: D, alert: noop, confirm: () => false, prompt: () => null, scrollTo: noop, Worker: hook ? undefined : function () { return { postMessage: noop, terminate: noop, addEventListener: noop, set onmessage(v) {}, set onerror(v) {} }; }, indexedDB: undefined, Image: function () { return el; }, Audio: function () { return el; }, AudioContext: undefined, webkitAudioContext: undefined,
    ResizeObserver: function () { return { observe: noop, disconnect: noop, unobserve: noop }; }, IntersectionObserver: function () { return { observe: noop, disconnect: noop }; }, MutationObserver: function () { return { observe: noop, disconnect: noop }; },
    HTMLElement: function () {}, Element: function () {}, Node: function () {}, CustomEvent: function () {}, Event: function () {}, Blob: function () {}, URL: Object.assign(function (u) { return new URL(u, "http://engine/"); }, { createObjectURL: () => "", revokeObjectURL: noop }),
    fetch: () => Promise.reject(new Error("offline engine")), FML_CONFIG: { url: "http://engine", key: "engine" }, supabase: { createClient: () => fakeSb(rows, () => { done = true; }) }, echarts: undefined, THREE: undefined, console: { log: noop, warn: noop, error: noop, info: noop, debug: noop } };
  const G = new Proxy(own, { has: (o, k) => typeof k === "string" && (k in o || !(k in globalThis)), get: (o, k) => k === "window" || k === "self" || k === "globalThis" || k === "top" || k === "parent" ? G : k in o ? o[k] : k in globalThis ? globalThis[k] : undefined,
    set: (o, k, v) => { o[k] = v; return true; } });
  own.window = G;
  const NEAR = "Math,Number,Object,Array,Set,Map,WeakMap,String,Boolean,JSON,RegExp,Symbol,Promise,parseFloat,parseInt,isNaN,isFinite,Infinity,NaN,undefined";   // the language's own names sit next to the code: looked up through the sandbox they cost more than the whole league (2.5 million times "Math")
  new Function("G", NEAR.replace(",undefined", ""), "with (G) { (function (" + NEAR + ") {\n" + MAIN + "\n}).call(G, " + NEAR.replace(",undefined", "") + "); }")(G, Math, Number, Object, Array, Set, Map, WeakMap, String, Boolean, JSON, RegExp, Symbol, Promise, parseFloat, parseInt, isNaN, isFinite, Infinity, NaN);
  if (!hook) { for (let i = 0; i < 200 && !done; i++) await new Promise(r => globalThis.setTimeout(r, 0)); for (let i = 0; i < 20; i++) await new Promise(r => globalThis.setTimeout(r, 0)); }
  return { G, hook };
}

// replay a world: rows = [{ id, world, data, created_at }] ordered by id; returns the econ() state at time t (defaults to the last row's time)
export async function replay(code, rows, t) {
  const at = t ?? Math.max(0, ...rows.map(r => Date.parse(r.created_at))); const { G, hook } = await boot(rows, () => at, code), O = G.__online;
  if (hook) await O._connect(code); return { O, E: O.econ(at), world: O._world(), at, hook };
}

// a compact, order-stable summary of the economy: what the state tables hold and what the parity test hashes
export function summary(E, W, at) { const nC = W.clubs.length, r = v => Math.round(v);
  const clubs = W.clubs.map((c, i) => ({ club: i, name: c.name, cash: r(E.cash[i]), squad: (E.squads[i] || []).slice().sort((a, b) => a - b), wageBill: r((E.squads[i] || []).reduce((s, id) => s + (E.wage[id] || 0), 0)),
    rep: E.rep ? +(+E.rep[i] || 0).toFixed(4) : null, fac: E.fac ? E.fac[i] : null, stadium: typeof E.stadium === "function" ? E.stadium(i) : null }));
  const players = Object.keys(E.owner).map(Number).sort((a, b) => a - b).map(pid => ({ pid, owner: E.owner[pid], wage: r(E.wage[pid] || 0), cend: E.cend[pid] ?? null, value: E.players[pid] && E.valueOf ? r(E.valueOf(pid)) : null }));
  const transfers = (E.log || []).map(x => ({ at: x.t, pid: x.pid, from: x.from, to: x.to, fee: r(x.price || 0), kind: x.kind || "transfer" }));
  const ledger = (E.ledger || []).map(x => ({ at: x.t, club: x.club, amount: r(x.amt), label: x.why, kind: x.kind || "" }));
  return { at, nC, clubs, players, transfers, ledger }; }
export function stateHash(sum) { const s = JSON.stringify(sum); let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return (h >>> 0).toString(16) + ":" + s.length; }
