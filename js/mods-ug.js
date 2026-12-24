/* mods-ug.js: reads a World League Football mod ("wlf-mod", docs/research/ugandali-format.md). Runs in the mod worker (js/mods-worker.js), so the menus never wait for it.
   The rules are the ones FMUg has always used; here they read a list of files instead of holding them: { list: [path], json(path) -> object or null }. Nothing of any mod is in this file. */
((root, make) => { if (typeof module === "object" && module.exports) module.exports = make(); else root.FMUgRead = make(); })(typeof self !== "undefined" ? self : globalThis, () => {
  "use strict";
    const txt = (v, n) => String(v == null ? "" : v).replace(/[<>&"]/g, "").trim().slice(0, n);
    const c99 = v => Math.max(1, Math.min(99, Math.round(+v || 0)));
    // the mod's roles (FM-style codes) to the game's positions
    const ROLE = { GK: "GK", DC: "CB", CB: "CB", DL: "LB", DR: "RB", WB: "LWB", WBL: "LWB", WBR: "RWB", DM: "DM", DMC: "DM", MC: "CM", CM: "CM", ML: "LM", LM: "LM", MR: "RM", RM: "RM", AMC: "AM", AM: "AM", AML: "LW", LW: "LW", AMR: "RW", RW: "RW", ST: "ST", FW: "ST", DF: "CB", MF: "CM" };
    const grp = p => p === "GK" ? "GK" : /B$/.test(p) ? "DEF" : /M$/.test(p) ? "MID" : "ATT";
    // the mod's 1-99 abilities, named as the EA dataset columns so Sim.FMA.fromRow turns them into the game's 1-20 attributes
    const EA = { attacking_crossing: "crossing", skill_dribbling: "dribbling", attacking_finishing: "finishing", skill_ball_control: "firstTouch|technique", skill_fk_accuracy: "freeKick", attacking_heading_accuracy: "heading|aerial",
      power_long_shots: "longShots", power_strength: "strength", defending_marking_awareness: "marking", attacking_short_passing: "passing", mentality_penalties: "penalty", defending_standing_tackle: "tackling", mentality_aggression: "aggression",
      mentality_interceptions: "positioning|decisions", mentality_composure: "composure", mentality_vision: "vision", power_stamina: "stamina", movement_acceleration: "accel", movement_agility: "agility|accel", movement_balance: "agility|strength",
      power_jumping: "jumping|aerial", movement_sprint_speed: "pace", mentality_positioning: "offBall", skill_curve: "freeKick|crossing", skill_moves: "dribbling", goalkeeping_diving: "oneOnOnes|reflexes", goalkeeping_positioning: "gkPositioning|commandOfArea",
      goalkeeping_speed: "pace", goalkeeping_handling: "handling", goalkeeping_kicking: "kicking", goalkeeping_reflexes: "reflexes" };
    const avg = (...v) => { const L = v.filter(x => Number.isFinite(x)); return L.length ? L.reduce((s, x) => s + x, 0) / L.length : null; };
    function ratingsOf(V, ovr, pos) { const v = k => { for (const x of k.split("|")) if (Number.isFinite(V[x])) return V[x]; return null; }, gk = pos === "GK";
      const six = gk ? [["DIV", avg(v("oneOnOnes"), v("reflexes"))], ["HAN", v("handling")], ["KIC", v("kicking")], ["REF", v("reflexes")], ["SPD", avg(v("pace"), v("accel"))], ["POS", v("gkPositioning")]]
        : [["PAC", avg(v("pace"), v("accel"))], ["SHO", avg(v("finishing"), v("longShots"))], ["PAS", avg(v("passing"), v("vision"), v("crossing"))], ["DRI", avg(v("dribbling"), v("technique"))], ["DEF", avg(v("tackling"), v("marking"))], ["PHY", avg(v("strength"), v("stamina"), v("aggression"))]];
      const full = six.every(x => x[1] != null), out = { six: six.map(([l, x]) => [l, c99(x == null ? ovr : x)]), fm: null };
      if (full) { const get = (...ks) => { for (const k of ks) if (EA[k]) { const x = v(EA[k]); if (x != null) return x; } return null; }; try { out.fm = Sim.FMA.fromRow(get, true); } catch (x) {} }
      return out; }
    const DEF = { name: "World League Football mod" }, txtLong = (v, n) => String(v == null ? "" : v).slice(0, n), stemOf = p => p.split("/").pop().replace(/\.[^.]+$/, "");
    const roots = (list, first) => list.filter(p => /(^|\/)wlf-mod\.json$/.test(p)).map(p => p.replace(/wlf-mod\.json$/, "")).sort((a, b) => (b === first) - (a === first) || a.length - b.length || (a < b ? -1 : 1)).slice(0, 12);
    // main mod first (the one that carries data/squads.json), then expansions such as "Lower Leagues & Academies"
    async function parse(src, progress) { progress = progress || (() => {}); const list = src.list, has = new Set(list), R = roots(list, src.first); if (!R.length) return { err: "This folder has no wlf-mod.json: pick the mod's own folder." };
      const readJSON = (r, rel) => has.has(r + rel) ? src.json(r + rel) : null, mods = [], W = { clubs: {}, leagues: {}, players: {}, cups: {}, add: [], move: [], remove: [] }, SQ = {}, AP = {}, VAL = {}, WAG = {}, HIST = [];
      for (const r of R) { const man = await readJSON(r, "wlf-mod.json"); if (!man || man.format !== "wlf-mod") continue;
        mods.push({ id: txt(man.id, 60), name: String(man.name || DEF.name).slice(0, 120), author: String(man.author || "").slice(0, 80), version: String(man.modVersion || man.version || "").slice(0, 20), description: String(man.description || "").slice(0, 4000) });
        progress("Reading " + (man.name || "the mod") + ": world"); const w = await readJSON(r, "world.json");
        if (w) { for (const k of ["clubs", "leagues", "players"]) for (const id in w[k] || {}) { const o = w[k][id], was = W[k][id]; W[k][id] = was && o && typeof was === "object" && typeof o === "object" ? Object.assign({}, was, o) : o; } Object.assign(W.cups, w.cups || {}, w.leagues || {}); const s = w.squads || {}; for (const k of ["add", "move", "remove"]) if (Array.isArray(s[k])) for (const x of s[k]) W[k].push(x); }
        progress("Reading squads"); Object.assign(SQ, (await readJSON(r, "data/squads.json")) || {});
        progress("Reading ratings"); const ap = await readJSON(r, "data/abilityProfiles.json"); if (ap && ap.players) Object.assign(AP, ap.players);
        const va = await readJSON(r, "data/values.json"); if (va && va.values) Object.assign(VAL, va.values); const wa = await readJSON(r, "data/wages.json"); if (wa && wa.wages) Object.assign(WAG, wa.wages);
        progress("Reading history"); const wh = await readJSON(r, "data/worldHistory.json"); if (wh && wh.l && wh.c) HIST.push(wh); }
      if (!mods.length) return { err: "The wlf-mod.json in this folder is not a World League Football mod." };
      // squads: base, then the mod's remove / move / add
      progress("Building squads"); const at = new Map();
      for (const c in SQ) if (Array.isArray(SQ[c])) for (const p of SQ[c]) if (p && typeof p.id === "string") at.set(p.id, [c, p]);
      for (const m of W.move) if (m && at.has(m.player)) at.set(m.player, [m.to, at.get(m.player)[1]]);
      for (const p of W.add) if (p && p.id && p.club) at.set(p.id, [p.club, p]);
      for (const id of W.remove) at.delete(id);
      const byClub = new Map(); for (const [id, [c, p]] of at) { if (/^nt_/.test(c)) continue; const o = W.players[id] || {}, P = Object.assign({}, p, o), A = AP[id] || {}, prof = (A.abilityProfile || {});
        const V = Object.assign({}, prof.values || {}, prof.components || {}, p.abilities || {}, p.components || {}, o.abilities || {}, o.components || {}), pos = ROLE[String(P.role || P.position || "").toUpperCase()] || "CM";
        const ovr = c99(o.rating != null ? o.rating : A.rating != null ? A.rating : P.rating != null ? P.rating : 50), RT = ratingsOf(V, ovr, pos);
        const row = { id, n: txt(P.name || [P.firstName, P.lastName].filter(Boolean).join(" "), 40), ln: "", ovr, pot: c99(o.potential || A.potential || P.potential || ovr), pos, g: grp(pos), six: RT.six, fm: RT.fm, cid: c, age: Math.round(+P.age) || 0, nat: txt(P.nationality, 3).toUpperCase(), val: +VAL[id] || 0, wage: +WAG[id] || 0 };
        if (row.n.length < 2) continue; if (!byClub.has(c)) byClub.set(c, []); byClub.get(c).push(row); }
      // clubs to leagues (the mod does not list members): country from history, else the squad's main nationality; tiers by squad strength
      progress("Placing clubs in leagues"); const cn = new Map();
      for (const wh of HIST) for (const lg in wh.l) { const cc = lg.split("_")[1]; for (const r of (wh.l[lg].r || [])) for (const i of r.slice(1)) { const c = wh.c[i]; if (!c) continue; const m = cn.get(c) || {}; m[cc] = (m[cc] || 0) + 1; cn.set(c, m); } }
      const top = m => Object.entries(m).sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1))[0][0];
      const reserve = n => /(\sB|\sII|\sU-?\d\d|\sSub-?\d\d|\sYouth|\sAcademy|\sReserves?|\sJuniors?)$/i.test(n);
      const clubs = {}, byCountry = new Map();
      for (const [c, L] of byClub) { const W0 = W.clubs[c] || {}, nm = txt(W0.name || c, 40), nats = {}; L.forEach(r => { if (r.nat) nats[r.nat] = (nats[r.nat] || 0) + 1; });
        const cc = cn.has(c) ? top(cn.get(c)) : Object.keys(nats).length ? top(nats).toLowerCase() : "", best = L.map(r => r.ovr).sort((a, b) => b - a).slice(0, 16), str = best.reduce((s, x) => s + x, 0) / Math.max(1, best.length);
        const hex = v => /^#[0-9a-f]{6}$/i.test(v || "") ? v : null;
        clubs[c] = { n: nm, s: txt(W0.shortName, 3).toUpperCase().replace(/[^A-Z0-9]/g, ""), a: hex(W0.primaryColor), b: hex(W0.secondaryColor), cc, str: Math.round(str * 10) / 10, res: reserve(nm), lg: "" };
        if (!byCountry.has(cc)) byCountry.set(cc, []); byCountry.get(cc).push(c); }
      const SIZE = { eng: [20, 24, 24, 24], esp: [20, 22], ita: [20, 20], ger: [18, 18, 20], fra: [18, 18], bra: [20, 20], ned: [18, 20], sco: [12, 10], bel: [16, 16], aut: [12, 16], sui: [12, 10], den: [12, 12] };
      const leagues = {}; for (const id in W.leagues) leagues[id] = { id, name: txt(W.leagues[id].name, 60), clubs: [] };
      for (const [cc, L] of byCountry) { if (!cc) continue; L.sort((a, b) => (clubs[a].res - clubs[b].res) || clubs[b].str - clubs[a].str || (a < b ? -1 : 1)); let k = 0;
        for (let t = 1; t <= 6 && k < L.length; t++) { const id = "nat_" + cc + (t === 1 ? "" : "_" + t); if (!leagues[id]) break; const n = (SIZE[cc] || [])[t - 1] || 18;
          for (const c of L.slice(k, k + n)) { clubs[c].lg = id; leagues[id].clubs.push(c); } k += n; } }
      const lgList = Object.values(leagues).filter(x => x.clubs.length), rows = {}; let nPlayers = 0;
      for (const [c, L] of byClub) { const C = clubs[c]; for (const r of L) { r.club = C.n; r.lgId = C.lg; r.lg = C.lg ? leagues[C.lg].name : ""; } if (C.lg) { (rows[C.lg] = rows[C.lg] || []).push(...L); nPlayers += L.length; } }
      // images: faces/p_*.{webp,jpg,png}; club crests c_*; league logos named by league id
      const IMG = /\.(png|jpe?g|webp)$/i, faceF = [], logoF = [];
      for (const p of list) { if (!IMG.test(p)) continue; const s = stemOf(p), f = p; if (/(^|\/)trophies\//i.test(p)) { if (s === "eur1" || /^[a-z]{3}_cup$/.test(s) || leagues[s]) logoF.push(["trophy-" + s, f]); continue; } if (/(^|\/)balls\//i.test(p)) continue; if (/(^|\/)league-logos\//i.test(p) && /^(eur1|eur1\.board|[a-z]{3}_cup)$/.test(s)) { logoF.push([s, f]); continue; } if (/(^|\/)faces\//i.test(p) && /^p_[0-9a-f]+$/i.test(s)) faceF.push([s, f]); else if (/^c_[0-9a-f]+$/i.test(s) && clubs[s]) logoF.push([s, f]); else if (leagues[s] && leagues[s].clubs.length) logoF.push([s, f]); }
      // brands/<country>.json: { key: { name, sector } }, the picture is logos/brand-<key>.webp. The league's own countries and the worldwide ones
      const brands = [], BC = ["POR", "ENG", "ESP", "ITA", "GER", "FRA", "NED", "BEL", "BRA", "GLOBAL"], pics = new Map(); for (const p of list) { const m = /(^|\/)(brand-[a-z0-9-]{2,60})\.(webp|png|jpe?g)$/i.exec(p); if (m) pics.set(m[2].toLowerCase(), p); }
      for (const r of R) for (const cc of BC) { const B = await readJSON(r, "brands/" + cc + ".json"); if (B) for (const k of Object.keys(B).slice(0, 80)) { const id = "brand-" + k.toLowerCase(), b = B[k]; if (b && pics.has(id) && !brands.some(x => x[0] === k.toLowerCase())) { brands.push([k.toLowerCase(), txt(b.name, 30), txt(b.sector, 20), cc]); logoF.push([id, pics.get(id)]); } } }
      // what the mod calls the cups: its own words for the European one, its world file for each country's
      const comps = {}; for (const r of R) { const T = await readJSON(r, "text/en.json"), n = T && txt(T["cup.continental.EUR1"], 30); if (n) comps.eur1 = n; } for (const k in W.cups) if (/^[a-z]{3}_cup$/.test(k)) { const n = txt((W.cups[k] || {}).name, 30); if (n) comps[k] = n; }
      return { mods, clubs, brands, comps, cup: cupName(W.cups), leagues: lgList.map(x => ({ id: x.id, name: x.name, clubs: x.clubs.slice() })), rows, nPlayers, faceF, logoF }; }
    // what the mod itself calls the continent's first cup, if it says so. Shown on this device only; the game has its own name for it
    function cupName(L) { const of = k => txt(typeof L[k] === "string" ? L[k] : (L[k] || {}).name, 40), K = Object.keys(L || {}).filter(k => !/^nat_/.test(k) && of(k)), hit = K.find(k => /^uefa\W+champions\b/i.test(of(k))) || K.find(k => /^champions\b/i.test(of(k)) && !/women|youth|u-?19/i.test(of(k))) || K.find(k => /^(con|cont|uefa|eur|europe|continental)[_-]?(ucl|cl|c?1|champions?)$/i.test(k)); return hit ? of(hit).replace(/^uefa\s+/i, "") : ""; }
    // a sensible league to start with: the first division of the manager's own country when the mod has a full one, else the strongest first division
    function pick(leagues, clubs, cc) { const full = leagues.filter(l => l.clubs.length >= 10), str = l => { const v = l.clubs.map(c => (clubs[c] || {}).str || 0).sort((a, b) => b - a).slice(0, 12); return v.reduce((s, x) => s + x, 0) / Math.max(1, v.length); };
      for (const c of cc || []) { const l = full.find(x => x.id === "nat_" + c); if (l) return l.id; } const top = full.filter(l => !/_\d$/.test(l.id)).sort((a, b) => str(b) - str(a))[0] || full[0] || leagues[0]; return top ? top.id : ""; }
    // The hundred clubs of the game's world: the league the player chose, then the strongest first divisions, 20 clubs each. A league of 18 is filled from the division below it in its own country.
    // rows(id) gives the players of one league, now or later. Used twice with the same answer: by the game to build the world, and by the worker to copy those clubs' pictures first.
    // -> { groups: [{ id, name, clubs: [[club, league], ...] }], abroad: { ESP: [club, ...] }, of: { club: [its players, best first] }, leagues: [the leagues that were read] }
    const LAND = { ESP: 6, ITA: 6, ENG: 6, GER: 6, FRA: 6, NED: 4, BEL: 4, TUR: 4, SCO: 2, AUT: 2, GRE: 2 };   // the countries of the continental cup and how many clubs each can send
    async function world(leagues, clubs, lg, rows) { const by = new Map(leagues.map(l => [l.id, l])), land = id => id.replace(/_\d$/, ""), tier = id => +((/_(\d)$/.exec(id) || [0, 1])[1]), S = c => (clubs[c] || {}).str || 0, avg = l => { const v = l.clubs.map(S).sort((a, b) => b - a).slice(0, 12); return v.reduce((s, x) => s + x, 0) / Math.max(1, v.length); };
      const of = {}, read = new Set(), used = new Set(); async function load(id) { if (read.has(id)) return; read.add(id); for (const r of await rows(id) || []) (of[r.cid] = of[r.cid] || []).push(r); for (const c of (by.get(id) || { clubs: [] }).clubs) if (of[c]) of[c].sort((a, b) => b.ovr - a.ovr || (a.id < b.id ? -1 : 1)); }
      const rank = L => L.map(l => [avg(l), l]).sort((a, b) => b[0] - a[0] || (a[1].id < b[1].id ? -1 : 1)).map(x => x[1]), other = leagues.filter(l => l.id !== lg && l.clubs.length), big = l => tier(l.id) === 1 && l.clubs.length >= 10;
      const order = [by.get(lg)].concat(rank(other.filter(big)), rank(other.filter(l => !big(l)))).filter(Boolean), groups = [];
      for (const l of order) { if (groups.length >= 5) break; const G = []; for (let t = tier(l.id), id = l.id; G.length < 20 && by.has(id) && t < 8; id = land(l.id) + "_" + (++t)) { await load(id); for (const c of by.get(id).clubs) if (G.length < 20 && !used.has(c) && (of[c] || []).length >= 18) { G.push([c, id]); used.add(c); } } if (G.length) groups.push({ id: l.id, name: l.name, clubs: G }); }
      for (const G of groups) for (const l of order) { if (G.clubs.length >= 20) break; await load(l.id); for (const c of l.clubs) if (G.clubs.length < 20 && !used.has(c) && !(clubs[c] || {}).res && (of[c] || []).length >= 18) { G.clubs.push([c, l.id]); used.add(c); } }   // a country with too few clubs: the best that are left join its group
      const abroad = {}; for (const cc in LAND) { const L = []; for (let t = 1, id = "nat_" + AWAY[cc]; L.length < LAND[cc] && by.has(id) && t < 5; id = "nat_" + AWAY[cc] + "_" + (++t)) { await load(id); for (const c of by.get(id).clubs) if (L.length < LAND[cc] && !used.has(c) && !(clubs[c] || {}).res && (of[c] || []).length >= 16) { L.push(c); used.add(c); } } if (L.length) abroad[cc] = L; }
      return { groups, abroad, of, leagues: [...read] }; }
    const AWAY = { ESP: "esp", ITA: "ita", ENG: "eng", GER: "ger", FRA: "fra", NED: "ned", BEL: "bel", TUR: "tur", SCO: "sco", AUT: "aut", GRE: "gre" };
    // the players a club brings: enough for every position, then the best of the rest
    function squadOf(L, n, need) { const got = new Set(), q = Object.assign({ GK: 3, DEF: 8, MID: 7, ATT: 5 }, need); for (const g in q) for (const r of L.filter(r => r.g === g).slice(0, q[g])) got.add(r); for (const r of L) { if (got.size >= n) break; got.add(r); } return L.filter(r => got.has(r)); }
    // 70,000 picture names as a few strings: every folder and ending once, then the ids
    function pack(L) { const G = new Map(); for (const [id, p] of L) { const k = p.slice(0, p.lastIndexOf("/") + 1) + "*" + p.slice(p.lastIndexOf(".")); if (p.split("/").pop() !== id + p.slice(p.lastIndexOf("."))) continue; if (!G.has(k)) G.set(k, []); G.get(k).push(id); } return [...G].map(([k, v]) => [k, v.join(",")]); }
    function unpack(P) { const m = new Map(); for (const [k, s] of P || []) if (s) for (const id of s.split(",")) if (!m.has(id)) m.set(id, k); return m; }
    return { parse, roots, pick, world, squadOf, pack, unpack };
});
