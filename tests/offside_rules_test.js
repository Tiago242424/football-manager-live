// Law 11 unit rules for engine 12: node tests/offside_rules_test.js  -> prints "passed N" or FAIL lines
const S = require(process.argv[2] || "../engine/sim.js");
const W = S.PITCH.w, H = S.PITCH.h;
let ok = 0, bad = 0;
const t = (name, c) => { if (c) ok++; else { bad++; console.log("FAIL " + name); } };
// team 0 attacks toward x = W in the first half. Defenders (team 1): keeper on his line, one man at defX, the rest deeper toward halfway.
function setup(engine, { defX = W - 20, attX = W - 18, ballX = 60, keeperX = W - 1 } = {}) {
  const m = S.createMatch(77, [], { engine, ai: [false, false], neutral: true });
  m.phase = "play"; m.restart = null; m.owner = null; m.held = null;
  m.players.forEach(p => { p.vx = p.vy = 0; p.y = 10 + (p.id % 11) * 4.5; p.x = p.team === 0 ? 30 : Math.min(defX - 3, W - 30); });
  const P = (team, k) => m.players[team * 11 + k];
  P(1, 0).x = keeperX; P(1, 2).x = defX;             // keeper + second-last defender
  const passer = P(0, 6), att = P(0, 9), mate = P(0, 10), def = P(1, 3);
  passer.x = ballX; passer.y = 34; att.x = attX; att.y = 30; mate.x = 50; mate.y = 40;
  m.ball.x = passer.x; m.ball.y = passer.y; m.ball.z = 0; m.ball.vx = m.ball.vy = m.ball.vz = 0;
  return { m, A: m._, passer, att, mate, def, gk: P(1, 0) };
}
// 11.1 position: nearer the goal line than ball and second-last opponent, in the opponents' half
{ const { A, passer, att } = setup(12); const ids = A.offsideIds(passer); t("beyond second-last is offside", ids.includes(att.id)); t("margin recorded (2 m)", Math.abs(ids.m[att.id] - 2) < 0.01); t("line x recorded", Math.abs(ids.lx - (W - 20)) < 0.01); }
{ const { A, passer, att } = setup(12, { attX: W - 20 }); t("level with second-last is onside", !A.offsideIds(passer).includes(att.id)); }
{ const { A, passer, att } = setup(12, { attX: W - 19.99 }); t("1 cm (within level tolerance) is onside", !A.offsideIds(passer).includes(att.id)); }
{ const { A, passer, att } = setup(12, { attX: W - 19.9 }); t("10 cm beyond is offside", A.offsideIds(passer).includes(att.id)); }
{ const { A, passer, att } = setup(12, { defX: 42, attX: 50, ballX: 30 }); t("in own half is onside", !A.offsideIds(passer).includes(att.id)); }
{ const { A, passer, att } = setup(12, { defX: 42, attX: 53, ballX: 30 }); t("just over halfway, beyond line, is offside", A.offsideIds(passer).includes(att.id)); }
{ const { A, passer, att } = setup(12, { ballX: W - 15 }); t("behind the ball is onside", !A.offsideIds(passer).includes(att.id)); }
{ const { A, passer, att, gk } = setup(12, { keeperX: W - 30, defX: W - 20, attX: W - 18 });   // keeper up at W-30, defender at W-20: second-last is the keeper (W-30 is less deep), so the attacker at W-18 is beyond both
  t("keeper off his line: second-last opponent is counted, not the keeper", A.offsideIds(passer).includes(att.id)); }
// 11.3 no offence from a goal kick, throw-in or corner
for (const mode of ["goalkick", "throw", "corner"]) { const { m, A, passer } = setup(12); m.offs = null; A.kick(passer, mode); t("no offside judged from a " + mode, m.offs === null || m.offs.team !== 0); }
{ const { m, A, passer, att } = setup(12); A.kick(passer, "freekick"); t("offside judged from a free kick", m.offs && m.offs.ids.includes(att.id)); }
{ const { m, A, passer, att } = setup(12); A.kick(passer); t("offside judged in open play at the moment of the pass", m.offs && m.offs.ids.includes(att.id) && m.offs.m[att.id] === 2); }
// 11.2 only penalised when involved; position judged at the pass, not at receipt
{ const { m, A, passer, att } = setup(12); A.kick(passer); t("being in an offside position is no offence", m.stats.offsides[0] === 0);
  att.x = W - 40; A.receive(att); t("receiving after the pass is penalised even if now behind the line", m.stats.offsides[0] === 1);
  const e = m.events[m.events.length - 1]; t("event carries the margin", e.type === "offside" && e.m === 2 && Math.abs(e.lx - (W - 20)) < 0.01);
  t("11.4 indirect free kick to the defenders", m.restart && m.restart.type === "freekick" && m.restart.team === 1 && m.restart.indirect === true);
  t("11.4 where the offence happened", Math.abs(m.ball.x - att.x) < 0.01 && Math.abs(m.ball.y - att.y) < 0.01); }
{ const { m, A, passer, mate } = setup(12); A.kick(passer); A.receive(mate); t("onside team-mate receives: no offence and the phase is over", m.stats.offsides[0] === 0 && m.offs === null); }
// deliberate play by a defender resets; a deflection or save does not
{ const { m, A, passer, att, def } = setup(12); A.kick(passer); A.receive(def); t("deliberate play by a defender resets offside", m.offs === null); }
{ const { m, A, passer, att, def } = setup(12); A.kick(passer); m.shot = { team: 0, by: passer.id, live: true, onT: false }; A.block9(def); t("a block (deflection) keeps offside alive", m.offs && m.offs.ids.includes(att.id));
  A.receive(att); t("offside player gaining an advantage from a deflection is penalised", m.stats.offsides[0] === 1); }
{ const { m, A, passer, att, gk } = setup(12); A.kick(passer); m.shot = { team: 0, by: passer.id, live: true, onT: true }; A.save9(gk, 2); t("a save keeps offside alive", m.offs && m.offs.ids.includes(att.id)); }
{ const { m, A, passer, att, def } = setup(11); A.kick(passer); m.shot = { team: 0, by: passer.id, live: true, onT: false }; A.block9(def); t("engine 11 unchanged: a block reset offside there", m.offs === null); }
// a header on by a team-mate is a new play
{ const { m, A, att, mate } = setup(12); m.offs = null; mate.x = W - 40; m.ball.x = mate.x; m.ball.y = mate.y; m.ball.z = 2; A.header([mate]); t("a header on is judged for offside", m.offs && m.offs.ids.includes(att.id)); }
// determinism
{ const run = e => { const m = S.createMatch(4242, [], { engine: e, ai: [true, true], neutral: true }); for (let i = 0; i < 30000; i++) m.step(); return S.hash(m); };
  t("same seed, same result (engine 12)", run(12) === run(12)); }
console.log(bad ? `FAIL ${bad} of ${ok + bad}` : `passed ${ok}`);
process.exit(bad ? 1 : 0);
