full=open('s22.js',newline='').read(); cut=full.index('const CTX16 = {'); head,t=full[:cut],full[cut:]
def R(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:100]); t=t.replace(a,b)
R("  const own21 = team =>",'''  const LAY21 = K9("ly21", 0.05), THM21 = K9("th21c", 0.3), OLP21 = K9("ol21", 0.035), LNK21 = K9("lk21", 0.035), CRV21 = K9("cv21", 1), CSH21 = K9("cs21", 0.7), CP21c = K9("cp21c", 0.6), KRD21 = K9("kr21", 0.95), CM21 = K9("cm21", 0.08);
  // engine 21: spin. The ball turns through th radians on its way to (dist) and arrives where it was aimed: it starts off to one side and comes back. Returns the new heading
  function bend21(b, a, th, L, v, air) { const k = air ? 0.22 : 0.55 * WX[0], z = 1 - L * k / v; if (z < 0.25 || L < 6) { b.w = 0; return a; } const T = nlog20(z) / k, e = Math.exp(-k * T), tm = 1 / k - T * e / (1 - e); b.w = th / T; b.wt = T; b.wk = s.kicks + 1; b.wx = null; return a - b.w * (tm + DT / 2); }
  function pred21(tau) { const b = s.ball; if (!E21 || !b.w || !(b.wt > 0)) return [b.vx, b.vy]; const q = b.w * (tau <= b.wt ? tau / 2 : b.wt - b.wt * b.wt / 2 / tau), c = Math.cos(q), n = Math.sin(q); return [b.vx * c - b.vy * n, b.vx * n + b.vy * c]; }   // the straight line that leads to where a bending ball will be
  const lk21 = (q, p) => { const r = s.runs && s.runs[q.id]; return !!r && (r.ot === p.id || r.th === p.id || r.ov === p.id); };
  const own21 = team =>''')
R("s.x21 = { ot: z2() }","s.x21 = { ot: z2(), th: z2(), ov: z2(), lay: z2(), cs: z2(), cp: z2() }")
R("OT21 = K9(\"ot21\", 0.35)","OT21 = K9(\"ot21\", 0.48)")
# value of the link
R("if (E21 && !mode && s.runs && s.runs[q.id] && s.runs[q.id].ot === p.id) u += OV21 * ps;                      // the return ball of a one-two",
"if (E21 && !mode && lk21(q, p)) u += LNK21 * ps;                      // the return ball of a one-two, the third man, the overlap\n        if (E21 && !mode && !lofted && s.rc21 && s.rc21.id === p.id && s.time - s.rc21.t < 1.6 && myPr < 4 && L > 4 && L < 17 && (tx - p.x) * d < 2 && pr > 3) u += LAY21 * ps * clamp((pr - 2) / 4, 0, 1);   // the lay-off: back to goal, set it first time for a man who faces it")
R("k => s.runs[k].ot === p.id) ? 0.35 : 0)","k => s.runs[k].ot === p.id || s.runs[k].th === p.id) ? 0.4 : 0) + (s.rc21 && s.rc21.id === p.id && s.rc21.t === s.time && pressure < 4 ? 0.35 : 0)")
R("    const pressure = pressureOn(p), c = s.teams[team], touch = 1 - 0.25","    if (E21) { const pe = s.pending, fr = pe && pe.team === team ? players[pe.from] : null, d1 = right(team) ? 1 : -1; s.rc21 = fr && fr.id !== p.id && /ST|AM|LW|RW|CF/.test(p.role) && (p.x - fr.x) * d1 > 5 ? { id: p.id, t: s.time } : null; }   // a forward has it with his back to goal\n    const pressure = pressureOn(p), c = s.teams[team], touch = 1 - 0.25")
# one-two in more places; third man
R("o.L < 19 && group(p.role) !== \"GK\"","o.L < 20 && group(p.role) !== \"GK\"")
R("W * 0.48 && !(s.runs && s.runs[p.id])","W * 0.42 && !(s.runs && s.runs[p.id])")
R("if (m1 < 7 && rand() < OT21","if (m1 < 9 && rand() < OT21")
R("s.x21.ot[team]++; } }\n","""s.x21.ot[team]++; } }
      if (E21 && best && !mode && (tx - p.x) * d > 5 && o.L < 28 && /ST|AM|CM|LW|RW/.test(best.role) && (right(team) ? tx : W - tx) > W * 0.5 && rand() < THM21) { let c3 = null, v3 = 1e9; const L3 = s.line && s.line[team] != null ? s.line[team] * d : 1e9;   // the third man: while the ball is on its way into a forward, someone else is already going beyond him
        for (const q of on(team)) { if (q === p || q === best || q.role === "GK" || q.role === "CB" || s.runs[q.id]) continue; const back = (tx - q.x) * d, v = hyp(q.x - tx, q.y - ty) - 5 * f16(q, "run") - (group(q.role) === "MID" ? 2 : 0); if (back > -3 && back < 14 && v < 19 && v < v3) { v3 = v; c3 = q; } }
        if (c3) { const sd = c3.y > ty ? 1 : -1; s.runs[c3.id] = { x: clamp(Math.min((tx + d * 11) * d, L3 + 8) * d, 3, W - 3), y: clamp(ty + sd * (5 + 2 * rand()), 3, H - 3), until: s.time + 3.2, th: best.id }; s.x21.th[team]++; } }
""")
# the overlap
R("    if (I5) late10(o, team, d, L); if (E21 && BX21)","""    if (E21 && OLP21 && WIDE.test(o.role) && Math.abs(o.y - CY) > 14 && (right(team) ? o.x : W - o.x) > W * 0.5) { const sd = o.y > CY ? 1 : -1; let f1 = null; for (const q of mates) if (/^(LB|RB|LWB|RWB)$/.test(q.role) && (q.y - CY) * sd > 3 && (o.x - q.x) * d > -2 && (o.x - q.x) * d < 26) f1 = q;   // the full-back goes round the outside of his winger
      if (f1 && !s.runs[f1.id] && rand() < OLP21 * (E7 ? [0.4, 0.8, 1, 1.3, 1.5][c.mentality + 2] : 1) * clamp(1 + 0.8 * sty(f1, "up"), 0.3, 2)) { s.runs[f1.id] = { x: clamp(o.x + d * 12, 3, W - 3), y: CY + sd * (H / 2 - 3), until: s.time + 4, ov: o.id }; s.x21.ov[team]++; } }
    if (I5) late10(o, team, d, L); if (E21 && BX21)""")
