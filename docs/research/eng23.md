# Engine 23

Engine 22 went live at Tiago's request before tuning was finished. Engine 23 is the same football with the scoring corrected. Behind `E23`; 22 and older replay unchanged.

- Clean through, the striker decides in one place only. In engine 22 the normal passing logic could take over and he slowed down and passed backwards.
- One-on-ones, forced (`tools/eng20/oo.js`): 30% scored over 300; a very good striker 53%, a poor one 19% (150 each).
- Corners (`tools/eng20/rt2.js`, 150-300 per routine): about 3% scored overall; in engine 22 the trained penalty-spot routine scored 21%. Contested headers often drop loose, keepers reach headers from further out, the marker attacks the ball.
- Very defensive sides break when they win the ball.

## Measured
30 neutral matches on the final code: goals 3.27 (xG 3.22), shots 24.8, on target 9.9, corners 9.2, yellows 5.3, pass accuracy 77%, one-on-ones 19 of 68, offsides 1.5 (real about 3-4, still too few).
Tactics against neutral, 14 matches each (28 for very defensive), measured before the last scoring changes: net xG within 0.6 for all but very defensive (-0.7).
