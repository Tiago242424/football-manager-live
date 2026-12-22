# What else could the game have? What open-source football projects offer (22 December 2026)

Method: GitHub search for football managers, sports sims, football analytics, fantasy tools, text generators, page turning, halftone and word lists; 24 repositories cloned to `/home/claude/ui-library/features/`, the README and licence of 12 larger ones read without a full clone. "Have it" was checked by searching this repository's `index.html` and `js/`.
Worth: how much a player would notice (1-5). Effort: S under a day, M a few days, L a week or more.
Licences: GPL, LGPL, AGPL, "all rights reserved" and repositories without a licence were read for ideas only. Nothing was copied from them.

## Management games

| Repository | Licence | Idea worth having | Have it? | Worth / effort |
|---|---|---|---|---|
| openfootmanager/openfootmanager | GPL-3.0 | News generated from world events, not only from your own club | **Built now**: The Sunday Whistle | 5 / M |
| zengm-games/zengm (Basketball GM) | Own licence, not open source | League history, all-time records, "statistical feats", awards race during the season | Partly before (club history). **Built now**: records and all-time table. Awards race: no | 4 / S |
| ho-dev/HattrickOrganizer | LGPL-3.0 | Opponent analysis from recent matches with a likely line-up | **Built now**: opposition report | 5 / M |
| minj/foxtrick | GPL-3.0 | Many small helpers on the pages people already use (copy line-up, last meetings beside a fixture) | Partly. Last meeting is on the report | 3 / S |
| ihofmann/open-websoccer | LGPL-3.0 | Live ticker for a whole round, hall of fame of managers | Ticker yes; hall of fame of managers no | 3 / S |
| DeltaBitsSystem/FootballEngine | GPL-3.0 | "How a goal is built": every goal shown pass by pass; goal clips picked by the game | **Built now** as a drawing in the paper; the reel exists in matches | 4 / S |
| ncklby/TheManager | MIT | International tournaments and national-team ranking from the same players | No. Needs new rules | 4 / L |
| EliFUT/android | Apache-2.0 | One-tap season for people with five minutes | Assistant manager covers part of it | 2 / M |
| ElliotJBall/FootballManagerSimulator | MIT | Text-only match for weak computers | No; low value for Steam | 1 / S |
| SportOS/open-goal | No licence | Taking control of a player for one moment | No. A different game | 3 / L |
| tozmoz/FMLibreEditor | GPL-3.0 | Search everything with Ctrl+K; an editor for offline saves | Ctrl+K yes. Editor: no, it would break the shared league | 2 / M |

## Football analytics

| Repository | Licence | Idea worth having | Have it? | Worth / effort |
|---|---|---|---|---|
| probberechts/d3-soccer | BSD-3 | Clean pitch, heat map and shot layers for the web | Own SVG pitches already | 2 / S |
| andrewRowlinson/mplsoccer | MIT | Pass sonars, pizza charts, juego-de-posición zones | Radar, polar and pass map yes; pass sonar no | 3 / S |
| ML-KULeuven/socceraction | MIT | Value of every action (VAEP, expected threat): who really moved the ball forward | No. xG only. The engine keeps passes, so expected threat is possible from the replay | 4 / M |
| PySport/kloppy | BSD-3 | One coordinate system for both teams, whichever way they attack | **Used as an idea** in the match files | 3 / S |
| Friends-of-Tracking-Data-FoTD/LaurieOnTracking | MIT | Team shape with and without the ball; pitch control | **Shape built now** (whiteboard). Pitch control: no | 4 / M |
| floodlight-sports/floodlight | MIT | Distance, sprints and metabolic load per player | Distance yes; sprint and load no | 2 / S |
| martineastwood/penaltyblog | MIT | Team ratings and result forecasts (Elo, Dixon-Coles) | No forecast in the game. A "pundits' forecast" in the paper would be cheap | 3 / S |
| probberechts/soccerdata | Apache-2.0 | Historic Elo curve of a club | No. All-time table built now; an Elo curve would sit next to it | 3 / S |
| Dato-Futbol/passing-networks | No licence | Pass network that shrinks to the main links | Yes, in the match report | 1 / S |
| devinpleuler/analytics-handbook | MIT | Explaining a measure where it is used | Partly. The paper explains xG in words | 3 / S |
| statsbomb/statsbombpy | No licence file | Event detail: under pressure, first time, body part | Mostly recorded by engine 16 | 2 / S |
| JaseZiv/worldfootballR | GPL-3.0 (stated in its package file) | Match logs per player across seasons | **Built now** as the player's album | 4 / S |

## Fantasy games

| Repository | Licence | Idea worth having | Have it? | Worth / effort |
|---|---|---|---|---|
| sertalpbilal/FPL-Optimization-Tools | Apache-2.0 | Side game: pick eleven from the whole league each week, points from real results | No. Needs a stored pick per manager: new event | 4 / M |
| amosbastian/fpl | MIT | Mini-league table for that side game | No | 3 / S |
| vaastav/Fantasy-Premier-League | MIT | Form over the last five rounds beside every name | Partly | 2 / S |

## Text, paper and chat

| Repository | Licence | What for | Outcome |
|---|---|---|---|
| galaxykate/tracery | Apache-2.0 | Grammar-based text | Idea used, engine written again with a seed, a memory and conditions |
| Nodlik/StPageFlip | MIT | Page turning | **In the game** (`vendor/page-flip`) |
| javocsoft/grabfold | MIT | Page turning | Read, not needed |
| 9am/img-halftone | MIT | Newspaper dots | Method followed in `halftone()` |
| ecgang/halftone-ui | MIT | Printed surfaces | Read, not used |
| rough-stuff/rough | MIT | Hand-drawn lines | **In the game** (`vendor/rough`) |
| bubkoo/html-to-image | MIT | A page as a PNG | Method followed, no code taken |
| dsojevic/profanity-list | MIT | English word list with severity | **In the game**, filtered |
| thisandagain/washyourmouthoutwithsoap | MIT | Portuguese word list | A few entries **in the game**; most of its Portuguese is machine-translated (it lists "bolas", "mesa" and "pinto") |
| LDNOOBW/List-of-Dirty-Naughty-Obscene-and-Otherwise-Bad-Words | CC-BY-4.0 | Better Portuguese list | Not on our allowed list, so not used |
| coffee-and-fun/google-profanity-words | MIT | English list | Read, not needed |

## What I would build next, in this order
1. **Expected threat** in the match report and the paper: who carried the attack without scoring. Reading only, no new rule.
2. **Awards race** during the season, on the honours board. Reading only.
3. **Pundits' forecast** in the paper, with a running tally of how wrong they were. Reading only.
4. **Weekly eleven** (fantasy side game between friends). Needs one new event type, so a decision first.
5. **Elo curve** per club beside the all-time table. Reading only.