# spin on the kick
R("    b.vx = Math.cos(a) * power; b.vy = Math.sin(a) * power; b.vz = loft;\n    if (E7 && best && !shoot)","""    let a1 = a; if (E21) { b.w = 0; if (CRV21) { const tc = f16(p, "tec"), LL = hyp(tx - p.x, ty - p.y); let th = 0;
      if (shoot && mode !== "penalty" && dGoal > 11) { const fk = mode === "freekick", fs = ty > CY ? 1 : -1, off = Math.abs(p.y - CY); if (fk || rand() < CSH21 * clamp(0.75 + 1.1 * tc + (off > 5 && (p.y - CY) * fs < 0 ? 0.35 : 0) - (dGoal > 26 ? 0.3 : 0), 0.05, 1)) { th = -fs * d * (0.38 + 0.26 * rand() + (fk ? 0.12 : 0)) * clamp(1 + 0.5 * (fk ? f16(p, "fkk") : tc), 0.6, 1.5); s.x21.cs[team]++; a += (rand() - 0.5) * CM21 * (1 - 0.4 * tc); a1 = a; } }   // bent round the keeper, starting outside the post and coming back in
      else if (o.kind === "corner" || o.kind === "fkcross") th = (p.id % 2 ? 1 : -1) * (0.38 + 0.2 * rand());                         // in or out, by the foot he takes it with
      else if (o.kind === "cross") th = (p.y > CY ? -1 : 1) * d * (0.24 + 0.2 * rand()) * clamp(1 + 0.6 * f16(p, "crs"), 0.5, 1.6);      // whipped away from the keeper
      else if (best && !shoot && mode !== "throw" && LL > 11) { let nq = null, nk = 2.6; const ca = Math.cos(a), sa = Math.sin(a); for (const q of on(1 - team)) { const al = (q.x - p.x) * ca + (q.y - p.y) * sa, cr = (q.y - p.y) * ca - (q.x - p.x) * sa; if (al > 3 && al < LL - 3 && Math.abs(cr) < nk) { nk = Math.abs(cr); nq = cr; } }
        if ((nq != null || o.lofted) && rand() < CP21c * clamp(0.75 + tc, 0.1, 1)) { th = (nq != null ? (nq > 0 ? 1 : -1) : rand() < 0.5 ? 1 : -1) * (0.22 + 0.2 * rand()) * clamp(1 + 0.6 * tc, 0.6, 1.5); s.x21.cp[team]++; } }   // bent round the man in the way
      if (th) a1 = bend21(b, a, th, LL, power, loft > 1.2); } }
    b.vx = Math.cos(a1) * power; b.vy = Math.sin(a1) * power; b.vz = loft;
    if (E7 && best && !shoot)""")
