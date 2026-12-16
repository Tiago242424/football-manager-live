# Economy balance audit and ECO2 (from 21 Dec 2026 18:00 UTC)

This audits Tiago's FM Live-style balance checklist against the code as of 16 Dec 2026: `econ(t)` in index.html, `FMBal` (balanced squads), `FMPar` (commissioner rules and sponsors) and the auctions. It then lists what ECO2 adds.

All ECO2 rules sit in one `E2` block inside `econ(t)` and are gated by `ECO2_T` (21 Dec 2026 18:00 UTC), so older events replay exactly as before.

## Step 1: audit (before ECO2)

| # | Item | Status | Where / what existed |
|---|---|---|---|
| 1a | Progressive luxury tax on wage bill or squad value | partial | `WAGE_SOFT`: a flat 100% tax on the wage bill above €250k a day. `SAFE` inflation tax on income above the median (0-10%). Neither is tied to the league average, and neither is progressive. |
| 1b | Facility and stadium upkeep | partial | Facility upkeep: `FAC_UPKEEP × level × (1 + 0.25 × level)`. No stadium upkeep. |
| 1c | 10-15% transfer levy | partial | Transfer auctions burn 10% (the seller gets 90%). Manager-to-manager deals, buys from computer-run clubs and wage-auction fees paid to a selling club had no levy. |
| 1d | Signing-on fees and agent commissions | partial | Renewals pay a signing-on bonus of 3× the wage, and wage auctions charge 10× the wage plus the fee. There were no agent commissions. |
| 2a | Hard wage cap tied to division and revenue | partial | `SAFE.wageShare` (70% of daily income) applies to renewals only. `S.r70` is the commissioner's opt-in 70% rule on bids. There was no cap on auction wins and no division link. |
| 2b | Registered squad of 22-25 seniors | partial | Squad size 16-30 for every age, with a season trim at 30. |
| 2c | Escalating contract demands for stars | missing | `askOf` scales by contract length, morale and talks round, but not by rating. |
| 2d | Mandatory release clauses in lower/mid divisions | missing | — |
| 2e | Minimum fees by value and contract length | partial | `CR.fair` band of 0.5×-4× the market fee, with no contract-length term. The €20m per-season pair cap and the 7-day buy-back rule exist. |
| 3a | Blind sealed-bid windows | missing | Wage auctions were open English auctions: 24 h, a 5% increment, a 5-minute extension and proxy bids (`FMLive`). |
| 3b | Amortised fees for FFP and the 70% rule | missing | The 70% rule looked at wages only. |
| 3c | Regen supply scaled to active managers | partial | 12 free agents a season, and `FMBal` prodigies (6-24 per league) at a fixed rate. Neither scales with managers. |
| 4a | Fixed starter grants and a balanced squad | have / partial | `START_CASH` €500k and `FMBal` balanced squads. A late joiner inherits whatever cash the computer-run club had. |
| 4b | Narrow prize gaps, cup and giant-killing rewards | partial | League prize from €2m down to €250k (8×). Cup prizes come via FMPar sponsors only. No giant-killing reward. |
| 4c | Academy equalisers | partial | Intake quality is based on the club's own level (`Gw.clubs[c].lvl`), so big clubs' academies are better. |

## Step 2: ECO2 (constants in `E2`, index.html `econ()`)

