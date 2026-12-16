# Player ratings: FM attributes, CA/PA and the overall (engine 13)

Code: `Sim.FMA` in the engine source (engine/sim.js and both copies in index.html). Pure and deterministic; the economy and server see the same code.

## Attributes (1–20)
Technical 14, Mental 14, Physical 8, Goalkeeping 11, Hidden 8, plus CA and PA (1–200). Keys and names: `FMA.G`, `FMA.NAMES`.

## Positions and roles
Families: GK, CB, FB (LB RB LWB RWB), DM, CM, AM, W (LW RW LM RM), ST. Each family has 2–4 roles (`FMA.ROLES`), each with 5 key and 4–6 secondary attributes.
Generation (`FMA.make(seed, pos, ca, age, role?, pa?)`): keys sit ~3 above the level, secondaries ~1, the rest of the position's weighted set at level, everything else ~2.4 below; then the position-weighted mean is shifted to the CA, values are rounded, and the rule is enforced: every key ≥ average + 2 (unless capped at 20), and nothing outside the role above the 5th key − 1 (so the top 5 are always keys).
Age: pace, acceleration and agility rise to 23 and fall after 27; strength grows to 27; anticipation, composure, decisions, positioning, leadership and the like grow until 30.

## Overall (1–100) = round(4.9 × weighted mean + 1): 20 → 99, 10 → 50
| Family | Weights |
|---|---|
| GK | ref .20, han .14, one .12, aer .10, cmd .10, pos .08, com .06, kic .06, cnt .05, agi .05, thr .04 |
| CB | mar .17, tck .17, pos .15, hea .13, jum .09, str .09, ant .07, cnt .05, pac .04, pas .04 |
| FB | tck .13, pac .11, mar .10, pos .10, sta .10, cro .10, acc .08, wor .07, ant .06, dri .05, pas .05, tea .05 |
| DM | tck .15, pos .14, pas .13, ant .10, mar .09, dec .09, cnt .07, sta .07, fir .06, str .05, tea .05 |
| CM | pas .18, dec .10, fir .10, sta .10, vis .09, wor .08, tck .08, tec .08, tea .08, otb .07, lon .04 |
| AM | pas .15, vis .13, fir .12, tec .12, dri .12, dec .09, otb .09, fin .07, agi .06, lon .05 |
| W | dri .16, pac .14, acc .13, cro .12, tec .10, fir .08, otb .08, fin .07, agi .07, pas .05 |
| ST | fin .24, otb .12, cmp .10, acc .10, fir .09, hea .09, pac .08, ant .07, str .06, dri .05 |

Card face stats (same 1–99 scale): PAC pac .55 acc .45 · SHO fin .45 lon .2 cmp .2 tec .1 pen .05 · PAS pas .4 vis .25 cro .15 tec .1 fre .1 · DRI dri .35 fir .2 tec .15 agi .15 bal .1 fla .05 · DEF tck .3 mar .3 pos .2 ant .1 hea .1 · PHY str .35 sta .3 jum .15 bra .1 agg .1. Keepers: DIV, HAN, KIC, REF, SPD, POS (`FMA.FACEGK`).

## Engine use (`FMA.engine`, engine 13 = kickoff from 18:00 on 18 Dec)
A squad entry that carries `fm` (1–20) plays on: pac = pace .5 acc .5 · sho = fin .55 cmp .3 lon .15 · pas = pas .45 vis .3 dec .25 · dri = dri .45 fir .2 tec .2 agi .15 · tac = tck .3 mar .2 pos .2 ant .15 cnt .15 · hea = hea .5 jum .3 bra .2 · sta = sta .7 nat .3 · kee = ref .3 han .2 one .2 aer .15 cmd .15 (outfielders 3). Engines up to 12 ignore `fm`, and a squad without `fm` plays on 13 exactly as on 12.

## Existing players and imports
`FMA.ofPlayer(p)` gives every league player an FM profile from his eight: role = the one his strengths fit, CA = 2 × his 1–99 rating, then attributes nudged until `FMA.engine` returns his eight (mean error 0.17). Training moves the eight, so the profile follows it.
Imports: an FM view row keeps its 1–20 values (`fromRow(get, false)`); an EA FC row is converted per attribute with 1–20 = round((v − 1) / 4.9) (`fromRow(get, true)`). Both are stored as `fm` on the imported row.
