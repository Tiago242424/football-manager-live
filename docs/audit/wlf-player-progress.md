# WLF player page: progress (agent/wlfplayer, 17 Dec 2026)

Reference: docs/research/wlf-play/09-player-gk-attrs.jpg (main), 08-player.jpg.

## Done
- `player(pid, tab)` (main screen code) is now the WLF page for every player (own, other clubs, free agents; mod and generated). `FMPar.profile` (fpprof) opens it too.
- Sub-tabs Overview · Stats & career · Coach report · Contract & relations; breadcrumb "‹ Squad › Name".
- Header strip: face, name, position chip, flag + nation (`FMArt.natName`, mod players only: generated players carry no nation), status line (starting eleven / bench / not in squad / unavailable), crest + club + league, AGE / VALUE / CONTRACT / FITNESS bar, Potential + big overall box, Actions menu (all former profile actions, quick actions, shortlist, card PNG), "k / n" pager through the squad (keeps the tab).
- Overview: profile hexagon (outfield: Attack/Creativity/Defence/Physical/Mental/Technical; GK: Reflexes/Handling/Positioning/Kicking/Aerial/Mental) with a dashed compare player (select + Compare); positions & roles mini pitch and role suitability (Strong fit / Suitable / Weak fit, clickable: highlights the role's key and secondary attributes); "What matters for a …" ten-segment bars (top five weights of his family) with the compared player's notch (grey bars where he is below); All attributes in WLF columns with group-average chips and thin bars, 1–20 colours; Key details, This season (fitness, mood, matches/minutes/goals/assists or CS/GA, rating), Profile & status.
- Stats & career: the classic season, last matches, analysis and form, career (dpPlayer), match engine panels and the Liquid Glass card (small). Coach report: quote, strengths / to work on, best role, CA/PA, the FM attributes panel. Contract & relations: contract talks, transfer history, profile & status.
- Scouting fog respected: other clubs' players show ranges; bars and hexagon use the middle of the shown range.

## Display-only derived values (no stored field)
- Height, preferred foot: deterministic from player id, position, jumping and strength.
- Minutes: matches x 90 (the result log stores no minutes).
- Relationship: morale. Dressing room: leadership + age. Squad status: rank by rating in his squad (youth: "Youth prospect"). Reputation: overall band. Development: age vs potential.

## Tests touched (encoded the old profile)
- look_test, ugandali_test: open the page on the Stats & career tab (`data-tab=stats`), where the form panel and the card now live.
- mkt_test: opens the Actions menu before the release-clause button.
