# WLF season pass (agent/wlfseason) — progress
Done (all rule changes gated WS_T = 20 Dec 2026 18:00 UTC):
- Bugs: friendlies any club index; prodigy release at the announced 12:00 (econ item yrel); youth fees feeY = 25% capped €120k; reveal marked seen on open; private league create/join restored in a closed panel on home.
- Top bar (desktop): back/forward, crest, 6 sections (Home badge via data-n), search, bell, settings, date, Continue → "Tasks (n)" when the season plan is missing. Rail hidden by CSS #wsseason.
- Pre-season screen (wsgo): season plan / camp / friendly offers; new event "wsp" handled in econ (WSP tables next to WS_T).
- Inbox "Tasks" filter + board items; home cards "cal" and "pre"; finances tabs Overview / Cash ledger / Income & forecast / Debts & credit + team profile side panel.
- Tests: rest_test and fair_test updated for the new spec. unread() memoised (trade_sim 6i click hung pre-gate).
Open: verify trade_sim (default) 6i; screenshots in shots/wlfseason; no reference images 09-16 exist in docs/research/wlf-play.
