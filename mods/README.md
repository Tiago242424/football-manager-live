# Mod format
`mods/<id>/manifest.json` `{format:"fml-mod", id, version, name, groups?, files:{clubs,players,overrides}}`
`clubs.json` `[{id, n, s (3 letters), a, b (hex colours), legend:{id,n,born,nat,g,pos,r,peak,a,face}}]` - order = game club index.
`players.json` `[{id, club (s), n, age, nat (ISO2), g GK|DEF|MID|ATT, pos, r 1-100, a{sho,pas,tac,hea,pac,sta,dri,kee}, face{sk 0-9,hs 0-11,hc 0-7,bd 0-5,ey 0-3}}]`
`overrides.json` `{players:{<id>:{...partial player}}}`.
A single-file bundle `{manifest, clubs, players, overrides}` can be installed with "Install mod file". Validation: every club needs 18+ players and a legend; bad rows are dropped; a broken pack is refused with a message and the game keeps its own names.
Faces are generated from `face` specs. No photos.

# Importing your own files (Settings > Mods > Your own files)
Nothing below is bundled with the game. Each manager imports his own copy; files stay in that browser (IndexedDB `fml-mods`), never in the repo, on the server or in league events.

## Ratings
- **EA FC style CSV.** Community "FIFA / EA FC player" datasets on Kaggle use the columns the importer detects: `short_name, long_name, overall, potential, pace, shooting, passing, dribbling, defending, physic, goalkeeping_diving/handling/kicking/reflexes/speed/positioning, player_positions, club_name, age, nationality_name` (optional `player_id`). Check the dataset's licence yourself. Download the CSV and drop it on the box.
- **Football Manager view.** In your own FM, open a player search or squad view that shows Name, Position, Club, Age, Nat and attributes (Pac, Acc, Fin, Lon, Pas, Dri, Tck, Mar, Str, Sta, Hea, and Ref, Han, Kic, 1v1, Agi, Pos for keepers; CA and UID are optional). Select all (Ctrl+A), press Ctrl+P, choose "Web page", and drop the .html (or a CSV) on the box. 1-20 attributes become 1-100 as round(a*5). Overall = CA/2 when present, else a position-weighted mean.
- After a preview and match report you choose **Use these ratings** (cards show the file's numbers for matching names) or **Build a world from this file** (its clubs with 18+ players become a mod through installPack).

## Faces
A folder or a .zip of PNG/JPG/WebP files named after the player (`Kylian Example.png`) or the dataset id (`123456.png`). Community facepacks are usually distributed on FM community sites; use only files you are allowed to use. They show on cards (as the cut-out, with a rim light) and in lists, on your device only.
