# Button accuracy audit

Tool: `tests/buttons_audit.py` (Playwright, Chromium). 16 screens (overview, squad, training, stats, dynamics, medical,
market, academy, finances, club, grounds, kits, calendar, inbox, skills, lobby) at 1470x920 (min hit 40 px) and
390x844 touch (min hit 44 px). Hit size is measured by probing `elementFromPoint` outward from each centre, so hit-slop
children count. Only the top layer is audited (the legacy `#hub`/`#top` under `#front` is excluded).

| Metric | Desktop before | Desktop after | Phone before | Phone after |
|---|---|---|---|---|
| Clickables audited | 588 | 588 | 420 | 420 |
| Hit area under minimum | 182 | 48 | 166 | 108 |
| Covered at centre | 13 | 13 | 19 | 12 |
| Overlapping hit rects | 11 | 5 | 86 | 73 |
| Nested clickables / swallowing children | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Press feedback that shrinks the box (CDP :active) | 224 | 224 (guarded) | 466 | 466 (guarded) |
| Edge press during .97 scale lands on parent | yes | no (test) | yes | no |

Fixes
- `js/buttons.js` hit slop: invisible child span grows sub-minimum targets, clamped half-way to any neighbour.
- Phone top nav pills and theme/sound buttons (clipped by overflow): transparent border + `background-clip: padding-box`, same look, 44 px.
- Press guard: a press starting on a button and released inside its original rect clicks that button (the scale no longer drops edge clicks onto the parent row).
- Double-fire: second click of a double-click on `[data-o]` actions is dropped (steppers and `+`/`−` excepted).
- Grounds map labels overlapping each other are stacked (`translate`), 0 overlaps.

Remaining (by design / follow-up)
- Desktop small: table rows `tr[o=player]` 35 px tall (dense table, full-width), `wsback` 36x39 (neighbour clamp), stat category rows 32–36 px.
- Covered: items scrolled under the fixed ticker / phone tab bar / Ctrl+K hint; they scroll clear.
- Phone overlaps: player ticker chips and fixed tab bar crossing scrolled content; grounds zoom controls vs labels mid-animation.
- Shrink count stays (visual .97 press kept by request); the guard makes it harmless.
