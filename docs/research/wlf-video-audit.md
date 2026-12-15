# World League Football: feature audit (15 Dec 2026)

Sources: Steam store page for app 5484940 (feature text, fetched 14 Dec copy). YouTube and Steam news pages gave no usable transcripts from here, so the store text is the main source. We copied no art, names or logos. Matches and training stay 2D (a 2D match inside the 3D stadium).

| # | WLF feature or screen | Ours | Note |
|---|---|---|---|
| 1 | Huge database (158 countries, 4k clubs) | partial | 6 league packs, one per world |
| 2 | Tactics board, drag players, roles adapt | have | Team sheet and roles |
| 3 | Named tactical systems (positional, direct, wing overload, low block, high press, counter-press) | **built** | `SYSTEMS` on the Tweaks panel |
| 4 | 2D match with pitch control and team shape overlays | have | X-Ray |
| 5 | X-Ray: pass network, buildups, sprints, xG race, momentum | have | |
| 6 | Stadium shaped by capacity and tiers | have | 5 levels |
| 7 | Tifos, flags, flares, smoke, banners | have | 3D stadium |
| 8 | Fan walkouts, objects thrown, referee pauses | missing | needs a Sim event |
| 9 | Mid-match weather change, muddy turf | partial | weather is fixed per match |
| 10 | Pitch management: turf care, mowing, renovation | **built** | wear, gate cut, care and renovation |
| 11 | Broadcast rights and packages per league | have | 8 fictional channels |
| 12 | Broadcast camera cuts | have | |
| 13 | Semi-automated offside lines and a VAR monitor | partial | VAR moments, no offside lines |
| 14 | Technical area: confront the fourth official, speak to the stands | partial | shouts and team talks only |
| 15 | Manager warnings and cards from the referee | missing | |
| 16 | Player visits the office; starting-place promises recorded | partial | office room, no promises |
| 17 | Press conferences, choose the frequency and the reporter | **built** | post-match conference: tone, morale, fine |
| 18 | Kit design | have | Kit studio |
| 19 | Watching cup draws | have | `cupdraw` |
| 20 | Post-match social feed | have | Social feed |
| 21 | Reply to fans and rivals, digs at referees, fines and bans | partial | the press referee fine covers part |
| 22 | Burner accounts | missing | low value |
| 23 | Negotiate with clubs, players, agents | have | contract talks |
| 24 | Delegate transfers to a Sporting Director | missing | large |
| 25 | Medicals on signings | have | |
| 26 | Satellite academies abroad | have | academies abroad |
| 27 | Start as youth or second-team coach, or unemployed | partial | Pro mode, between jobs |
| 28 | TV punditry while unemployed | have | |
| 29 | Pro mode: licences, family calls, house, brand deals, savings | have | Pro mode |
| 30 | Arcade mode | partial | Pro is opt-in; the default plays as arcade |
| 31 | World League 128-club tournament | partial | continental cup |
| 32 | Classic leagues, cups, continental | have | |
| 33 | Mods: badges, faces, names, stadiums, balls, broadcast, UI skins | partial | badges, faces, names and leagues |
| 34 | Home screen panel layout | have | drag to reorder |
| 35 | Light and dark themes | have | |
| 36 | Weekly training: one decision or delegate to staff | partial | sessions are manual, no delegation |
| 37 | Many interface languages | missing | English only |
| 38 | Team report | have | |
| 39 | Sponsors and brand deals | have | |
| 40 | Contracts and renewals | have | |

Built in this round (branch agent/launch-audit): rows 3, 10 and 17. Next by impact per effort: 36 (training delegation), 16 (promises), 9 (weather change), 15 (touchline discipline). The Sporting Director (24) is a larger job.