R("const t = (gx - p.x) / b.vx, yg = p.y + b.vy * t, zg","const t = (gx - p.x) / (E21 ? Math.cos(a) * power : b.vx), yg = p.y + (E21 ? Math.sin(a) * power : b.vy) * t, zg")
R("s.shot = { team, by: p.id, live: true, yg: clamp(yg, CY - 4.5, CY + 4.5), onT };","s.shot = { team, by: p.id, live: true, yg: clamp(yg, CY - 4.5, CY + 4.5), onT }; if (E21) { s.shot.bend = b.w ? Math.abs(b.w * b.wt) : 0; s.events[s.events.length - 1].bend = s.shot.bend > 0.2 ? 1 : 0; }")
R("const Wl = s.restart.wall, ca = Math.cos(a), sa = Math.sin(a);","const Wl = s.restart.wall, ca = Math.cos(a1), sa = Math.sin(a1);")
# flight
R("      b.vz -= 9.81 * DT; b.z += b.vz * DT;\n      if (b.z < 0) { b.z = 0; b.vz = Math.abs(b.vz) > 1.2 ? -b.vz * 0.55 : 0; }\n      const k = Math.max(0, 1 - (b.z > 0.02 ? 0.22","      if (E21 && b.w) { if (b.wk !== s.kicks || b.wt <= 0 || hyp(b.vx, b.vy) < 2 || (b.wx != null && hyp(b.vx - b.wx, b.vy - b.wy) > 1.5)) b.w = 0; else { const c1 = Math.cos(b.w * DT), n1 = Math.sin(b.w * DT), vx = b.vx; b.vx = vx * c1 - b.vy * n1; b.vy = vx * n1 + b.vy * c1; b.wt -= DT; const k1 = Math.max(0, 1 - (b.z > 0.02 ? 0.22 : 0.55 * WX[0]) * DT); b.wx = b.vx * k1; b.wy = b.vy * k1; } }   // the spin turns the ball as it flies\n      b.vz -= 9.81 * DT; b.z += b.vz * DT;\n      if (b.z < 0) { b.z = 0; b.vz = Math.abs(b.vz) > 1.2 ? -b.vz * 0.55 : 0; }\n      const k = Math.max(0, 1 - (b.z > 0.02 ? 0.22")
R("if (E9) { const ow = s.owner, kx = b.x - o.x,","if (E21) b.w = 0; if (E9) { const ow = s.owner, kx = b.x - o.x,")
# who reads it
R("const tau = i * 0.2, f = (1 - Math.exp(-k * tau)) / k, x = clamp(b.x + b.vx * f, 0.3, W - 0.3), y = clamp(b.y + b.vy * f, 0.3, H - 0.3);","const tau = i * 0.2, f = (1 - Math.exp(-k * tau)) / k, V = pred21(tau), x = clamp(b.x + V[0] * f, 0.3, W - 0.3), y = clamp(b.y + V[1] * f, 0.3, H - 0.3);")
R("const tau = i * 0.2, f = (1 - Math.exp(-k * tau)) / k, x = b.x + b.vx * f, y = b.y + b.vy * f; if (x < 1","const tau = i * 0.2, f = (1 - Math.exp(-k * tau)) / k, V = pred21(tau), x = b.x + V[0] * f, y = b.y + V[1] * f; if (x < 1")
R("const lx = b.x + b.vx * tt, ly = b.y + b.vy * tt, gx","const V = pred21(tt), lx = b.x + V[0] * tt, ly = b.y + V[1] * tt, gx")
R("const lx = b.x + b.vx * tt, ly = b.y + b.vy * tt; if (p.id","const V = pred21(tt), lx = b.x + V[0] * tt, ly = b.y + V[1] * tt; if (p.id")
# the keeper: he sees where it is going to end, but judges the bend a little short
R("const y1 = b.vx !== 0 ? b.y + b.vy * Math.max(0, (p.x - b.x) / b.vx) : sh.yg, off","const y1 = E21 && b.w ? sh.yg : b.vx !== 0 ? b.y + b.vy * Math.max(0, (p.x - b.x) / b.vx) : sh.yg, off")
R("else { const by = b.vx !== 0 ? b.y + b.vy * Math.max(0, (p.x - b.x) / b.vx) : sh.yg; tx =","else { let by = b.vx !== 0 ? b.y + b.vy * Math.max(0, (p.x - b.x) / b.vx) : sh.yg; if (E21 && b.w) by += (sh.yg - by) * clamp(KRD21 + 0.03 * (k16(p, \"gref\") - MK16), 0.5, 1); tx =")
R("    const a = Math.atan2(ty - p.y, tx - p.x) + (rand() - 0.5) * noise;","    let a = Math.atan2(ty - p.y, tx - p.x) + (rand() - 0.5) * noise;")

