# Mod data sources and licences

## Bundled: `mods/liga-portugal/` (default mod)
- **Source:** the Wikidata-derived dataset published in github.com/marcocosta97/istintopuro (`site/data/packs/pt/`, `site/data/index.json`), snapshot built 2026-12-14.
- **Licence:** that repository states: code MIT; data from Wikidata (CC0) with career details from English Wikipedia (CC BY-SA 4.0). Because some appearance/goal totals come from Wikipedia infoboxes, our derived files `clubs.json` and `players.json` are released under **CC BY-SA 4.0**, with attribution to Wikidata contributors, English Wikipedia contributors and the Istinto Puro project.
- **Fields used:** name, birth year, nationality, goalkeeper flag, clubs, spell years, appearances, goals. The dataset's photo column (Wikimedia Commons file names) is never read.
- **Not used:** Football Manager / Sports Interactive data, EA/FIFA ratings, Transfermarkt values, any photos.
- **Rebuild:** `tools/build_mod_pack.py` (instructions in its docstring).
- Why not Wikidata SPARQL directly: query.wikidata.org is blocked from the build sandbox; the builder reads a public Wikidata extract instead. Same licence chain.

## Legacy: `mods/realnames.json`
- Older names-only file built by `tools/build_realmod.py` from Transfermarkt-derived datasets (dcaribou/transfermarkt-datasets, eordo/transfermarkt-data). Transfermarkt's own terms do not clearly permit reuse. **Recommendation: remove it from the repo or turn it into an "import this yourself" file.** The lead should decide; it was left untouched in this branch.

## Import-it-yourself (not bundled)
Datasets without a clear reuse licence must be imported by each manager from their own copy (Install mod file in Settings > Mods; format in `mods/README.md`).
