# Crests and 3D badges: sources and licences (24 Dec 2026)

No real club's badge, or part of one, is in here.

## Shipped, in a changed form
| Source | Licence | What was taken |
|---|---|---|
| [game-icons/icons](https://github.com/game-icons/icons) (game-icons.net) | CC BY 3.0 | 46 emblems and the side wings: scaled, rounded and drawn in the club's colours. Icons made by Delapouite, Lorc, Caro Asercion, Skoll and Carl Olsen; which one made which is listed at the top of `js/crest-parts.js`. |

The licence asks that the authors are named wherever the game is given out. They are named here, in `js/crest-parts.js` and under Options in the game.

## Drawn for this game
- Phoenix, falcon and Portuguese guitar: made in Figma ("Football Manager crests").
- Ten shield shapes, nine field patterns, the crown, city wall and laurel: our own paths, in `Badge2` in `index.html`.
- The 3D badge (`js/badge3d.js`): our own shader and code, no library.

Build the emblem file again with `node tools/crests/build.mjs <folder with svgpath> <clone of game-icons/icons>` ([svgpath](https://github.com/fontello/svgpath), MIT, is only used to build).
