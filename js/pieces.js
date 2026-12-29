/* pieces.js: the players of the match view, as flat two-dimensional dots: a clean circle with an outline and a number, always round and square to the screen, whatever the camera does.
   The stadium round them stays three-dimensional. Names stand over the man on the ball and the man who passed to him, in the same flat, sharp lettering.
   make(T) -> { group, update(view, dt), dispose }.  pair() is the same with a second set that fades out where the players were when the picture changes (into and out of a replay).
   view: { pl, look(q) -> { fill, ink, rim }, ball: [x, y, h], ref, ar, holder, q: the camera's direction, px: screen pixels per metre, zoom, dip: 0..1 while time is skipping, fade: 0..1 }
   Presentation only: reads positions, never writes to the match. */
export function make(T) {
  const G = new T.Group(), junk = [], keep = x => (junk.push(x), x), F = 256, disc = keep(new T.PlaneGeometry(2, 2)), faces = {}, tags = {}, men = [], UP = new T.Vector3(), RT = new T.Vector3(), P = new T.Vector3();
  const mat = c => { const t = keep(new T.CanvasTexture(c)); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return keep(new T.MeshBasicMaterial({ map: t, toneMapped: false, transparent: true, depthTest: false, depthWrite: false })); };
  const art = (w, h, f) => { const c = document.createElement("canvas"); c.width = w; c.height = h; f(c.getContext("2d")); return mat(c); };
  const dot = (g, r, c) => { g.fillStyle = c; g.beginPath(); g.arc(F / 2, F / 2, r, 0, 7); g.fill(); };
  // one dot: a thin dark edge that holds on any grass, the club's ring, the shirt colour, the number
  const face = (k, L, num, gk) => faces[k] || (faces[k] = art(F, F, g => { const h = F / 2; dot(g, h - 4, "#0b120e"); dot(g, h - 10, gk ? "#ffffff" : L.rim === "#0b120e" ? L.fill : L.rim); dot(g, h - (gk ? 20 : 23), L.fill);
    if (num !== "" && num != null) { g.fillStyle = L.ink; g.textAlign = "center"; g.textBaseline = "middle"; g.font = `800 ${String(num).length > 1 ? 142 : 158}px "Barlow Condensed", Barlow, sans-serif`; g.fillText(num, h, h + 9); } }));
  const name = s => tags[s] || (tags[s] = (() => { const f = '700 46px "Barlow Condensed", Barlow, sans-serif', q = document.createElement("canvas").getContext("2d"); q.font = f; const w = Math.ceil(q.measureText(s).width) + 40, m = art(w, 64, g => { g.fillStyle = "rgba(9,14,22,.82)"; g.beginPath(); g.roundRect(0, 4, w, 56, 10); g.fill(); g.font = f; g.fillStyle = "#fff"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(s, w / 2, 34); }); m.userData.w = w / 64; return m; })());
  const plane = m => { const x = new T.Mesh(disc, m); x.frustumCulled = false; x.visible = false; G.add(x); return x; };
  const OFF = { fill: "#ffd43a", ink: "#0b120e", rim: "#0b120e" };   // the officials in yellow: nobody on the pitch is a black spot
  const ringM = art(F, F, g => { g.strokeStyle = "#fff"; g.lineWidth = 15; g.beginPath(); g.arc(F / 2, F / 2, F / 2 - 10, 0, 7); g.stroke(); }), ring = plane(ringM);
  const cardM = art(48, 64, g => { g.fillStyle = "#0b120e"; g.fillRect(0, 0, 48, 64); g.fillStyle = "#ffd21f"; g.fillRect(5, 5, 38, 54); });
  const shM = art(F, F, g => dot(g, F / 2 - 6, "rgba(0,0,0,.42)")), sh = plane(shM);
  const ball = plane(art(F, F, g => { dot(g, F / 2 - 4, "#0b120e"); dot(g, F / 2 - 30, "#ffffff"); }));
  const lab = [0, 1].map(() => ({ m: plane(cardM), i: -1, s: "", a: 0 })); let last = -1, prev = -1, pt = 0, rk = 0;
  // the goalkeeper throwing himself: the disc springs off the ground, goes long and flat towards the ball and leaves a shadow under him; no hands, no feet
  const digits = (num, ink) => faces["n" + num + ink] || (faces["n" + num + ink] = art(F, F, g => { g.fillStyle = ink; g.textAlign = "center"; g.textBaseline = "middle"; g.font = `800 ${String(num).length > 1 ? 142 : 158}px "Barlow Condensed", Barlow, sans-serif`; g.fillText(num, F / 2, F / 2 + 9); }));
  const RF = { x: null, z: 0 };
  const Z1 = new T.Vector3(0, 0, 1), QZ = new T.Quaternion(), DV = new T.Vector3(), SD = new T.Vector3(), keepers = {};
  function dive(i, M, q, r, L, num, v) { const V = q && q[11], K = keepers[i]; if (!V || V.s < .02) { if (K) K.all.forEach(x => { x.visible = false; }); return; }
    const k = K || (keepers[i] = (() => { const o = { n: plane(cardM), sh: plane(shM), g: [0, 1, 2].map(() => plane(cardM)), gm: {} }; o.all = [o.n, o.sh, ...o.g]; return o; })()), e0 = Math.min(1, V.s), RE = r * 1.45, big = V.need ? Math.max(.72, Math.min(1, V.need / RE)) : 1, s = e0 * big, slip = V.need ? Math.max(.5, V.need - RE * big) * e0 : 0, z = 100 + (q[1] - 34); M.d.position.x += V.ux * slip; M.d.position.z += V.uy * slip;   // near: a short dive; far: he throws his whole body after it
    DV.set(V.ux, 0, V.uy); const ax = DV.dot(RT), ay = DV.dot(UP), an = Math.atan2(ay, ax), l = Math.hypot(ax, ay) || 1, dx = ax / l, dy = ay / l; DV.copy(RT).multiplyScalar(dx).addScaledVector(UP, dy); SD.copy(RT).multiplyScalar(-dy).addScaledVector(UP, dx); QZ.setFromAxisAngle(Z1, an);
    k.sh.visible = V.h > .05; k.sh.position.copy(M.d.position); k.sh.quaternion.copy(v.q).multiply(QZ); k.sh.scale.set(r * (1 + .7 * s), r * .7, 1); k.sh.renderOrder = 51;
    M.d.position.addScaledVector(UP, V.h || 0).addScaledVector(DV, r * .05 * s); M.d.material = face("gk0" + L.fill + L.rim, L, "", true); M.d.quaternion.copy(v.q).multiply(QZ); const up = 1 + .1 * Math.min(1, (V.h || 0) * 1.6); M.d.scale.set(r * (1 + .42 * s) * up, r * (1 - .36 * s) * up, 1); M.d.renderOrder = z + .4;
    k.n.visible = true; k.n.material = digits(num, L.ink); k.n.position.copy(M.d.position); k.n.quaternion.copy(v.q); k.n.scale.setScalar(r * (1 - .14 * s)); k.n.renderOrder = z + .5;
    // the streak: where he took off and how he flew, fading as he lands
    const T1 = V.t == null ? 1 : V.t, fl = V.need && T1 < .75 ? Math.sin(Math.PI * Math.min(1, T1 / .75)) : 0, gk = L.fill + L.rim, gm = k.gm[gk] || (k.gm[gk] = [.34, .22, .12].map(o => { const c = keep(M.d.material.clone()); c.opacity = o; c.userData.o = o; return c; }));
    k.g.forEach((x, j) => { x.visible = fl > .04; if (!x.visible) return; const m = gm[j]; m.opacity = m.userData.o * fl * (1 - (v.fade || 0)); x.material = m; x.position.copy(M.d.position).addScaledVector(DV, -r * (.5 + .42 * j) * (.6 + .6 * s) * Math.min(1, slip / .5)); x.quaternion.copy(M.d.quaternion); x.scale.set(M.d.scale.x * (1 - .07 * j), M.d.scale.y * (1 - .12 * j), 1); x.renderOrder = z + .1 - j * .02; }); }
  const say = q => { const n = q && q[9] ? String(q[9]).trim().split(/\s+/).pop() : ""; return n.length > 13 ? n.slice(0, 12) + "…" : n; };
  function put(i, x, z, r, L, num, gk, yellow, v) { const M = men[i] || (men[i] = { d: plane(cardM), c: plane(cardM), k: "" }), k = L.fill + L.ink + L.rim + num + (gk ? "g" : ""); if (M.k !== k || gk) { M.k = k; M.d.material = face(k, L, num, gk); }
    M.d.visible = true; M.d.position.set(x, .2, z); M.d.quaternion.copy(v.q); M.d.scale.setScalar(r); M.d.renderOrder = 100 + z; M.c.visible = !!yellow; if (yellow) { M.c.position.copy(M.d.position).addScaledVector(RT, r * .86).addScaledVector(UP, r * .86); M.c.quaternion.copy(v.q); M.c.scale.set(r * .26, r * .35, 1); M.c.renderOrder = 100.5 + z; } }
  return { group: G, update(v, dt) {
    UP.set(0, 1, 0).applyQuaternion(v.q); RT.set(1, 0, 0).applyQuaternion(v.q); const dip = v.dip || 0, a = (1 - (v.fade || 0)) * (1 - .3 * dip), px = v.px * v.zoom;
    // the same size to the eye in every ground: about 16 px on the wide picture, growing less than the picture does as the camera comes in
    const want = Math.max(17, Math.min(23, innerHeight / 44)), r = (v.small ? 1.2 : 1) * Math.max(1.05, want * Math.pow(v.zoom, .62) / px) * (1 - .14 * dip);
    let n = v.pl.length; for (let i = 0; i < n; i++) { const q = v.pl[i]; if (q[6]) { if (men[i]) men[i].d.visible = men[i].c.visible = false; dive(i, null, null); continue; } put(i, q[0] - 52.5, q[1] - 34, r * (i === v.holder ? 1.1 : 1), v.look(q), q[5], q[7] === "GK", q[8], v); if (q[7] === "GK") dive(i, men[i], q, r, v.look(q), q[5], v); }
    // the referee is drawn where a referee stands: outside the area, never on the ball or in a player's way
    let fx = Math.max(-34, Math.min(34, v.ref[0] - 52.5)), fz = v.ref[1] - 34; { const qx = fx - (v.ball[0] - 52.5), qz = fz - (v.ball[1] - 34), ql = Math.hypot(qx, qz) || 1; if (ql < 6) { fx += qx / ql * (6 - ql); fz += qz / ql * (6 - ql); } } if (RF.x == null || Math.hypot(RF.x - fx, RF.z - fz) > 14) { RF.x = fx; RF.z = fz; } else { const e = 1 - Math.exp(-dt * 5); RF.x += (fx - RF.x) * e; RF.z += (fz - RF.z) * e; }
    put(n, RF.x, RF.z, r * .7, OFF, "", false, 0, v); for (const k of [0, 1]) if (v.ar && v.ar[k] != null) put(n + 1 + k, v.ar[k] - 52.5, k ? 35.4 : -35.4, r * .62, OFF, "", false, 0, v);
    for (const k in faces) faces[k].opacity = a; cardM.opacity = a;
    // the man on the ball: a ring that settles round him
    const H = v.holder >= 0 && v.pl[v.holder] && !v.pl[v.holder][6] ? v.pl[v.holder] : null; if (v.holder >= 0 && v.holder !== last) { prev = last; pt = 0; last = v.holder; rk = 0; } pt += dt; rk = Math.min(1, rk + dt / .22);
    ring.visible = !!H && dip < .3; if (H) { const e = 1 - Math.pow(1 - rk, 3); ring.position.set(H[0] - 52.5, .2, H[1] - 34); ring.quaternion.copy(v.q); ring.scale.setScalar(r * (1.75 - .32 * e)); ring.renderOrder = 60; ringM.opacity = a * e * .95; }
    // the ball: flat too. In the air it rises off its mark on the grass and grows a little
    const h = Math.max(0, v.ball[2] || 0), br = r * .44 * (1 + Math.min(.6, h * .07)), bx = v.ball[0] - 52.5, bz = v.ball[1] - 34; ball.visible = true; ball.position.set(bx, .2 + h, bz); if (H && h < .4) ball.position.addScaledVector(UP, -r * .72).addScaledVector(RT, (H[0] <= v.ball[0] ? 1 : -1) * r * .5); ball.quaternion.copy(v.q); ball.scale.setScalar(br); ball.renderOrder = 900; ball.material.opacity = (1 - (v.fade || 0)) * (1 - dip);
    sh.visible = h > .5; if (sh.visible) { sh.position.set(bx, .2, bz); sh.quaternion.copy(v.q); sh.scale.setScalar(br * .8); sh.renderOrder = 50; shM.opacity = a * Math.max(.35, 1 - h * .05); }
    // names: he who has the ball, and for a moment he who gave it to him
    [[lab[0], last, 1], [lab[1], pt < 2.2 && prev >= 0 && v.pl[prev] && last >= 0 && v.pl[last] && v.pl[prev][4] === v.pl[last][4] ? prev : -1, .7]].forEach(([L, i, full]) => { const q = i >= 0 ? v.pl[i] : null, s = q && !q[6] ? say(q) : ""; if (s && s !== L.s && L.a < .15) { L.s = s; L.i = i; } const on = s && s === L.s && dip < .2; if (on) L.i = i; L.a += ((on ? full : 0) - L.a) * (1 - Math.exp(-dt * (on ? 11 : 16)));
      const w = L.i >= 0 && v.pl[L.i]; L.m.visible = !!(L.s && w && !w[6] && L.a > .02); if (!L.m.visible) return; const m = name(L.s), hh = Math.max(11, innerHeight / 74) / px; L.m.material = m; m.opacity = L.a * (1 - (v.fade || 0)); P.set(w[0] - 52.5, .2, w[1] - 34).addScaledVector(UP, r * 1.45 + hh * 1.15); L.m.position.copy(P); L.m.quaternion.copy(v.q); L.m.scale.set(hh * m.userData.w, hh, 1); L.m.renderOrder = 800 + full; });
  }, dispose() { G.removeFromParent(); junk.forEach(x => x.dispose()); } };
}

export function pair(T, o) {
  const A = make(T, o), B = make(T, o), G = new T.Group(); G.add(A.group, B.group); let last = null, old = null, f0 = 0; B.group.visible = false;
  return { group: G, get fading() { return !!old; }, update(v, dt) { const f = v.fade || 0; if (f > f0 + .05 && last) old = last; if (f < .02) old = null; f0 = f; B.group.visible = !!old; if (old) B.update(Object.assign({}, old, { fade: 1 - f }), 0); A.update(v, dt); last = v; }, dispose() { A.dispose(); B.dispose(); G.removeFromParent(); } };
}
