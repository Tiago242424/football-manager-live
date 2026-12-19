# Engine 16: attribute influence audit and WLF shape (19 Dec 2026)

Harness: `node tools/eng16_run.js '<json>' [workers]` (two worker processes; ~12 s per match). Mirrored squads (the same 11 FM players on both sides, CA 120,
neutral ground), side A is CA+gap or has +4 on one attribute. Dead-stat proof: `tools/eng16_dead.js` (same seed, +4 on one attribute for a whole side: an identical
match hash means the engine never read it). Set pieces: `tools/eng16_setpiece.js`. Samples are small (30-100 matches): win rates carry about +/-7 points.

## 1. Engine 15: dead stats
Engine 15 plays on eight averaged attributes plus finishing/long shots/technique/composure for shots. It never reads **20 visible attributes**:
Corners, Crossing, Free kicks, Long throws, Penalties, Aggression, Determination, Flair, Leadership, Off the ball, Teamwork, Work rate, Balance, Strength,
and for keepers Communication, Eccentricity, Kicking, Rushing out, Punching, Throwing; nor any hidden one. In league matches it was worse: squads carry only the
eight old attributes (index.html squadOf never passed `fm`), so even the engine-15 shooting attributes were not in play. Dominant in 15: pace/acceleration, the "sho" blend and the defensive blend.

## 2. Squad strength (side A stronger by the CA gap; A win / draw / A loss)
| Batch | n | W / D / L | goals | shots | poss | on target | pass % |
|---|---|---|---|---|---|---|---|
| Engine 15, gap 0 | 100 | 31 / 25 / 44 | 1.2-1.39 | 8.85-9.84 | 50-50 | 46.4% | 83.4/83.7 |
| Engine 15, gap +10 | 100 | 42 / 32 / 26 | 1.28-0.93 | 12.15-7.75 | 51-49 | 42.6% | 83.9/83.7 |
| Engine 16 final (C), gap +10 | 40 | 55 / 27.5 / 17.5 | 1.6-1 | 13.3-7.7 | 51-49 | 38.1% | 84.4/84.5 |
| Engine 16 variant B (gt16 1.25), gap 0 | 50 | 36 / 18 / 46 | 1.46-1.62 | 11.64-11.32 | 50-50 | 37.7% | 84.1/84.3 |
| Engine 16 variant B, gap +10 | 40 | 70 / 20 / 10 | 1.82-0.57 | 14.57-8.05 | 52-48 | 35.2% | 84.4/84.3 |
| Engine 16 variant A (gt16 1.7), gap 0 | 60 | 41.7 / 21.7 / 36.7 | 1.22-1.1 | 12.12-11.7 | 50-50 | 36% | 84.4/84.8 |
| Engine 16 variant A, gap +10 | 40 | 70 / 20 / 10 | 1.93-0.75 | 18.35-8.25 | 53-47 | 34.8% | 84.4/84 |

Final defaults are variant C (gt16 0.6, dc16 0.7, th16 1.05, ls16 0.95): +10 CA gives 55% wins (target 55-60%; engine 15 gave 42%). **Not yet measured for C: gap 0, +20, +40** (the owner asked to ship; the gate is 22 Dec 18:00 UTC so tuning can continue).
A stronger side dominates shots and xG far more than possession (13.3-7.7 shots at 51-49%), as in WLF M2.

## 2b. WLF shape (equal sides; variants A/B, C differs only in the shot bar and team gap)
- shots 23-24 (WLF ~19; C raises the shot bar: 21 at gap +10), on target 35-38% (WLF ~30%, engine 15: 46%), blocked shots 6-7 a match (engine 15: 2.6; WLF M1: 6 of 15),
  goals 2.3-3.1 (noisy at n=50-60), pass accuracy 84-85% (WLF 85-89%), crosses 23-24 a match, fouls 24, corners 8, woodwork 0.3, penalties convert 77% (xG 0.76).
- Shot list by type (variant B, per match / xG per shot / conversion): open 14.16 / 0.101 / 9.3%; cross 1.02 / 0.192 / 31.4%; long 1.52 / 0.098 / 14.5%; setpiece 1.18 / 0.117 / 16.9%; corner 1.9 / 0.072 / 7.4%; counter 1.46 / 0.079 / 6.8%; rebound 1.34 / 0.083 / 16.4%; pen 0.24 / 0.76 / 66.7%; fk 0.14 / 0.024 / 14.3%.
- Outcomes (variant B, 1,148 shots): {"off":388,"goal":135,"saved":270,"blocked":316,"on":25,"post":14}.
- Set pieces (120 kicks each): penalty 76.7% (pen +4: 81.7%; keeper one-on-ones/reflexes +4: 73.3%); direct free kick from 22 m 1.7% (free kicks +4: 2.5%), WLF shows 0.01 xG.

Shot events now carry `st` (open, counter, long, cross, corner, fk, setpiece, rebound, pen; labels in `Sim.SHOT16`), `xg` (place x kind of chance x pressure x bodies in the way) and
`out` (goal, saved, blocked, off, post, on); `m.x16` counts woodwork, blocked, claims, punches, spills, long throws.

## 3. What every attribute does in engine 16

Engine 16 reads the FM attributes through *contexts* (`CTX16` in engine/sim.js): one weighted blend per on-pitch action. A context is centred on the
match average, so two strong sides play the same football as two average ones and only differences count (as before); the team-wide part of a difference is
multiplied by `gt16` (1.25). A player's level moves during the match (`upd16`, once a second): home/morale/team talks, his day (Consistency), the captain
(best Leadership on the pitch), Determination when behind, shouts, tired legs (-3 points per 0.1 of condition under 0.8) and nerve late in a tight game (Pressure).
Squads that carry only the eight old attributes (all league matches today) get the same FM set the player screen shows (`FMA.ofPlayer`), from index.html `squadOf` or inside the engine.

