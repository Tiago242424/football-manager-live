# Master prompt 6: market integrity and anti-cheat

Goal: no manager can create money, steal players or rig the market, whether through a modified browser, scripts or collusion with a mate. Supabase is the authority (prompt: agent/supabase).

## Threats to cover
1. **Forged events:** wrong uid, another club's player, fake amounts, unknown types or prototype keys.
2. **Money creation:** negative fees, overflow, repeated refunds, and double-spending when two bids land at the same moment.
3. **Replay and timing:** backdated events, actions after a deadline, re-sending the same event id.
4. **Collusion and wash trades:** two managers passing a star for €1 and back, feeding a friend's club, or loan or deal loops.
5. **Bid manipulation:** shill bidding on your own listing, sniping with scripted floods, bid-and-retract.
6. **Multi-accounting:** one person running several managers in a world.
7. **Data tampering:** direct table writes via the anon key, and editing localStorage or IndexedDB to change state.

## Required defences
- **Server validation** in the Edge Function using engine/econ.js:
  - every economy event is checked against the replayed state at its server timestamp;
  - an invalid event is stored in `fml_events_rejected` with a reason and ignored in every replay, on the server and the client alike.
- **Fair-value band:** transfers and direct deals between humans must fall within a band of the player's value, for example 0.5×–2.5× (CR.fair already exists; enforce it server-side). Anything outside the band is rejected.
- **Wash-trade rule:**
  - the same player can't move between the same two clubs twice within 14 days;
  - a club can't buy back a player it sold within 7 days;
  - net money flow between two human clubs is capped per season.
- **Bid rules:**
  - no bids on your own listing;
  - a minimum increment;
  - bids are binding: no retraction;
  - a late bid extends the auction by 2 minutes;
  - per-manager rate limits (25 events per 10 s already exist; add 5 bids per minute).
- **Idempotency:** a unique (world, uid, client event id) constraint, so a re-sent event is a no-op.
- **RLS:**
  - anon and authenticated users may only INSERT into fml_events, through the guard;
  - state tables are read-only;
  - no UPDATE or DELETE anywhere;
  - backups and private schemas are hidden.
- **Multi-account signal:** flag (don't block) managers in a world who share a device fingerprint hash or IP hash. Store only hashes, in `fml_flags`, for the commissioner to review.
- **Audit:**
  - a Commissioner screen lists the world's rejected events, flags and the biggest transfers;
  - the commissioner can void a transfer through a signed `void` soc event, replayed like everything else.

## Tests (tests/integrity_test.py, ports 9311–9320)
Each attack above gets a test proving it is rejected or flagged, on both the server and the client. The test also checks that honest play is unaffected.

## Done means
All attack tests pass, the production log still replays identically, and the report lists every rule with its threshold.

## Part 2: economy safety levels (16 Dec, Tiago)
The rule: no player, honest or cheating, can push the economy to where it breaks a league or a world.

### Hard limits, enforced in the replay on both server and client, from 17 Dec
| Lever | Limit |
|---|---|
| Club cash | Floor −€2m. At the floor the club can't buy or bid, and the board forces sales or a loan. Ceiling €250m: income beyond it is taxed at 90%. |
| Money entering a world per day | Income sources (gate, prizes, sponsors, TV, brand deals) are capped per club per day at 3× the league median income. Any surplus is not paid. |
| Pro-mode investment (wallet → club) | Max €1m per week, and only from salary actually earned. |
| Transfer fee | 0.5×–4× of market value (existing band). There is also a hard cap per world of 10× the world's median value. |
| Wages | Max 3× the fair wage, and a club's wage bill can't exceed 70% of its 28-day income (renewals and signings are refused above that). |
| Squad size | 16–30. AI clubs get free youth when they fall below 16, so they never collapse. |
| Loans | Max 2 at once, never while in debt, and total debt ≤ 50% of the stadium and facilities value. |
| Facilities and stadium | One build per facility at a time, one level at a time, paid upfront or by loan. |
| AI clubs | Their cash never drops below €0: a stabiliser sells surplus players or takes a reserve grant. This keeps every league playable. |
| Ratings and morale | Morale is clamped to 0–1. Training gains are capped per day and per season, so no grinding. |
| Prize money | Fixed tables per league. Nothing a manager does changes them. |

### Inflation watch
- **Daily metrics per world:** total cash, the median value and wage, and the top club's share of total cash.
- **Server alerts:** if total cash grows more than 8% a week, or one club holds more than 25% of a world's money, the server writes a row to `fml_flags`.
- **Automatic step:** taxes on income above the median rise 1% per week (max 10%) while inflation is above 8%. This is deterministic and logged.

### What a player can and cannot touch
- **Can:** make choices, such as bids, wages, tactics and builds. Every choice is checked against the replayed state at the server time.
- **Cannot:**
  - write state, since the tables are read-only and the guard only accepts events;
  - change limits, prices, prize tables or the time;
  - get around rejection: their client may display anything, but the server state is the truth and the other managers see the server state.

### Tests
- **Simulations:** a 1-season stress run with scripted "greedy" managers (max bids, max wages, loan spam, wash pairs) and an honest control league.
- **Pass:** no club breaks the floor or ceiling, world cash growth stays ≤ 8% a week after stabilisers, AI clubs stay solvent, and the honest league is unaffected.
