# Making a mod
A mod changes names, looks and sounds: club names and colours, kits, crests, grounds, league names, the scoreboard, the light on match days, commentary, faces and a few sounds. It never changes strength, money or results, so everyone in a league still plays the same league, whatever he has on. A mod is pictures, sounds and plain text files. It cannot hold programs.

There are two ways to make one:
- **In the game.** Mods, then "Make your own". Everything you change is shown as you change it. "Put it on the shelf" keeps it, "Export as a zip" gives you a file to send to a friend.
- **By hand**, in a folder, as below. Both make the same files, so you can start in the game and go on by hand.

## Your first mod in five minutes
1. Make a folder called `sunday-shirts`. Put a file called `mod.json` in it:
```json
{
  "$schema": "https://…/mod.schema.json",
  "format": "football-mod",
  "formatVersion": 1,
  "id": "sunday-shirts",
  "name": "Sunday shirts",
  "author": "Your name",
  "version": "1.0",
  "description": "Hoops for everybody, and a new name for one club.",
  "colour": "#23507a",
  "look": { "kits": { "home": { "pat": "hoops", "collar": "c2" }, "sponsor": false } },
  "clubs": [ { "slot": 2, "name": "Barra Atlântico", "short": "BAT", "colours": ["#0b5fa5", "#ffffff"] } ]
}
```
2. Check it: `node tools/check_mod.mjs sunday-shirts`. It names every problem, with the file and what to do.
3. Put the folder in the Mods folder (Mods, "Open the Mods folder"), or drop it on the mod shelf. Press **Turn on**.

## The folder
```
sunday-shirts/
  mod.json            always
  cover.webp          600 by 800 looks best
  clubs.json          if you have more than a few clubs
  commentary.json
  faces.json
  crests/  faces/  sounds/
```
`clubs`, `commentary` and `faces` can be written inside `mod.json` or in a file of their own (`"clubs": "clubs.json"`).

| In mod.json | What it is |
|---|---|
| `format`, `formatVersion` | Always `"football-mod"` and `1` |
| `id` | 3 to 40 small letters, numbers or dashes. Keep it the same for ever: it is how the game knows an update from a new mod |
| `name`, `author` | Shown on the shelf. `version`, `description`, `credits` and `colour` (for the cover) are optional |
| `cover` | A picture in the mod |
| `look` | Rules for every club, see below |
| `leagues` | Exactly five names, one for each group of twenty clubs |
| `settings` | Choices for the player, see below |

### clubs
Each entry is one club. `slot` says which: 1 to 100, in the order of the game's list. `"replaces": "Serra Coral"` works too. Leave out what you do not want to change.
```json
{ "slot": 7, "name": "Nazaré Canhão", "short": "NAC", "town": "Nazaré", "ground": "Campo de Nazaré",
  "colours": ["#0b5fa5", "#ffffff"],
  "crest": "crests/nazare.webp",
  "kits": { "home": { "pat": "stripes", "model": "v" }, "away": { "c1": "#ffffff", "c2": "#0b5fa5" } } }
```
A crest can be a picture (square, see-through background, 256 pixels is enough) or a design: `{ "shape": "roundel", "pattern": "halves", "emblem": "wave", "top": "NAC", "year": 1921 }`. A club that belongs to a manager is his: mods leave it alone.

### look
```json
"look": {
  "kits": { "home": { "pat": ["plain", "stripes", "hoops"], "fab": "rib" }, "fade": 0.6, "sponsor": false, "bigCrest": true },
  "crests": { "shape": ["heater", "roundel"], "scale": 1.2, "words": false },
  "scoreboard": { "shape": "flap", "background": "#17140f", "accent": "#d8a441", "ink": "#f4ead2", "name": "CANAL DA CIDADE", "goal": "GOLO" },
  "match": { "light": "night" }
}
```
With several values in a list, the clubs share them out. Kits: `home`, `away`, `third`, `gk`, `gk2`, each with `pat`, `model` (collar), `shoulder`, `side`, `collar`, `cuffs`, `num`, `fab`, `maker`, `crestAt`, and the colours `c1`, `c2`, `c3`. Every allowed word is in [mod.schema.json](mod.schema.json); an editor such as VS Code offers them while you type when `$schema` points to that file.

### commentary
`"mode": "add"` mixes your lines with the game's, `"replace"` uses only yours. Kinds: `goal`, `owngoal`, `save`, `shot`, `yellow`, `red`, `penalty`, `offside`, `half`, `full`. The game fills in `{player}`, `{team}`, `{opponent}`, `{home}`, `{away}`, `{minute}` and `{score}`. A `shot` line is said before anyone knows how it ends, so do not give it away.
```json
{ "mode": "replace", "goal": ["It is in! {player} for {team}, {score}."], "full": ["Thank you for listening."] }
```

### faces
```json
{ "players": { "Duarte Zemin": "faces/duarte.webp" }, "pool": ["faces/a.webp", "faces/b.webp"] }
```
`players` gives a face to a name. `pool` is shared out among everyone else; the same player always gets the same face. 256 by 320 pixels is enough.

### sounds
`"sounds": { "goal": "sounds/horn.ogg", "half": "sounds/whistle.ogg", "full": "sounds/whistle-3.ogg" }`, up to 20 seconds each, OGG, MP3 or WAV.

### settings
Each option may carry a piece of `look` that is laid over the mod's own.
```json
"settings": [ { "name": "Shirts", "options": [
  { "name": "Washed for years", "look": { "kits": { "fade": 0.75 } } },
  { "name": "First day of the season", "look": { "kits": { "fade": 0 } } } ] } ]
```

## Limits
6,000 files and 400 MB in all. Pictures: PNG, JPG or WebP, 6 MB and 4,096 pixels a side. Sounds 4 MB. Data files 4 MB. Names are plain text: `<` and `>` are refused. SVG is refused because it can carry scripts, and so is anything that can run. Words like `rating` or `money` are refused: a mod is a look, never an advantage.

## When two mods want the same thing
The shelf lists what is on, top first. For each thing, the highest mod that changes it wins, and the shelf says so: "Retro 1978 and Big crests both change kits. Retro 1978 wins." Clubs that the winner does not mention are free for the next one down.

## Publishing
In the Steam version, a mod from your Mods folder has "Publish to the Workshop" next to it. The game checks it, uploads it, and opens its page, where you choose who can see it. Doing it again updates the same item. Only publish what you made or are allowed to share: real players' faces and real clubs' crests belong to them.

## World League Football mods
The game also reads mods made for World League Football (`wlf-mod.json`), above all Ugandali's "Full Mod Football 2026". They bring real leagues, players, faces and crests, are never part of the game's own files, and are read from the player's own copy. How that works: [research/ugandali-format.md](research/ugandali-format.md).
