# WLF parity matrix (16 Dec 2026)

Sources: `wlf-play/notes.md` with screenshots 00-08 and 01-mods, `wlf-video-audit.md`, `refs-fm/`. There is no `market-scan.md` yet. WLF is used as inspiration only: our own wording, art and code. No real names or images are in git.

**Status key**
- **have**: already shipped.
- **built**: shipped on this branch (`agent/parity`).
- **partial**: some of it exists.
- **missing**: none of it exists.

**Online adaptation rule.** Anything that touches money or matches is replayed from `fml_events` inside `econ()`. It only counts from **20 Dec 2026 18:00 UTC** (`FMPar.GATE`), so older matches and ledgers replay unchanged. A forged event fails the same checks in every browser.

## Navigation and Home
| # | WLF feature | Ours | Online adaptation |
|---|---|---|---|
| 1 | Top nav: Home / My office / Team / World / Transfers / Club, with a sub-tab row | built | `FMPar.SECT` maps all 18 rail screens; the rail stays; the section bar sits over every screen |
| 2 | Search, phone, notifications and settings in the header | partial | Inbox and Messages badges; no global search |
| 3 | "Pick starting XI" CTA | have | Continue ▸ / Tactics |
| 4 | Customisable dashboard: drag, resize, layout presets | built | Drag (have), three sizes, presets Manager/Matchday/Money; saved per user (localStorage + soc `pref`, so it follows the manager to every device) |
| 5 | Calendar strip, To do, Next match, Fixtures, League table, Inbox | have | |
| 6 | Transfer budget, Wages, Club finances, My standing cards | built | Read from the replayed ledger, so every friend sees the same numbers |
| 7 | News ticker | have | `tickerHTML` |
| 8 | Inbox tags (IMPORTANT) and categories MATCH/SQUAD/BOARD | built | Chips All / Important / Unread / Match / Squad / Board / Transfers / Finance with counts; group and IMPORTANT are derived from the item itself (`ibGrp`, `ibImp`), so every device agrees. Important: contract under 24 h, own injuries and bans, outbid, press due, debt or sacking news |

## Club
| # | WLF feature | Ours | Online adaptation |
|---|---|---|---|
| 9 | Kit preview Home/Away, "how it looks on the pitch", kit editor | have | Kit studio; preview with chest and back-of-shirt sponsor on Kit and sponsors |
| 10 | Primary sponsors (kit supplier, shirt) | have | FMBiz kit + stadium slots |
| 11 | Extra sponsors: back of shirt, sleeve, shorts, training ground, travel | built | `par` events `xsign`; daily fee = share of the reputation income rule × league place |
| 12 | Offer terms: years, bonuses, total, yearly/upfront | partial | Years, top-4 and cup-tie bonuses, daily fee; no upfront option (it would front-load cash in a short online season) |
| 13 | Negotiate / Accept | built | One counter per slot per week; seeded 55%: +12% or the offer is withdrawn for the week. It is the same roll in every browser, so it cannot be re-rolled |
| 14 | Let the board handle it | built | `board` act: each daily tick signs the balanced offer for empty slots |
| 15 | Commercial portfolio (annual income, active deals 0/7) | built | |
| 16 | Logos on kit and boards | built | Chest + back on the kit preview; extra sponsor names join the 3D LED boards (`Broadcast.setSponsors`) |
| 17 | Stadium 3D preview, cameras | have | 3D stadium (match); the editor uses a 2D stand preview |
| 18 | Seats pattern, two colours, swap / club colours | built | `look` act, cosmetic, validated hex |
| 19 | Goal net, pitch pattern | built | Net style and mowing pattern in `look` |
| 20 | Stand lettering, 18 chars | built | A–Z, 0–9 and `.'-` only; 18 chars |
| 21 | Expand | have | Stadium levels (`STAD`), linked from the editor |
| 22 | Ticket and season-ticket prices with attendance | built | `tix` act; the gate uses the price set before kick-off; live forecast under the sliders |
| 23 | Facilities campus with levels and effects | have | Facilities + campus (`FMCampus`) |
| 24 | Long-term programmes with cost and date, facilities fund | partial | Builds queue with a date; no separate fund |
| 25 | Academy abroad | have | FMBiz |
| 26 | Finances KPI strip: cash, transfer & wages, squad cost (70% rule), net debt, operating result | built | From the ledger over 28 days |
| 27 | Tabs: Overview / Cash ledger / Income & forecast / Debts | partial | Ledger and loans on the Club screen; Finances has Overview and Forecast (28-day cash from the ledger run rate against a wages-only floor, wages/income, contracts ending, debt) |
| 28 | Transfer-to-wage slider | built | `split` act. Advisory budget; the 70% rule is shown. Commissioner switch (before the start, with the band and draft): from **21 Dec 2026 18:00 UTC** (`FMPar.GATE70`) the board refuses wage and transfer bids from a human club whose daily wage bill is above 70% of its daily income. It is checked inside `econ()` at the bid's own time (refusals are listed in `econ().deny70`), so every browser replays the same refusals; renewals of the club's own players are exempt |

