# Mods
- **What a mod is and how to make one:** docs/modding.md, docs/mod.schema.json, `node tools/check_mod.mjs <folder>`.
- **The mods that ship with the game:** `mods-included/` (all fictional, made here; written by `tools/mods/make_included.py`, covers in `tools/mods/covers.html`).
- **Real players come only from Ugandali's mod** ("Full Mod Football 2026", a World League Football Steam Workshop mod, used with the author's permission). Nothing of it is in this repo or in any package. The game reads the player's own copy: the desktop app finds it in his Steam libraries (`steam/modfinder.js`), a browser gets the folder or zip he drops on the mod shelf. Format and import rules: docs/research/ugandali-format.md. A league of the mod becomes an `fml-mod` pack (FMMod.installPack) that a private league's commissioner can pick.

| File | What it does |
|---|---|
| js/mods.js, css/mods.css | The mod shelf |
| js/mods-maker.js | The mod maker |
| js/mods-check.js, js/mods-zip.js | What a mod may be; the only way into a zip. Shared by the game, the desktop app and the tool |
| js/mods-look.js | Puts mods on: `FMLook` answers index.html's questions and wraps Kit, Badge2, FMImp.photo |
| js/mods-worker.js, js/mods-ug.js | Reads a World League Football mod in the background |
| steam/modfinder.js, steam/zipin.js, steam/main.js ("mods" part) | Steam libraries, unpacking, reading pictures from the mod's own folder, publishing |
