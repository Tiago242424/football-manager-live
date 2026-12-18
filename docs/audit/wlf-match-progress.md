# WLF match day: progress (agent/wlfmatch, 18 Dec 2026)

References: docs/research/wlf-play/17..28 + matches-log.md (untracked in main checkout: /home/claude/football-manager-live/docs/research/wlf-play).

## Design
- All in `wlfmatch.js` (loaded at the end of index.html; Caddyfile no-cache). Presentation only: reads `window.__fm.m`.
- index.html change: `window.__fm` also exposes `ME, cmd, NAMES, flip, paused, speed, say, colors`. `cmd` is the old dock's input path
  (solo `m.command`, online `Online.send` at a future tick) so replays/hashes are unchanged. Engine untouched.
- `body.wlfm` while a match is on screen: old dock/score/comm/qtac/#live hidden (still in DOM; tests click them by JS). Settings popover proxies every old dock button; "Show classic dock" brings it back.
- Prematch auto-shows at tick 0 unless `navigator.webdriver` (tests); force with `window.__wlfPre=1`.
- Full time: `#ftgo` is moved into the WLF full-time screen (same element and handler), moved back on close; "Report" shows the old #ft.

## Done
- Prematch, scorebug, two commentators (Rui pbp / Marta colour) from events, event pop-ups projected with Stadium.project, bottom bar + popovers (mentality/pressing, touchline shouts, speed 1x/2x/4x/Sim + Key moments/Highlights/Extended -> Online.setLevel), match centre (Stats/Players/X-ray/Feed), assistant suggestions (Apply -> cmd), pulse overlay, half-time, full-time.
- tests/wlfmatch_test.py (desktop; `--phone` for 390 px). Screens in shots/wlfmatch/.

## Tests (18 Dec)
- wlfmatch_test 10/10 desktop and 390 px; offside_rules 28; eng15 pass; parity 18/18; look 5/5; mkt 20/20; chat_deal 32/32 (flaky on main too); gameplay N=8 + Law 11 pass; playthrough --only=match 12/12.
- playthrough_test: the Stadium/classic click now goes through the WLF bar settings popover (old dock hidden in match).
- Side-by-sides: shots/wlfmatch/sbs-*.jpg (one per reference).

## Open
- Solo prematch is hooked at tick 0 (pauses); only the online friendly was walked in tests.
- Engine 15 stats rows (big chances from s.x15, key passes, km) appear once engine 15 is live (19 Dec 18:00 gate).
