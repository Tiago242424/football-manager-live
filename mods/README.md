# Mod format
`mods/<id>/manifest.json` `{format:"fml-mod", id, version, name, groups?, files:{clubs,players,overrides}}`
`clubs.json` `[{id, n, s (3 letters), a, b (hex colours), legend:{id,n,born,nat,g,pos,r,peak,a,face}}]` - order = game club index.
`players.json` `[{id, club (s), n, age, nat (ISO2), g GK|DEF|MID|ATT, pos, r 1-100, a{sho,pas,tac,hea,pac,sta,dri,kee}, face{sk 0-9,hs 0-11,hc 0-7,bd 0-5,ey 0-3}}]`
`overrides.json` `{players:{<id>:{...partial player}}}`.
A single-file bundle `{manifest, clubs, players, overrides}` can be installed with "Install mod file". Validation: every club needs 18+ players and a legend; bad rows are dropped; a broken pack is refused with a message and the game keeps its own names.
Faces are generated from `face` specs. No photos.

# Bundled leagues and the five worlds
Six packs ship with the game, all built by `tools/build_mod_pack.py` from the same open extract (mods/SOURCES.md): `liga-portugal`, `premier-league`, `la-liga`, `bundesliga`, `serie-a`, `ligue-1`. A world has 100 clubs in five level groups of 20; a pack's clubs (18-20) become **group A** (game clubs 0-19) and `manifest.groups[0]` names it. One pack per world: the world's commissioner (its creator, for a public world; the league owner for a private one) picks it in the lobby (soc act `mod`), and every manager's browser loads the same pack. Suggested: Atlântico = Liga Portugal, Tejo = Premier League, Douro = La Liga, Minho = Bundesliga, Algarve = Serie A (Ligue 1 is there for any world).
- A pack a manager switches on for himself (Settings > Mods) only renames: squads, ratings and money stay the game's own.
- A pack the commissioner sets for the world also (a) extends every pack club with more than 18 real players to up to 21 squad players (clones of the club's weakest player of that position, 0.6 lower, on no wage) and (b) makes each club's reborn legend his real club legend at his peak age 27, rated from his career (mods/ratings.md). Both are wage-neutral and replay the same in every browser (tests/mods3_test.py).

# Importing your own files (Settings > Mods > Your own files)
Nothing below is bundled with the game. Each manager imports his own copy; files stay in that browser (IndexedDB `fml-mods`), never in the repo, on the server or in league events.

## Ratings
- **EA FC style CSV.** Community "FIFA / EA FC player" datasets on Kaggle use the columns the importer detects: `short_name, long_name, overall, potential, pace, shooting, passing, dribbling, defending, physic, goalkeeping_diving/handling/kicking/reflexes/speed/positioning, player_positions, club_name, age, nationality_name` (optional `player_id`). Check the dataset's licence yourself. Download the CSV and drop it on the box.
- **Football Manager view.** In your own FM, open a player search or squad view that shows Name, Position, Club, Age, Nat and attributes (Pac, Acc, Fin, Lon, Pas, Dri, Tck, Mar, Str, Sta, Hea, and Ref, Han, Kic, 1v1, Agi, Pos for keepers; CA and UID are optional). Select all (Ctrl+A), press Ctrl+P, choose "Web page", and drop the .html (or a CSV) on the box. 1-20 attributes become 1-100 as round(a*5). Overall = CA/2 when present, else a position-weighted mean.
- **Matching.** Names are matched to the game's (mod) players with accents ignored (Pepê = Pepe), initials (K. Mbappé = Kylian Mbappé), particles and middle names dropped, the surname with the same initial, then one typo (two for long names); a name with two candidates is left unmatched unless the club breaks the tie. The preview shows the match rate and a **fix-up list** of unmatched names with the closest names in the file, a "No match" choice and a free field; fix-ups are stored with the ratings.
- After a preview and match report you choose **Use these ratings** (cards show the file's numbers for matching names) or **Build a world from this file** (its clubs with 18+ players become a mod through installPack).

## Faces
A folder or a .zip of PNG/JPG/WebP files. Each file is matched to a player by FM UID (`face_<UID>.png` since FM26, `<UID>.png` in older packs, or a `config.xml` record mapping `graphics/pictures/person/<UID>/portrait` to a file), else by player name (`Kylian Example.png`, for the bundled packs). Only files whose UID or name is in your league are read; each is resized to 256px WebP and stored in this browser (IndexedDB `fml-mods`). Nothing is uploaded. Use only files you are allowed to use.

### FM26/FM27 cut-out megapack, step by step
1. **Get the pack.** Download the "Cut-Out Player Faces Megapack" for your FM version from sortitoutsi: https://sortitoutsi.net/content/74695/facepack-fm26-how-to-install (sortitoutsi's install guide; the "Cut-Out Player Faces Megapack" download is linked from their Graphics section) (follow their install guide; it is several GB and about 550,000 images). Unzip it, or keep the .zip: both work.
2. **Export an FM view with UID.** In FM, open a player search (or squad) view and add the columns **UID** (Unique ID), Name, Position, Club, Age, Nat and the attributes listed under *Football Manager view* above. Select all (Ctrl+A / Cmd+A), print to a **Web page** (Ctrl+P / Cmd+P), save the .html.
3. **Drag both in.** Settings > Mods > *Your own files*: drop the .html and the facepack folder (or zip) on the box together, or use *Ratings file* then *Facepack folder*. Choose **Build a world from this file** or **Use these ratings**. A bar shows the scan, then "N faces matched to players".

**Mac tips.**
- FM's own graphics folder: `~/Documents/Sports Interactive/Football Manager 26/graphics/` (or `Football Manager 27`). The megapack usually sits in `graphics/faces` there; drag that folder in.
- In Finder use Go > Go to Folder (Shift+Cmd+G) and paste the path. If `Documents` is in iCloud Drive, make sure the files are downloaded (right-click > Download Now) first.
- Steam's game files (not the graphics) are in `~/Library/Application Support/Steam/steamapps/common/`; you do not need them. Press Shift+Cmd+. in Finder to show hidden folders such as `Library`.
- Safari cannot pick folders this big reliably; use Chrome, Edge or Firefox.

## Real-names name file (`fml-realnames`), build it yourself
The old `mods/realnames.json` (names from Transfermarkt-derived datasets) is **no longer in the repo**: its licence is unclear. If you want it, build it from your own copy of a dataset you may use: `python3 tools/build_realmod.py players.csv.gz /tmp/realnames.json`, then Settings > Mods > **Install mod file**. Format: `{format:"fml-realnames", version:1, name, clubs:[{n,s,a,b}], groups:[5 names], players:[{n, g GK|DEF|MID|ATT, v, nat, age}]}` (200+ players). It renames only and stays in your browser.
