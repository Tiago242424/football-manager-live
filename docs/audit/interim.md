# Interim: transfers + matches (4 of 5 runs: La Liga, Premier League, Serie A mods + no-mod; Bundesliga re-running)
- Transfers between the two managers: offer/counter/accept 4/4, reject 4/4, below-minimum blocked after 21 Dec 4/4, transfer list + buy now 8/8, one-clause-a-week 4/4.
- Sell-on deal (Miguel buys Tiago's player at 110% + 15% sell-on): 0/4 - the player refuses ("much smaller club"), a rule, so sell-on payout is untested. Release clause 0/4: the chosen players have no clause (clauseOf=0, top-quarter clubs). AI buy 5/8 ("not a computer-run club" on some picks).
- Matches: 60/60 results recorded identically on both devices, table 20/20. Node replays give the same scores as the browser (deterministic).
- HIGH bug: scorers/ratings are lost for ~85% of matches (51/60 results have st=[]): statsOf adds a 6th field for cards/injuries (index.html statsOf), but the result validator (index.html ~11823) requires every row to have length 5, so one booked player drops the whole sheet. Not fixed (replay-affecting); fix = accept length 5 or 6.
- Friendlies T v M impossible in the public world: the `match` event only accepts clubs 0-7 (Miguel is club 20). 0/12.
- Match stats (60 replays): goals/game 1.5-2.1 (target 2-3.2: low), shots 22-24 (ok), xG 2.4-2.8, ~11 shots/game from 20 m+ but 0 goals from range in 60 matches.
- Mod leagues play exactly like the no-mod world (same seeds/squads; mod only renames) - expected before UGSTAT_T.
Screenshots: shots/audit/r4-deal-picker-ok.webp, r4-deal-accepted-ok.webp, r4-deal-below-min-ok.webp, r4-table-ok.webp
