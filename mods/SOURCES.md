# Mod data sources and licences

## Bundled: `mods/liga-portugal/`, `mods/premier-league/`, `mods/la-liga/`, `mods/bundesliga/`, `mods/serie-a/`, `mods/ligue-1/`
- **Source:** the Wikidata-derived dataset published in github.com/marcocosta97/istintopuro, snapshot built 2026-12-14: Portugal from the country pack `site/data/packs/pt/`; England, Spain, Germany, Italy and France from the core files `site/data/index.json`, `years/`, `career/` (club membership = the extract's current league, 2026-27).
- **Positions:** the extract carries Wikidata P413 (position played) only as a goalkeeper flag (`gks`). Outfield positions are guessed from goals per game (mods/ratings.md); the builder takes a `--p413` file of P413 labels per QID when one is available (query.wikidata.org and wikidata.org are blocked from the build sandbox).
- **Licence:** that repository states: code MIT; data from Wikidata (CC0) with career details from English Wikipedia (CC BY-SA 4.0). Because some appearance/goal totals come from Wikipedia infoboxes, our derived files `clubs.json` and `players.json` are released under **CC BY-SA 4.0**, with attribution to Wikidata contributors, English Wikipedia contributors and the Istinto Puro project.
- **Fields used:** name, birth year, nationality, goalkeeper flag, clubs, spell years, appearances, goals. The dataset's photo column (Wikimedia Commons file names) is never read.
- **Not used:** Football Manager / Sports Interactive data, EA/FIFA ratings, Transfermarkt values, any photos.
- **Rebuild:** `tools/build_mod_pack.py` (instructions in its docstring).
- Why not Wikidata SPARQL directly: query.wikidata.org is blocked from the build sandbox; the builder reads a public Wikidata extract instead. Same licence chain.

## Removed: `mods/realnames.json`
- The older names-only file built by `tools/build_realmod.py` from Transfermarkt-derived datasets (dcaribou/transfermarkt-datasets, eordo/transfermarkt-data) was **removed** (round 2): Transfermarkt's terms do not clearly permit reuse. The game still installs such a file if a manager builds one from his own copy ("import this yourself", mods/README.md). Tests use a synthetic name file (`tests/synth_realnames.py`).

## Import-it-yourself (not bundled)
Datasets without a clear reuse licence must be imported by each manager from their own copy (Install mod file in Settings > Mods; format in `mods/README.md`).
