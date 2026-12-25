# Depth: transfers, training, press, money and engine 19

From `DEPTH_T` (26 Dec 2026 12:00 UTC) and, for the match, `ENG19` (kick-offs from 26 Dec 2026 18:00 UTC). Nothing earlier replays differently (tests: `/tmp/ec` fingerprint, `tests/rules_test.mjs`, `tests/depth_rules_test.mjs`, `tests/depth_test.py`).

## Talks with a computer-run club (`deal`, act `talk`)
Price = market fee x k, k from 1.25 to 2.6: 1.7, +0.45 top three in his squad, +0.15 in the eleven, -0.35 outside the best 15, +0.2 short in his position, -0.3 / -0.15 under 7 / 14 days of contract, -0.2 from 31, +0.25 a prospect, -0.15 a poor club, -0.1 to +0.15 the club's temper; x0.95 with Negotiators.
Package = fee x (1, 0.95 in 2 weekly payments, 0.88 in 4) + 0.6 x appearance bonus (due after 5 matches) + sell-on share x market fee x 0.9. Limits: fee at least half the market fee; fee plus bonus at most four times.
Agent: base = the higher of his fair wage and 97% of today's; +35% per unit of reputation gap; x0.92 key, 1 first team, 1.1 rotation, 1.03 prospect (21 or younger); less 0.8 x signing bonus / 28 a day; never under 80% of base. A promise nobody would believe is refused.
Five tries (a very low bid counts two, an agent's no counts half), then two days of silence. Later payments may not exceed ten days of income (floor EUR 200k).
Promised key or first team: benched twice (three times) he feels lied to (-40% morale); six matches played, +20%.

## Computer clubs bid for managers' players (act `avail`, `bid`)
Listed players: 55% a day each, two a day, three open at most. Others: 16% a day for one of the best nine. Offers 0.72 to 1.1 x market fee, hidden maximum 0.88 to 1.2 x; two days. Asking above the maximum twice, or 1.6 x above it, ends it. Three sales a week, 12% levy, squad of 16 at least, seven days after signing. Loans: 14 days, and a player of 23 or younger improves. The lowest price to buy (1.25 x) is above what selling ever brings after the levy (1.06 x), so there is no loop.

## Managers' deals
A fee may be split in 2 or 4 weekly payments (event field `parts`; the rules are ready, no button yet).

## Training
One-to-one work (`campus`, k `prog`): 2 places + 1 per training centre level; 0.016 a day x (1 + 0.12 level) x 0.6 / 1 / 1.5 x speciality 1.5 x age 1.4 / 1.1 / 0.8 / 0.45, 15% of it at his ceiling, inside the daily and season caps. Condition -2 / -5 / -10% a day.
Specialities (`econ`, act `spec`, level 2 up, first free, then EUR 100k and 14 days): skills hall or power gym; recovery pools (+2% an hour) or injury prevention (x0.75); young players (22 and under x1.6, others x0.8) or the whole squad (x1.15); sharper reports (two points) or negotiators (-5%).

## Press
After a result, one more thing: promise to win the next league match (+8% / -8% squad morale), praise a player (+12%), or ask one for more (-5% now; +20% with a rating of 7, else -8%).

## Engine 19
Home edge follows how full the ground is (0.05 + 0.7 x fill, was a fixed 0.35); wider pace differences; flair decides who tries to beat a man and helps him do it; a lower bar to shoot, more efforts from range; crosses blocked behind for corners; own instructions for one player (`orders`): shooting, dribbling, runs, passing, pressing.

### What a plan costs (added 25 Dec)
How much a side risks = 0.5 x line + 0.3 x press + 0.35 x mentality (each from its middle setting; about -1.15 to 1.15). Brave: more runs and through balls against it, its men are caught up the pitch for five seconds after losing the ball, its tackles miss more often, high pressing costs more legs. Deep: more shots blocked, harder to pass through, better tackling, a forward left up, and it breaks quickly when it wins the ball. Slow tempo passes more cleanly, high tempo less. The balanced plan plays exactly as before.
Equal sides, 24 matches each, chances for / against a balanced opponent (expected goals): balanced 0.94 / 0.97, everything forward 1.47 / 1.26, everything back 0.67 / 1.06. Before: everything forward +1.06 net, everything back -0.65 net (16 matches, chances only).
