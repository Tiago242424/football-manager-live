/* match-story.js: what is going on between the chances, in one line. It reads the match's own numbers and the men's own attributes, and says which of them is deciding the spell. It writes nothing.
   MatchStory.next(m, names) -> { text, team } | null */
(() => {
  "use strict";
  const sur = n => String(n || "").replace(/^\S+\s/, ""), avg = (L, f) => L.length ? L.reduce((a, p) => a + f(p), 0) / L.length : 0, R = v => Math.round(v), of = (m, t) => m.players.filter(p => p.team === t && !p.off), wide = r => /^(L|R)/.test(r);
  let was = null, said = [];
  const snap = m => { const s = m.stats, c = {}; for (const k of ["poss", "shots", "passes", "passesOk", "xg", "crosses", "dribbles", "fouls"]) c[k] = (s[k] || [0, 0]).slice(); c.t = m.time; c.m = m; return c; };
  function next(m, N) { if (!m || !m.stats) return null; if (!was || was.m !== m || m.time < was.t) { was = snap(m); said = []; return { key: "start", team: -1, text: `${N[0]} and ${N[1]} feel each other out.` }; }
    const now = snap(m), d = k => [now[k][0] - was[k][0], now[k][1] - was[k][1]], C = [], add = (w, key, team, text) => C.push({ w, key, team, text }), P = d("poss"), pt = P[0] + P[1] || 1, mins = Math.max(1, R((now.t - was.t) / 60)), H = [of(m, 0), of(m, 1)], mn = R(m.time / 60);
    for (const t of [0, 1]) { const o = 1 - t, me = H[t], op = H[o], share = R(P[t] / pt * 100), pas = avg(me, p => p.e.pas), pasO = avg(op, p => p.e.pas), pa = d("passes")[t], ok = d("passesOk")[t], sh = d("shots")[t], stam = avg(me, p => p.stam), stamO = avg(op, p => p.stam);
      if (share >= 62) add(share - 50, "ball" + t, t, pas > pasO + .4 ? `${N[t]} keep the ball, ${share}% of it lately. They pass better: ${pas.toFixed(1)} against ${pasO.toFixed(1)}.` : `${N[t]} have had ${share}% of the ball lately.`);
      if (sh >= 2) add(16 + sh * 6, "shots" + t, t, `${N[t]} are knocking: ${sh} shots in the last ${mins} minutes.`);
      if (pa > 14 && ok / pa < .74) add(18, "loose" + t, t, `${N[t]} give it away: only ${R(ok / pa * 100)}% of their passes arrive.`);
      if (stam < .72 && stam < stamO - .05) add(26, "legs" + t, t, `${N[t]} are tiring, ${R(stam * 100)}% in the legs against ${R(stamO * 100)}%.`);
      if (d("dribbles")[t] >= 5) { const b = me.slice().sort((x, y) => y.e.dri - x.e.dri)[0]; add(15, "drib" + t, t, `${sur(b.name)} runs at them. His dribbling is ${b.e.dri.toFixed(0)} of 20, the best in the side.`); }
      if (d("fouls")[t] >= 3) add(14, "foul" + t, t, `${N[t]} are breaking it up with fouls.`);
      for (const p of me) if (/^(LW|RW|LM|RM|ST)$/.test(p.role)) { const f = op.filter(q => p.role === "ST" ? q.role === "CB" : /^(LB|RB|LWB|RWB)$/.test(q.role) && (q.y < 34) === (p.y < 34)).sort((a, b) => a.e.pac - b.e.pac)[0]; if (f && p.e.pac > f.e.pac + 3) add(8 + p.e.pac - f.e.pac, "pace" + p.id, t, `Watch ${sur(p.name)}: pace ${R(p.e.pac)} against ${sur(f.name)}'s ${R(f.e.pac)}.`); }
      const T = Object.entries(m.ps || {}).filter(([k, e]) => e.team === t && e.tk >= 4).sort((a, b) => b[1].tk - a[1].tk)[0]; if (T) { const q = me.find(p => String(T[0]).endsWith("#" + p.num) || p.name === T[0]); if (q) add(9 + T[1].tk, "tk" + q.id, t, `${sur(q.name)} has won it ${T[1].tk} times. Tackling ${R(q.e.tac)}.`); } }
    if (Math.abs(P[0] - P[1]) / pt < .12) add(9, "even", -1, `Nothing in it. ${R(now.poss[0] / ((now.poss[0] + now.poss[1]) || 1) * 100)}% to ${100 - R(now.poss[0] / ((now.poss[0] + now.poss[1]) || 1) * 100)}% of the ball so far.`);
    if (now.xg[0] + now.xg[1] > .3) { const t = now.xg[0] >= now.xg[1] ? 0 : 1; add(7, "xg" + mn, t, `On chances it should be ${now.xg[0].toFixed(1)} to ${now.xg[1].toFixed(1)}.`); }
    C.forEach(c => { const i = said.indexOf(c.key); if (i >= 0) c.w -= 30 - i * 5; }); C.sort((a, b) => b.w - a.w); was = now; const b = C[0]; if (!b) return null; said.unshift(b.key); said.length = Math.min(said.length, 6); return b; }
  window.MatchStory = { next, reset() { was = null; } };
})();
