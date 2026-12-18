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

## Next / open
- side-by-sides with each reference (shots/wlfmatch/sbs-*.png), 390 px pass, regression tests.
