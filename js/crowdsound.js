/* crowdsound.js: the home crowd claps its side forward: clap, clap, clap-clap-clap, three times, louder on big nights. Made in the browser from short bursts of noise, no recordings. It starts when the home side builds
   pressure or wins a corner, never more than once in 35 seconds, and the away corner answers after an away goal. Reads the match through window.__bcMix; mute and volume are the match's own. */
(() => {
  "use strict";
  const BEAT = [0, .42, .84, 1.05, 1.26];   // seconds in one round; a round lasts 2.1
  // one crowd clap: many pairs of hands, not quite together
  function clap(ac, out, nb, t, g, n, pan) { const p = ac.createStereoPanner ? ac.createStereoPanner() : null; if (p) { p.pan.value = pan || 0; p.connect(out); } for (let i = 0; i < n; i++) { const s = ac.createBufferSource(), f = ac.createBiquadFilter(), v = ac.createGain(), at = t + Math.abs((Math.random() + Math.random() - 1) * .055), len = .035 + Math.random() * .04; s.buffer = nb; f.type = "bandpass"; f.frequency.value = 620 + Math.random() * 900; f.Q.value = 1.7; v.gain.setValueAtTime(0.0001, at); v.gain.exponentialRampToValueAtTime(g * (.5 + Math.random() * .5), at + .003); v.gain.exponentialRampToValueAtTime(0.0001, at + len); s.connect(f).connect(v).connect(p || out); s.start(at, Math.random() * .8); s.stop(at + len + .02); } }
  function chant(ac, out, nb, t0, loud, rounds, o) { const n = o && o.away ? 5 : 11; for (let r = 0; r < rounds; r++) for (const b of BEAT) clap(ac, out, nb, t0 + r * 2.1 + b, loud * (.65 + .35 * (r + 1) / rounds), n, o && o.away ? .55 : 0); return rounds * 2.1; }
  let next = 0, press = 0, gl = null, cor = 0;
  function look() { const X = window.__bcMix, F = window.__fm, m = F && F.m; if (!X || !X.ok() || !m || m.phase === "full" || !document.body.classList.contains("inmatch") || document.hidden) return; const now = performance.now(), L = window.Stadium && Stadium.look, heat = L && L.occ ? L.occ.heat : .3; if (gl === null || gl.m !== m) { gl = { m, a: m.score[1] }; cor = m.stats.corners[0]; next = now + 9000; }
    if (m.score[1] > gl.a) { gl.a = m.score[1]; next = now + 26000; chant(X.ac, X.out, X.nb, X.ac.currentTime + 3.2, .13 + .1 * heat, 2, { away: true }); return; }
    const own = m.owner ? m.players[m.owner.id].team : m.lastTeam, gx = m.half === 1 ? 105 : 0, near = own === 0 && Math.abs(gx - m.ball.x) < 38; press = near ? press + 1 : Math.max(0, press - 1); const c = m.stats.corners[0] > cor; cor = m.stats.corners[0]; if (now < next || !(press > 9 || c) || m.score[0] < m.score[1] - 2) return; next = now + 35000 + Math.random() * 20000; press = 0; chant(X.ac, X.out, X.nb, X.ac.currentTime + .15, .2 + .22 * heat, heat > .6 ? 4 : 3); }
  setInterval(() => { try { look(); } catch (e) {} }, 500);
  window.CrowdSound = { chant, clap };
})();
