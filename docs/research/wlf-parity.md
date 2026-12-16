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
| 8 | Inbox tags (IMPORTANT) and categories MATCH/SQUAD/BOARD | partial | Tasks and unread markers; no category filter yet |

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
| 27 | Tabs: Overview / Cash ledger / Income & forecast / Debts | partial | Ledger and loans exist on the Club screen; no forecast |
| 28 | Transfer-to-wage slider | built | `split` act. Advisory budget; the 70% rule is shown, but enforcing it is a future commissioner switch |

## Team
| # | WLF feature | Ours | Online adaptation |
|---|---|---|---|
| 29 | Squad table: position chips, +N positions, rating by band, fitness, morale, form, contract, value | have | One position colour scheme now (tokens) |
| 30 | B / U19 / U17 toggles | partial | Academy squad only |
| 31 | Squad hexagon and KPIs | partial | Hexagon on the player profile; not on the squad page |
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
| 49 | Mods screen: load order, sets, toggles, detail card | partial | Ugandali import + mod pack; no load order or sets |
| 50 | Mod leagues: fair start | built | Commissioner strength band (floor–top) + fair snake draft, set before the start, from 20 Dec; mod players follow the same ranks |
| 51 | Interface languages | missing | |
| 52 | Light/dark themes | have | |
| 53 | Burner accounts | missing | Not wanted online |

**Totals.** Of 53 rows:
- built on this branch: 22;
- had before: 18;
- partial: 10;
- missing: 3 (compare line, interface languages, burner accounts). Burner accounts are left out on purpose.

## Unified design (step 3)
- One token set opens `<style id="fp-css">`. It holds the type scale `--fs-*`, spacing `--sp-*`, radii `--r-*`, glass layers `--glass-1..3` with blur and highlight, position colours `--pos-*`, rating bands `--band-1..5` and the states `--ok`, `--warn` and `--bad`.
- Position chips (`.posb.gGK`/`gDEF`/`gMID`/`gATT`) now use the same `--pos-*` colours as the `pk-*` chips, the lineup pitch, the market and the player header. Before, there were two schemes.
- `tests/design_tokens_test.py` fails on any colour literal or px/rem font size after the token rule, and on any undefined token.
- Not yet done: the older blocks (`.front.fm` round-2 menus and the LOOK block) still carry their own literals. Move them into the tokens screen by screen.