| # | Rule from ECO2_T |
|---|---|
| 1a | Luxury tax on human clubs, charged daily and burned. Marginal rates on the wage bill: 25% above 1.25× the league median bill, 50% above 1.6×, 100% above 2.0×. |
| 1b | Stadium upkeep: €4,000 × built level × (1 + 0.25 × level) a day. |
| 1c | A 12% levy is burned from every fee: transfer auctions, deals, buys from computer-run clubs, wage-auction fees to the selling club, and release clauses. |
| 1d | Agent commission: 5% of the fee plus 2 days' wages on every wage-auction signing, and 1 day's wage on a renewal (on top of the 3× signing-on bonus). |
| 2a | Hard wage cap on renewals, sealed bids and auction wins: wages plus amortised fees ≤ max(1.5 × league median bill × division factor (top division 1.15), 85% of the club's 14-day average income). |
| 2b | Registered squad: at most 25 players aged 22 or over (under-22s don't count) for every way of joining. The season trim releases the weakest seniors above 25. |
| 2c | Contract asks rise 4% per rating point above 75. |
| 2d | `clause` event: any manager can buy a player from a club outside the top division (in single-division worlds, a club with reputation below 0.75) for 2.5× the market fee. The seller can't refuse. One per buyer a week, the same player not again within 14 days, and every integrity rule still applies. |
| 2e | Between two managers the minimum fee is the market fee × (0.6 + 0.4 × the share of a 28-day contract left), enforced in `integWhy`, so every path is covered (deals, auctions, buy-now, clauses). |
| 3a | Wage and contract auctions are sealed bids that clear only at 12:00 and 19:00 Lisbon time (DST-aware). There are no increments, extensions or proxy bids. A bid must be at least the player's asking wage, and a club may only raise its own bid. The highest eligible bid wins (the club keeping the player wins ties) and pays the second-highest bid, or the asking wage when there is no second bid. |
| 3b | Every fee from ECO2_T is amortised over the contract (at least 28 days). `ffp(c)` = wages + amortised fees, used by the 70% rule, the renewal share and the wage cap. |
| 3c | Free agents each season: 6 + 3 per active manager (at most 40), up from 12. |
| 4a | A club taken over by a new manager is topped up to €500k (starter grant). |
| 4b | League prize: €400k + €800k × table share (3× from top to bottom, was 8×), paid in daily instalments over 70 days. Cup ties won pay €50k. Beating a club whose reputation is 0.35 or more above yours pays €75k (giant-killing). |
| sink | Computer-run clubs earn €1k a day (was €3k) and nothing above €600k, prize money included. The first stress run showed idle computer-run cash as the main source of inflation. |
| 4c | Academy intakes from every club draw on the league's mean level; academy upgrades still add quality. |

Anti-cheat is unchanged and still applies to every new path: `integWhy` (fee cap, buy-backs, pair cap, now also the minimum fee), the fair bands, the 25-events-per-10-seconds guard, and server validation through engine/econ.js.

**Limit:** the log is public (event-sourced), so a determined manager can read sealed bids before the window closes. Real secrecy needs the Edge Function to hold bids until the clearing time.

## Step 3: stress simulation (`node tools/econ_stress.mjs [before]`)

See the results table appended below by the run.

### Results: 100-club world, 8 managers (a whale, a colluding pair, 4 honest managers, and a newcomer from season 2), 92 computer-run clubs, 3 seasons (17 weeks)

| Metric | Before (ECO2 off) | After (ECO2) |
|---|---|---|
| Money supply, mean weekly growth | 15.6% | 1.3% |
| Money supply, worst week | +183% (a season-end prize lump), then +63% | +4.2% (week 8, prize instalments); 16 of 17 weeks under 3% |
| Money supply, total change over 17 weeks | €50m → €280m | about €50m → €62m |
| Transfer price index (median fee ÷ market fee) | 0.50 (fees at the band floor) | 2.50 (release clauses only; cheap passes are refused) |
| Wage index (median auction wage ÷ asking wage) | 1.2-1.3 | 1.1 (second price) |
| Gini of squad value, all clubs / managers, season 3 | 0.066 / 0.170 | 0.068 / 0.150 |
| Colluding pair: moves between them, seasons 1-3 | 5 / 4 / 4 (€355k-€620k at 0.5× value) | 0 / 0 / 0 |
| Newcomer (weakest club of a lower group) | 9th, then 14th of 20 | 6th, then 1st of 20 |
| Burned by levy, agents, luxury tax and upkeep | — | €13.1m (luxury tax €344k) |
| Giant-killing bonuses / release clauses paid | — | 82 / 7 |

Reproduce: `node tools/econ_stress.mjs` and `node tools/econ_stress.mjs before`. Each takes about 45 minutes on 2 cores.