## Team
| # | WLF feature | Ours | Online adaptation |
|---|---|---|---|
| 29 | Squad table: position chips, +N positions, rating by band, fitness, morale, form, contract, value | have | One position colour scheme now (tokens) |
| 30 | B / U19 / U17 toggles | built | Squad page toggle Squad / B team / U19: B = seniors beyond the 16-man match squad, U19 = the academy squad (`FMMk`); U17 is not modelled (the academy has one youth squad) |
| 31 | Squad hexagon and KPIs | built | Squad page: best-eleven hexagon over the league average (dashed) and eight KPIs, for whichever group the toggle shows (`FMPar.squadProfile`) |
| 32 | Tactics, named systems, roles | have | |
| 33 | Training, delegation | have | |
| 34 | Medical & bans | have | Medical centre, grades |
| 35 | Data room | partial | Stats + X-Ray |
| 36 | Position colours on the lineup pitch | built | `txc pk-*` ring |

## Player profile
| # | WLF feature | Ours | Online adaptation |
|---|---|---|---|
| 37 | Header: face, position, club, age, value, contract, potential, OVR, prev/next | built | `fpprof`; own players only, so the full profile never leaks past the scouting fog |
| 38 | Profile hexagon (Attack/Creativity/Defence/Physical/Mental/Technical) | built | From `FMA.ofPlayer` |
| 39 | "What matters for a CB" bars with a teammate notch | built | Top weights of `FMA.W[fam]` |
| 40 | All attributes 1–20, grouped, colour bars | built | Technical/Mental/Physical/Set pieces/Defending (GK group for keepers) |
| 41 | Positions & roles pitch with suitability | built | `CR.ovrIn` per spot |
| 42 | Compare line | missing | |

## World, transfers, match, mods, press
| # | WLF feature | Ours | Online adaptation |
|---|---|---|---|
| 43 | Leagues, cups, continental, 128-club World League | partial | 6 packs, continental cup |
| 44 | Transfers: negotiate with clubs, players, agents; medicals; sporting director | have | Fair-market bands (anti-cheat) |
| 45 | Position colours in the market | built | Tokens |
| 46 | Press conferences | have | |
| 47 | Match view, X-Ray, VAR, offside lines | have | Engine gates per date |
| 48 | Fan walkouts, manager cards | have | launch-audit 2/3 |
| 49 | Mods screen: load order, sets, toggles, detail card | built | `FMModSets`: every imported league is an entry; order, On/Off, detail card, named sets (12 max), Apply plays the top enabled entry. Local to the device, no events; one pack plays per world, so the order resolves conflicts and fallbacks |
| 50 | Mod leagues: fair start | built | Commissioner strength band (floor–top) + fair snake draft, set before the start, from 20 Dec; mod players follow the same ranks |
| 51 | Interface languages | missing | |
| 52 | Light/dark themes | have | |
| 53 | Burner accounts | missing | Not wanted online |

**Totals.** Of 53 rows (17 Dec): built on `agent/parity` and `agent/rest`: 26; had before: 18; partial: 6 (header search, offer terms, programmes fund, cash/debts tabs, data room, world scale); missing: 3 (compare line, interface languages, burner accounts). Burner accounts are left out on purpose.

## Unified design (step 3)
- One token set opens `<style id="fp-css">`. It holds the type scale `--fs-*`, spacing `--sp-*`, radii `--r-*`, glass layers `--glass-1..3` with blur and highlight, position colours `--pos-*`, rating bands `--band-1..5` and the states `--ok`, `--warn` and `--bad`.
- Position chips (`.posb.gGK`/`gDEF`/`gMID`/`gATT`) now use the same `--pos-*` colours as the `pk-*` chips, the lineup pitch, the market and the player header. Before, there were two schemes.
- `tests/design_tokens_test.py` fails on any colour literal or px/rem font size after the token rule, and on any undefined token.
- Whole-document check (`tests/design_tokens_test.py`): fp-css strict; every `.mn` rule (the round-2 menu template used by all rail screens) is migrated and holds no literal; the rest of the document is held at a ratchet (`BASE_COL`, `BASE_FS`) and may not grow. Allowlist: plain black/white, five brand blues and greens, and kit, crest, badge, scarf, logo and sponsor rules (club colours). Custom properties may hold literals only on theme roots.
- Still to migrate, screen by screen (lower the ratchet each time): the office rooms and close-ups (`.ofc*`), match scoreboard and dock, cards and tactics (`.pcard`, `.txc`, `.qtac`), and the classic hub.
