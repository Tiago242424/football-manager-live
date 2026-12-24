# FM27 match engine and match day, compared with ours (24 December 2026)

What it is: a list of what the newest big football management game says and shows about its match, checked against this game's code. Nothing was copied, decompiled or extracted: the sources are its public pages, patch notes, articles and videos. One source (marked *) is a fan's reverse-engineering report, so its numbers are unofficial.

Sources: the publisher's match day and Tactical Tweaks pages; patch notes 27.2.0 (fmscout); the engine article on fmportugal.net; 2D view articles (soccergaming, operationsports); player reports (fm-arena, strikerless)*; two screen recordings supplied by the owner.

## Match day

| There | Here before | Here now |
|---|---|---|
| Teams walk out, several cameras | 3D only, big grounds | 3D, and seen from above in the 2D view, on low quality and in small grounds |
| Special look for licensed competitions | names and score bar | badge on the centre circle, trophy, score bar, straps and line-ups in the competition's colours (real badges only from the player's own mod) |
| Tifos, scarves, phones, big flags | yes | yes |
| Fireworks, torches, paper | smoke only | at the walk-out, after a home goal; more on cup nights |
| Free look round the ground | no | "Free camera": drag, wheel, arrow keys, Esc |
| Pitch wear, wet grass, swept snow | wear, rain, snow | same (snow does not build up during a match) |
| Daylight that changes over 90 minutes | fixed hour | not yet |
| Crowd dressed for the weather | no | not yet |

## Engine

| There | Ours (engine 16) |
|---|---|
| About 0.25 s a step, half the players re-decide each step * | 0.02 s a step, 50 a second |
| Speed and acceleration by attribute, a sprint reserve that empties | yes, both |
| One against one: close, hold, pick the moment | yes (engine 10) |
| Runs to near post, far post, arriving late | yes, one named late runner per attack |
| One-touch tactical changes during the match | yes: urgency, longer passing, width, ease the press, swap wingers, keeper forward; for the team only, not for one player |
| Shouts that change the mood | yes, six |
| Tactical effectiveness from training | yes |
| Home edge that grows with the crowd * | a fixed edge, the same in an empty ground |
| Skill moves by flair and dribbling | feints by dribbling, agility and pace; flair has little effect |
| Offside with deflections and saves | yes (engine 12) |

## Measured

Full matches between two generated sides, no managers. Real-football figures are rounded averages for a top European league, from docs/research/match-benchmarks.md where it has them.

| Per match, both sides | Ours, engine 16 (24 matches) | Real leagues |
|---|---|---|
| Goals | 2.1 | 2.5 to 2.9 |
| Expected goals | 2.0 | not sourced |
| Shots | 20.3 | 24 to 28 |
| On target | 6.8 | not sourced |
| Corners | 7.7 | about 10 |
| Fouls | 24.8 | 21 to 28 |
| Yellow cards | 5.2 | 4.2 to 5.1 |
| Offsides | 4.7 | 3.4 to 4.0 |
| Passes, completed | 1,100, 84% | not sourced |
| Distance per outfield player | 9.4 km | about 10 km, not sourced here |

With 24 matches the goal figure can be off by about 0.3 either way. Too few shots and corners is the clear gap.

The unfinished "engine 18" draft was measured on the same matches and is rejected: 6.3 goals and 44 shots a match.

## Proposed next rules (nothing switched on)

Each changes results, so it would be a new engine number from a date, and old matches keep replaying on their own engine.

1. Faster top speed for quick players and a little more running without the ball.
2. A home edge that follows how full the ground is.
3. Tactical tweaks for one player, not only the whole team.
4. Flair decides who tries a trick, and how often it fails.
5. More corners from blocked crosses and shots.
