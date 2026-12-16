# Match benchmarks (real league data) and offside law

Targets for `tests/gameplay_test.py`. Every tested range below comes from a cited source; anything that could not be sourced is marked **untested**. Fetched 15–16 Dec 2026.

## League averages

| Metric | Premier League | La Liga | Liga Portugal | Source |
|---|---|---|---|---|
| Goals per match | 2.88 (2024/25, first 100 games); 3.28 (2023/24); 2.87 (2024/25 full: 1,091 goals / 380); 2.8 (2025/26) | 2.59 (2025/26, 182 games) | 2.57 (2024/25, 793 goals); 2.53 (2024/25, 233 games) | Opta Analyst [1]; premierleague.com [2]; FootyStats [3][4][5]; futbol24 [6] |
| Offsides per team per match | 1.58 (2025/26, from team totals, range 1.16–2.03); 1.69 (3.38 per match, 2025/26) | 1.92 (2025/26, range 1.34–2.74); 1.99 (3.97 per match) | 1.74 (3.47 per match, 2024/25) | playerstats.football [7][8]; FootyStats [3][4][5] |
| Shots per team per match | 12.2 (24.41 per match, 2025/26) | 12.5 (24.97 per match) | 13.8 (27.66 per match) | FootyStats [3][4][5] |
| Fouls per team per match | 10.7 (21.46 per match) | 12.5 (25.01 per match) | 13.8 (27.52 per match) | FootyStats [3][4][5] |
| Yellow cards per match | 4.2 (2023/24, then an all-time high); 5.1 (2024/25 first 100 games) | not sourced | not sourced | Opta Analyst [1] |
| Corners per team per match | 5.1 (2024/25; team range 3.7–6.7) | not sourced | not sourced | statz.ai [9] |
| Home / draw / away | 45 / 26 / 29 % | 46 / 26 / 28 % | 43 / 26 / 31 % (2024/25) | FootyStats [3][4]; futbol24 [6] |

## Test ranges derived from these numbers

The test range spans the lowest to the highest league value above, plus about 10% on each side for sampling noise over 200 matches.

- Goals per match: **2.3–3.3** (league values 2.53–3.28).
- Offsides per team per match: **1.4–2.2** (league values 1.58–1.99; team extremes 1.16–2.74 allowed per tactic group). This replaces the 1.5–3.5 in the brief, since 3.5 is above every real team.
- Shots per team per match: **11–15** (12.2–13.8).
- Fouls per team per match: **9.5–15** (10.7–13.8).
- Yellow cards per match: **3.8–5.6** (4.2–5.1, Premier League only).
- Corners per team per match: **4.0–6.2** (5.1, Premier League only; reported, and the team range 3.7–6.7 is the hard bound).
- **Untested (no source found):** red cards per match, possession spread between teams, and how often the stronger side wins. These are printed in the table but not asserted. The home-win share (43–46%) is not the same thing as "the stronger team wins", so it is not used as that target.
- Sanity checks, not statistics: no stuck ball (the ball is never left dead in open play for more than 10 s), no player more than 3 m off the pitch, every match reaches full time.

## Law 11 — Offside (IFAB Laws of the Game)

Taken from theifab.com/laws/latest/offside [10]. That page offers 2025/26 and 2026/27; the clauses below have the same substance in both.

- **11.1** "It is not an offence to be in an offside position." A player is in an offside position if any part of the head, body or feet is in the opponents' half (excluding the halfway line) and is "nearer to the opponents' goal line than both the ball and the second-last opponent". Hands and arms are not counted. A player level with the second-last opponent, or with the last two opponents, is not in an offside position.
- **11.2** A player in an offside position when the ball is played or touched by a team-mate "is only penalised on becoming involved in active play": interfering with play, interfering with an opponent, or gaining an advantage from a ball that rebounds or is deflected off the goalpost, crossbar, a match official or an opponent, or that is deliberately saved. A ball deliberately played by an opponent resets offside (an inaccurate play still counts as deliberate), except a deliberate save.
- **11.3** "There is no offside offence if a player receives the ball directly from" a goal kick, a throw-in or a corner kick.
- **11.4** The referee awards "an indirect free kick where the offence occurred, including if it is in the player's own half".

### How engine 12 implements it

| Clause | Engine 12 |
|---|---|
| 11.1 position at the moment of the play | `offsideIds` runs at every kick (pass, free kick, shot, keeper's distribution from the hands) and at every header by a team-mate. It stores the ids, each player's margin in metres, and the line x. |
| 11.1 opponents' half, ball, second-last opponent | margin = attacker − max(ball, halfway, second-last opponent), all measured toward the goal |
| 11.1 level is onside | a margin of 2 cm or less is onside (players are points; 2 cm is about the width of a drawn VAR line) |
| 11.2 only when involved | penalised only when the flagged player receives or heads the ball. Interfering with an opponent (blocking the keeper's view) is **not modelled**. |
| 11.2 deliberate play resets, deflection or save doesn't | a defender's reception, tackle or kick clears it. Shot blocks and goalkeeper saves (held or parried) no longer clear it. |
| 11.3 goal kick, throw-in, corner | no judgement from these. A keeper's kick or throw from his hands is judged, which engines up to 11 got wrong. |
| 11.4 indirect free kick where it happened | the indirect free kick is taken at the offender's position when he became involved |

## Sources

1. Opta Analyst, "Premier League 2024-25 data trends": https://theanalyst.com/articles/premier-league-2024-25-data-trends-stats
2. premierleague.com, "The 2024/25 Premier League season in numbers": https://www.premierleague.com/en/news/4316617
3. FootyStats, Premier League: https://footystats.org/england/premier-league
4. FootyStats, La Liga: https://footystats.org/spain/la-liga
5. FootyStats, Liga Portugal: https://footystats.org/portugal/liga-nos
6. futbol24, Primeira Liga 2024/25 statistics: https://www.futbol24.com/national/Portugal/Primeira-Liga/2024-2025/statistics
7. playerstats.football, Premier League offsides: https://playerstats.football/premier-league/stats/offsides/previous
8. playerstats.football, La Liga offsides: https://playerstats.football/la-liga/stats/offsides/previous
9. statz.ai, Premier League corners 2024/25: https://statz.ai/competitions/premier-league/corners?season=2024-2025
10. IFAB, Law 11 Offside: https://www.theifab.com/laws/latest/offside/