| Attribute | Engine 15 | Engine 16: what it changes |
|---|---|---|
| Corners | dead | corner delivery accuracy; the best corner taker takes them |
| Crossing | dead | cross accuracy, how readily he crosses, crossed free kicks |
| Dribbling | live (blend) | take-ons and feints, speed with the ball |
| Finishing | live | shot accuracy and power inside ~18 m |
| First touch | live (blend) | chance of a heavy touch, time needed to control, short passing |
| Free kick taking | dead | direct free-kick accuracy, crossed free kicks; best taker takes them within 30 m |
| Heading | live (blend) | winning the ball in the air, header accuracy and power |
| Long shots | live | accuracy/power from range, how often he tries |
| Long throws | dead | throw-in range (16-36 m) and long throws into the box |
| Marking | live (blend) | how tight he stays goal-side of his man; aerial duels when defending |
| Passing | live (blend) | short and long pass accuracy |
| Penalty taking | dead | penalty accuracy, keeper's save chance; best taker takes them |
| Tackling | live (blend) | winning the challenge, winning it cleanly, fewer fouls |
| Technique | live | touch, long passing, crosses, set pieces, shooting, headers |
| Aggression | dead | how often he commits to a challenge, more fouls, a little more in the tackle |
| Anticipation | live (blend) | interception reach and reaction, reading feints, blocks, runs |
| Bravery | live (blend) | blocking shots, aerial duels, tackles, keeper coming for crosses and at feet |
| Composure | live (shots) | shots, passes and touches under pressure, penalties |
| Concentration | live (blend) | marking, late-game lapses in the offside line, reading |
| Decisions | live (blend) | misjudging options (noise on every option), shot selection |
| Determination | dead | level when behind (+/-0.5 point), work rate, concentration |
| Flair | dead | feints, take-ons, trying from range, seeing the unusual pass |
| Leadership | dead | captain effect: best leader lifts the side up to 0.6 point, double when behind |
| Off the ball | dead | runs in behind, timing of box runs, reading the offside line, attacking headers |
| Positioning | live (blend) | interceptions, marking, blocks, the offside trap |
| Teamwork | dead | squaring to a better-placed team-mate, decisions, pressing work |
| Vision | live (blend) | value and success of through balls and long passes |
| Work rate | dead | speed tracking back and pressing (and it costs stamina) |
| Acceleration | live (blend with pace) | acceleration only (top speed is Pace), take-ons, runs |
| Agility | live (blend) | turning with the ball, take-ons, keeper reactions |
| Balance | dead | holding off a man, turning, take-ons |
| Jumping reach | live (blend) | aerial duels; keeper's reach for high balls |
| Natural fitness | live (small) | recovery of condition while walking/jogging |
| Pace | live | top speed |
| Stamina | live | drain of condition; below 0.8 every attribute fades |
| Strength | dead (engine used a hash of the name) | shielding the ball, duels, aerial duels |
| GK Aerial reach | live (blend) | reach on high shots, range for claiming crosses |
| GK Command of area | live (blend) | how far he comes for a high ball (6-17 m) |
| GK Communication | dead | his back line's offside trap fails less |
| GK Eccentricity | dead | chance of a late reaction (0.5-15% of shots) |
| GK Handling | live (blend) | holding shots instead of parrying, catching crosses |
| GK Kicking | dead | accuracy of long kicks |
| GK One on ones | live (blend) | reach on shots from inside 12 m, duels at a forward's feet, penalties |
| GK Reflexes | live (blend) | reaction time, dive speed, headers, penalties |
| GK Rushing out | dead | how far he comes for a loose ball (9-20 m) |
| GK Punching | dead | parries/punches instead of holding (tendency) |
| GK Throwing | dead | accuracy of short distribution |
| Consistency (hidden) | dead | size of his random day (+/-0.2 to +/-1.1 points) |
| Pressure (hidden) | dead | level in the last 15 minutes of a game within one goal |
| Temperament (hidden) | dead | chance a foul becomes a card |
| Injury proneness (hidden) | dead | chance a foul on him injures him |
| Important matches (hidden) | dead | only when the match is created with `opts.big` (not set by the app yet) |
| Versatility, Professionalism, Ambition (hidden) | dead | no on-pitch effect (training/career attributes) |

"live (blend)" = engine 15 only saw it inside one of eight averaged attributes (e.g. tackling+marking+positioning+anticipation+concentration = one "tac" number used for everything defensive).

## 4. Not done yet
- Per-attribute magnitude tables (xG, goals, possession, pass %, tackles per +4): the harness is ready (`{"e":16,"n":40,"mode":"attr","attr":"fin"}`), batches not run. What is proven: every visible attribute changes a match (tests/eng16_test.js, 30 attributes in 15 minutes; the rest are set-piece or rare-event attributes measured or wired above).
- Free kicks, penalties, punching, injury proneness and temperament only act when their event happens; in a single 100-minute match with one seed they changed nothing.
- Keeper claims are rare (0.3 a match) and long throws rarer; counters are few. Rebounds are frequent (1.3-1.9 a match; WLF shows few).
- The match centre does not show the shot list yet. Referee traits: `opts.ref {strict, home}` exists in the engine, unused by the app.
- tools/build_econ.mjs: a fresh engine/econ.js makes tests/integrity_engine.mjs crash; it does the same when built from main's index.html, so engine/econ.js was left as committed.
