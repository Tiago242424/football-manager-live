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
open('s23.js','w',newline='').write(head+t)