# ---- 29 Dec, second round: links that depend on the game, more crosses, the big man, the keeper's side
R("  const own21 = team =>","""  const AH21 = K9("ah21", 0.04), AT21c = K9("at21c", 9), LV21 = K9("lv21", 1), XE21 = K9("xe21", 0.025), WR21 = K9("wr21", 0.35);
  // how good a target he is for a high ball: his heading, his leap and strength, and every centimetre over 1.82
  const air21 = q => clamp(0.55 * f16(q, "air") + 0.55 * f16(q, "hdr") + 0.045 * ((q.hgt || 182) - 182), -0.8, 1.6);
  const big21 = team => { const o = s.big21 || (s.big21 = [null, null]), t = Math.floor(s.time / 60); if (!o[team] || o[team].t !== t) { let a = -0.8; for (const q of on(team)) if (/ST|CF/.test(q.role)) a = Math.max(a, air21(q)); o[team] = { t, a }; } return o[team].a; };
  // how much a side combines right now. Nothing is fixed: short passers and quick thinkers look for it, a direct side does not, tight marking invites the wall pass, a side chasing the game tries more, one that protects a lead tries less, and each one that comes off (or is read) changes how willing they are to try again
  function link21(team, a, b, near) { if (!LV21) return 1; const c = s.teams[team], q = 0.5 * (f16(a, "tch") + (b ? f16(b, "tch") : 0)) + 0.4 * (f16(a, "tea") + (b ? f16(b, "tea") : 0)) + 0.3 * f16(a, "see"), lead = s.score[team] - s.score[1 - team], late = clamp((s.time - 3300) / 1800, 0, 1);
    return clamp((c.passing === 0 ? 1.5 : c.passing === 2 ? 0.5 : 1) * [0.8, 1, 1.2][c.tempo] * clamp(1 + 1.1 * q, 0.15, 2.4) * (near < 3 ? 1.45 : near < 5 ? 1.15 : 0.75) * (1 + 0.3 * late * clamp(-lead, -1.5, 1.5)) * (s.lm21 ? s.lm21[team] : 1), 0.05, 2.6); }
  const own21 = team =>""")
R("rand() < OT21 * clamp(1 + 0.8 * f16(p, \"run\") + 0.5 * f16(p, \"tch\"), 0.3, 2)","rand() < OT21 * clamp(1 + 0.8 * f16(p, \"run\"), 0.4, 1.8) * link21(team, p, best, m1)")
R("> W * 0.5 && rand() < THM21)","> W * 0.5 && rand() < THM21 * link21(team, p, best, pressureOn(best)))")
R("rand() < OLP21 * (E7","rand() < OLP21 * link21(team, o, f1, 4) * (E7")
R("if (E21 && !mode && lk21(q, p)) u += LNK21 * ps;","if (E21 && !mode && lk21(q, p)) u += LNK21 * ps * (LV21 ? clamp(0.6 + 0.4 * link21(team, p, q, myPr), 0.6, 1.5) : 1);")
R("      if (E21 && best && !mode && !o.lofted && o.L < 20 &&","      if (E21 && best && !mode && lk21(best, p)) s.lp21 = { team, from: p.id };\n      if (E21 && best && !mode && !o.lofted && o.L < 20 &&")
R("    if (E21) { const pe = s.pending,","    if (E21 && s.lp21) { const l = s.lp21, m = s.lm21 || (s.lm21 = [1, 1]); if (p.id !== l.from) { m[l.team] = clamp(m[l.team] + (team === l.team ? 0.09 : -0.13), 0.4, 1.9); s.lp21 = null; } }   // it came off, or it was read\n    if (E21) { const pe = s.pending,")
# crosses
R("      const wideNow = Math.abs(p.y - CY) > 14 && Math.abs(p.x - gx) < 24;","      const am21 = E21 ? big21(team) : 0, wideNow = Math.abs(p.y - CY) > 14 && Math.abs(p.x - gx) < 24 + (E21 ? 3 + 8 * clamp(am21, 0, 1) : 0);   // engine 21: with a big man in the middle he crosses from deeper too")
R("(E21 ? XB21 : 0)","(E21 ? XB21 + XE21 + AH21 * hi21 : 0)")
R("let n = 0, hea = 0; for (const q of on(team)) if (q !== p && Math.abs(q.x - gx) < 16 && Math.abs(q.y - CY) < 14) { n++; hea = Math.max(hea, q.e.hea); }","let n = 0, hea = 0, hi21 = -0.6; for (const q of on(team)) if (q !== p && Math.abs(q.x - gx) < (E21 ? 19 : 16) && Math.abs(q.y - CY) < 14) { n++; hea = Math.max(hea, q.e.hea); if (E21) hi21 = Math.max(hi21, air21(q)); }")
R("const v = hyp(q.x - (gx - d * 9), q.y - CY) - (F(q.e.hea) * 10) * 0.4","const v = (E21 ? 0.6 : 1) * hyp(q.x - (gx - d * 9), q.y - CY) - (E21 ? AT21c * air21(q) : 0) - (F(q.e.hea) * 10) * 0.4")
R("if (E21 && !mode && WB21 && dF21 < 40 &&","if (E21 && !mode && WB21 && dF21 < 45 &&")
R("u += WB21 * ps * clamp((pr - 1.5) / 4, 0, 1);","u += WB21 * clamp(1.25 + 1.1 * big21(team), 0.5, 2.8) * ps * clamp((pr - 1.5) / 4, 0, 1);")
R("GW20 + (d0 < 9 ? 0.03 : 0)","(E21 ? 0.01 : GW20 + (d0 < 9 ? 0.03 : 0))")
R("sh.pen ? 0.42 :","sh.pen ? (E21 ? WR21 : 0.42) :")

