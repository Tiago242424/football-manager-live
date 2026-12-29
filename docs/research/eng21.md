# Engine 21

Built on engine 20 (never live). Ideas read, no code copied, from: Open Football (ZOXEXIVO/open-football), FootballEngine (DeltaBitsSystem/FootballEngine), the published Football Manager 27 and FM21 match engine notes. Yardstick: SkillCorner Open Data (MIT), real broadcast tracking.

| per match | real | engine 20 | engine 21 |
|---|---|---|---|
| average pass, m | 18.2 | 12.4 | 17.8 |
| passes over the long limit, % | 11.2 | 1.1 | 3.7 |
| nearest opponent to the ball, m | 7.3 | 3.9 | 4.8 |
| sprints per team | 138 | 184 | 141 |
| time walking, % | 36 | 26 | 29 |

Six matches for 21, twelve for 20.

## Causes found and changed
- Every pass cancelled all runs. Runs now outlive a pass.
- After any change of possession one defender chased for five seconds; that was on almost half of the time. Now about two, by pressing setting.
- Defenders reached too many passes, so a 20 m ball was never worth it.
- In front of goal defenders guarded spaces. Now each dangerous man has one marker, who keeps him or passes him on.
- Four places in the box (near, centre, far, cut-back), one man each; he waits off his marker until the ball is about to come.
- One-twos, the switch to the free side, patience in the own third.
- "Counter" paid for any forward pass, even one that would not arrive, and held the full-backs far too deep. Expected goals with it: 1.21-2.80 before, 1.33-1.46 now.

## Known weak points
Crosses are too few (9 a match). Sitting deep creates too little (0.5 expected goals against 1.5). Teams spend too little time in their own third. Attackers do not stay on the last line in the build-up.

## Keeper dives (29 Dec)
Watched in another football game (one full match, close replays of three dives; observed only, nothing copied): the keeper's disc goes long and flat towards the ball, his arms reach out, he lands, rolls and is up again in about a second. Ours, drawn only: a push-off when the ball is 0.4 s away, full stretch along the goal line, gloves on the ball for a save and half a metre short when beaten, legs behind, a shadow while he is off the ground, then he gets up. Code: `bcKeeper` in index.html (what), `dive` in js/pieces.js (how it looks).
