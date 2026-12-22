# Mods: which repositories were read and used
Cloned to `/home/claude/ui-library/mods/` on 22 December 2026; licences read in each repository's LICENSE file.

| Repository | Licence | What was taken |
|---|---|---|
| [101arrowz/fflate](https://github.com/101arrowz/fflate) 0.8.2 | MIT | Shipped: `vendor/fflate-0.8.2.min.js`. Unpacks a dropped zip in the browser, packs the mod maker's export. Licence: `vendor/LICENSE-fflate.txt` |
| [SortableJS/Sortable](https://github.com/SortableJS/Sortable) 1.15.6 | MIT | Shipped: `vendor/sortable-1.15.6.min.js`. Drags the "On now" list. Licence: `vendor/LICENSE-sortable.txt` |
| [thejoshwolfe/yauzl](https://github.com/thejoshwolfe/yauzl) | MIT | The order of safety checks in `js/mods-zip.js`: read only the table at the end, zip64 fields, refuse encrypted and overlapping entries, never trust the local header. Written again, no code copied |
| [gildas-lormeau/zip.js](https://github.com/gildas-lormeau/zip.js) | BSD-3-Clause | Read for the overlapping-entry check. No code taken |
| [p0358/vdf-parser](https://github.com/p0358/vdf-parser) | MIT | The grammar of Steam's `libraryfolders.vdf` (quotes, comments, conditionals, both folder layouts). `parseVdf` in `steam/modfinder.js` is our own smaller reader that never throws |
| [ebkr/r2modmanPlus](https://github.com/ebkr/r2modmanPlus) | MIT | Where Steam lives on Linux (native, Flatpak, Snap), profiles as an idea (our "Saved sets"), one press to install. No code copied |
| [cfworker/cfworker](https://github.com/cfworker/cfworker) `@cfworker/json-schema` 4.1.1 | MIT | Tests only: `tests/vendor/json-schema/` holds docs/mod.schema.json against the game's own check. Not shipped |
| [ModOrganizer2/modorganizer](https://github.com/ModOrganizer2/modorganizer) | GPL-3.0 | Idea only: one order for everything, and saying who wins |
| [Nexus-Mods/Vortex](https://github.com/Nexus-Mods/Vortex) | GPL-3.0 | Idea only: conflicts told as a sentence next to the list |
| [TanStack/virtual](https://github.com/TanStack/virtual) | MIT | Rejected: the browser's own `content-visibility` does the same for our lists of a few hundred rows, with no code |
| [clauderic/dnd-kit](https://github.com/clauderic/dnd-kit) | MIT | Rejected: needs React |
| [atlassian/pragmatic-drag-and-drop](https://github.com/atlassian/pragmatic-drag-and-drop) | Apache-2.0 | Rejected: needs a build step for plain pages; SortableJS does the job |

Made here: the five mods in `mods-included/` (clubs, words, covers from `tools/mods/covers.html`, sounds from numbers in `tools/mods/make_included.py`), and the parcel cover shown for Ugandali's mod. Barlow Condensed on the covers: OFL.
Nothing of Ugandali's mod is in the repository: only its Workshop number, its name, his name, and three rounded counts from docs/research/ugandali-format.md.
