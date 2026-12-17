# WLF style audit (r22, 17 Dec 2026)
Shots: shots/wlf22/{before,after}-{1470,390}-<screen>.webp; side-by-sides with the WLF reference: shots/wlf22/sbs-*.webp. Script: tests/wlf22_shots.py.

## What WLF does (all screens)
Flat near-black page (#121518-ish), flat panels (#1b1f23) with one hairline and ~10px corners, no photo backdrop or blur.
Top bar: logo, Home/My office/Team/World/Transfers/Club (active = dark-green fill, green text), search, date, white "Pick starting XI" CTA; sub-tab row with a 2px green underline.
Page title in sentence case (~22px bold) + small grey subtitle. Panel labels: 10-11px bold uppercase, letter-spaced, grey. Tables: dense ~23px rows, small caps header, hairline separators, rating chips by band.
Buttons: 6px corners, outline secondary, green primary (Accept), white CTA. KPI strips: small caps label over a bold number. News ticker along the bottom.

## Per screen — what we did before → gap → now
| Screen | Before | Gap vs WLF | After |
|---|---|---|---|
| Home / hub | Stadium photo + rain, glass panels, yellow CTA, condensed "HOME" | backdrop, glass, yellow, shouty title | flat panels, small-caps labels, green "Go to match", "Home" title. Still: no customisable card grid / calendar strip |
| My office | Illustrated office room | WLF office is a dashboard | room art kept on purpose (feature); chrome restyled |
| Squad | Glass table, condensed title, pill sub-tabs | density, chips | flat dense table, small-caps headers, underline tabs. Still: no squad hexagon side panel or B/U19 team toggle in WLF place |
| Player profile | Card + glass panels | cards out of scope | panels/labels restyled; card untouched |
| Tactics, Training, Academy | Glass, condensed yellow hero | hero type/colour | sans hero, white CTA, green accents |
| Stats, League/table, Fixtures, Cup, Calendar | Glass panels | flat panels, labels | done |
| Transfers / market, Messages & deals, Inbox | Glass, pill tabs | underline tabs | done (filter chips still boxy buttons, WLF uses text tabs) |
| Club: finances, kit & sponsors, stadium, facilities, academies abroad | Room photo backdrop, glass | flat; KPI strip | done. Still: our finances lack WLF's Overview/Cash ledger/Income/Debts layout; facilities map is a flat 2D fallback here (3D CDN blocked in test env) |
| Lobby, landing, world/mods card | already dark/green | minor | panels/tabs restyled |
| Match screen | broadcast HUD | not in WLF refs | untouched (scoreboard/dock own tokens) |
| Mobile 390 | uppercase pill section bar | — | sentence-case section chips, same panels |

## Still off vs WLF
Left icon rail remains (WLF has no rail; nav lives only in the top bar); no global search / notifications / date block / starting-XI CTA in the top bar; no news ticker "NEWS" labels; light theme not restyled (WLF is dark only).
