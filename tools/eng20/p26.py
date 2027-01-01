# engine 23 = engine 22 with the scoring brought down and the square pass that works. s25.js -> s26.js
full=open('s25.js',newline='').read(); cut=full.index('const CTX16 = {'); head,t=full[:cut],full[cut:]
def R(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:110]); t=t.replace(a,b)
R('  const E22 = (opts.engine || 2) >= 22,','  const E23 = (opts.engine || 2) >= 23, HA23 = K9("ha23", 2), HD23 = K9("hd23", 0.13), DL23 = K9("dl23", 0.6), LS23 = K9("lose23", 0.58), SPD23 = K9("spd23", 12.3);   // engine 23: calmer shooting, corners defended, headers under pressure are less exact, squaring it past the keeper\n  const E22 = (opts.engine || 2) >= 22,')
R('K9("fts22", 0.85)','K9("fts22", E23 ? 0.6 : 0.85)')
R('K9("ds22", 1)','K9("ds22", E23 ? 2.2 : 1)')
R('K9("chp22", 0.22)','K9("chp22", E23 ? 0.4 : 0.22)')
R('K9("wd22", 2.6)','K9("wd22", E23 ? 4.8 : 2.6)')
R('K9("spr22", 0.05)','K9("spr22", E23 ? -0.78 : 0.05)')
R('K9("ts22", 1.35)','K9("ts22", E23 ? 2.1 : 1.35)')
R("(rand() - 0.5) * 0.42 * (1 - (E3 ? 0.85 : 0.5) * f);","(rand() - 0.5) * 0.42 * (E23 ? HA23 : 1) * (1 - (E3 ? 0.85 : 0.5) * f);")
R("w.sq22 = 1; const pk = choose(o); if (pk &&",'''w.sq22 = 1; let pk = null; if (!E23) pk = choose(o);
      else { let bv = 0.8 * xgOf(o.x, o.y, o.team); for (const q of on(o.team)) { const L = dist(q, o); if (q === o || q.role === "GK" || L < 3.5 || L > 20 || (q.x - o.x) * d > 0.3) continue; const tx = q.x + q.vx * 0.5, ty = q.y + q.vy * 0.5, v = xgOf(tx, ty, o.team); if (v <= bv) continue; let cl = true; for (const e of on(1 - o.team)) { const u = clamp(((e.x - o.x) * (tx - o.x) + (e.y - o.y) * (ty - o.y)) / (L * L), 0, 1); if (hyp(o.x + (tx - o.x) * u - e.x, o.y + (ty - o.y) * u - e.y) < 1.5) { cl = false; break; } } if (cl) { bv = v; pk = { kind: "pass", q, tx, ty, L, ps: 0.88, u: 0, speed: 10 + L * 0.45, lofted: false }; } }
        if (pk && rand() < clamp(0.45 + 0.6 * f16(o, "tea"), 0.1, 0.9)) { s.x22.sq[o.team]++; s.owner = null; kick(o, undefined, pk); return true; } pk = null; }
      if (pk &&''')
R("const R = RCH9 + (E22","const R = RCH9 + (E23 && s.shot.head ? HD23 * clamp(hyp(p.x - players[s.shot.by].x, p.y - players[s.shot.by].y) - 2, 0, 9) : 0) + (E22")   # a header from further out gives the keeper time to get across
R('K9("jr22", 0.7)','K9("jr22", E23 ? 0.4 : 0.7)')
R("s.sp22 = { team, kind, ids: M.map(q => q.id), edge, sh, aim: R.aim, d, gx, far, drill: F0,","s.sp22 = { team, kind, ids: M.map(q => q.id), edge, sh, aim: R.aim, d, gx, far, drill: E23 ? 0.25 + (F0 - 0.25) * DL23 : F0,")
R("    if (dGoal < 14) {                                 // header at goal\n","    if (E23 && dGoal < 14 && s.sp22 && s.sp22.go) { let nr = 9; for (const q of on(1 - team)) if (q.role !== \"GK\") nr = Math.min(nr, dist(q, p)); if (rand() < clamp(LS23 - 0.35 * f16(p, \"hdr\"), 0.15, 0.8) * (nr < 1.6 ? 1.15 : nr < 2.6 ? 0.9 : 0.5)) { const a = rand() * 6.283, v = 4 + 5 * rand(); b.vx = Math.cos(a) * v; b.vy = Math.sin(a) * v; b.vz = 1 + 2.5 * rand(); s.pending = null; return; } }   // jostled: the ball drops loose in the box\n    if (dGoal < 14) {                                 // header at goal\n")
R("      else if (s.owner.t <= 0 && (!E9 || dist(o, b) < 1)) { const pick","      else if (s.owner.t <= 0 && (!E9 || dist(o, b) < 1) && !(E23 && s.oo22 && s.oo22.id === o.id && s.time - s.oo22.t < 0.13)) { const pick")   # clean through he decides in one place only
R("&& (!E9 || dist(o, b) < 1) && !(E23","&& (!E9 || dist(o, b) < 1) && !(E23")
R("risk = [1.7, 1.5, 1.3, 1.12, 0.95][c.mentality + 2] *","risk = (E23 && c.mentality === -2 ? ((s.wonAt != null && s.time - s.wonAt < 9 && s.wonTeam === team) || (right(team) ? p.x : W - p.x) > W * 0.6 ? 1.2 : 1.6) : [1.7, 1.5, 1.3, 1.12, 0.95][c.mentality + 2]) *")   # a very defensive side still breaks when it wins the ball
R("s.teams[o.team].mentality + 2] + (cd.x - o.x)","s.teams[o.team].mentality + 2] * (E23 && s.teams[o.team].mentality === -2 && (right(o.team) ? o.x : W - o.x) > W * 0.45 ? 0.75 : 1) + (cd.x - o.x)")
R('RCH9 = K9("rch9", (opts.engine || 2) >= 20 ? 1.31 : 1.15)','RCH9 = K9("rch9", (opts.engine || 2) >= 23 ? 1.37 : (opts.engine || 2) >= 20 ? 1.31 : 1.15)')
R("const m = S.mk.indexOf(p.id); if (m >= 0 && S.ids[m] != null) { const q = players[S.ids[m]], lag =","const m = S.mk.indexOf(p.id); if (E23 && m >= 0 && S.ids[m] === s.spRun.best && S.ids[m] !== S.edge && s.time > S.t0 + 0.3 + 0.3 * (1 - clamp(0.5 + f16(p, \"mrk\"), 0, 1))) { const e = S.end[S.ids.indexOf(s.spRun.best)]; return { x: e.x - S.d * 0.3, y: e.y }; } if (m >= 0 && S.ids[m] != null) { const q = players[S.ids[m]], lag =")
R("const R = ROUT22[kind] || R0,","const R = E23 && kind === \"spot\" ? { runs: [[SPD23, 0.5], [5.5, -3.5], [6.5, 4], [14.5, 4]], aim: [SPD23, 0.5] } : E23 && kind === \"far\" ? { runs: [[7.8, 5.4], [6, -2], [9.5, 2], [12, 0]], aim: [7.8, 5.2] } : ROUT22[kind] || R0,")
open('s26.js','w',newline='').write(head+t)
