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
