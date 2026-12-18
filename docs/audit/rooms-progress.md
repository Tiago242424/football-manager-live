# Rooms progress

- Engine: RSHOP table + econ act "room" (index.html), gated ECO2_T; tests/rooms_test.py 19/19.
- UI: 12 shop rooms (ROOMS entries, placeholders until art lands, stadium picks art/stadium-l<lvl>), rs-* close-up panels with price, effect, pips left, Buy + refusal reason; rbuy handler; team-talk backdrop uses halftime-dressing / prematch-tunnel art.
- tests/rooms_ui.py 23/23, shots in shots/rooms/.
- Deviations: "World map" boosts scouting (half-price reports, +1 trialist/week) instead of adding youth-auction prospects (prodigy list is fixed per world); "Invite a trialist" reveals a free/youth player's potential rather than creating a player; no full-time team talk exists, so fulltime-pitch is unused.