R("- (n === 1 ? 3 * f16(q, \"run\") : 0);","- (n === 1 ? 3 * f16(q, \"run\") + 9 * Math.max(0, air21(q)) : 0);")
R(" : 0; X = Math.max(X * d - dp,"," : 0; if (E21 && dp) dp *= (r ? b.x / W : 1 - b.x / W) > 0.64 && Math.abs(b.y - CY) > 11 ? 0.1 : 1; X = Math.max(X * d - dp,")
R("const dp = E20 && p.role === \"ST\"","let dp = E20 && p.role === \"ST\"")
R("const inBox = Math.abs(q.x - gx) < 17 &&","const inBox = Math.abs(q.x - gx) < (E21 ? 20 : 17) &&")

R("for (const q of on(team)) { if (q === p) continue; const inBox =","for (const q of on(team)) { if (q === p || E21 && s.line && s.line[team] != null && q.x * d > Math.max(s.line[team] * d, p.x * d) + 0.4) continue; const inBox =")
R("for (const q of on(team)) if (q !== p && Math.abs(q.x - gx) < (E21 ? 19 : 16)","for (const q of on(team)) if (q !== p && !(E21 && s.line && s.line[team] != null && q.x * (gx > W / 2 ? 1 : -1) > Math.max(s.line[team] * (gx > W / 2 ? 1 : -1), p.x * (gx > W / 2 ? 1 : -1)) + 0.4) && Math.abs(q.x - gx) < (E21 ? 19 : 16)")
R("b.z >= 1.4 && b.z < 2.7 && b.vz < 0 && dist(p, b) < (E5","b.z >= 1.4 && b.z < (E21 ? jump21(p) : 2.7) && b.vz < 0 && dist(p, b) < (E5")
R("    if (aerial.length && s.phase === \"play\" && !s.owner && !s.held) header(aerial);","    if (E21 && aerial.length && s.pending && s.pending.kind === \"cross\") for (const q of players) if (!q.off && q.role !== \"GK\" && q.cool <= 0 && !aerial.includes(q) && dist(q, b) < 2.4 && jump21(q) > b.z - 0.05) aerial.push(q);   // engine 21: a cross is fought for: everyone near it goes up, and the best leap wins it\n    if (aerial.length && s.phase === \"play\" && !s.owner && !s.held) header(aerial);")
R("  const big21 = team =>","  const jump21 = q => 2.52 + 0.012 * ((q.hgt || 182) - 182) + 0.22 * clamp(f16(q, \"air\"), -1, 1);   // how high his forehead gets\n  const big21 = team =>")

R("c.team === s.lastTeam ? \"run\" : \"mrk\") : c.e.hea","c.team === s.lastTeam ? \"run\" : \"mrk\") + (E21 && c.team !== s.lastTeam ? DU21 : 0) : c.e.hea")
R("  const jump21 = q =>","  const DU21 = K9(\"du21\", 3);   // the defender faces the ball and has the inside position\n  const jump21 = q =>")
open('s24.js','w',newline='').write(head+t)
