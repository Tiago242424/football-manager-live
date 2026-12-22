# Credits: newspaper, opposition report, player's album, honours board, chat safety

## In the game
| Repository | Licence | What was taken |
|---|---|---|
| [Nodlik/StPageFlip](https://github.com/Nodlik/StPageFlip) (npm `page-flip` 2.0.7) | MIT | The library, unchanged: `vendor/page-flip/page-flip.browser.js`, licence beside it. Turns the pages of the newspaper |
| [rough-stuff/rough](https://github.com/rough-stuff/rough) (npm `roughjs` 4.6.6) | MIT | The library, unchanged: `vendor/rough/rough.js`, licence beside it. Marker lines on the whiteboard |
| [dsojevic/profanity-list](https://github.com/dsojevic/profanity-list) | MIT | English words of severity 2 and up in `vendor/words/filter.json`, without words that are ordinary in football talk and without words that only name who people are |
| [thisandagain/washyourmouthoutwithsoap](https://github.com/thisandagain/washyourmouthoutwithsoap) | MIT | 23 of its Portuguese entries in the same file. The other Portuguese words are our own additions |
| npm `@fontsource/libre-caslon-condensed`, `newsreader`, `libre-franklin`, `kalam` | SIL OFL 1.1 | Font files `fonts/feat-*.woff2` (Latin and Latin Extended), licences `fonts/OFL-feat-*.txt` |

## Method followed, code written here
| Repository | Licence | What |
|---|---|---|
| [galaxykate/tracery](https://github.com/galaxykate/tracery) | Apache-2.0 | `#slot.modifier#` rules that expand rules (`js/feat-text.js`). The seed, the memory against repeats and the conditions are ours; so is every phrase |
| [9am/img-halftone](https://github.com/9am/img-halftone) | MIT | Average of a cell sets the size of a dot on a turned grid (`halftone()` in `js/feat-paper.js`) |
| [bubkoo/html-to-image](https://github.com/bubkoo/html-to-image) | MIT | Page drawn as one SVG with fonts and pictures inside, then as a PNG (`picture()`). From its documentation; not cloned |

## Read for ideas only
kloppy (BSD-3), socceraction (MIT), LaurieOnTracking (MIT), d3-soccer (BSD-3), mplsoccer (MIT), penaltyblog (MIT), floodlight (MIT), soccerdata (Apache-2.0), javocsoft/grabfold (MIT), ecgang/halftone-ui (MIT), and, never as a source of code: openfootmanager (GPL-3.0), Hattrick Organizer (LGPL-3.0), Foxtrick (GPL-3.0), open-websoccer (LGPL-3.0), FootballEngine (GPL-3.0), zengm (own licence, not open source).

## Rejected
- LDNOOBW word lists: CC-BY-4.0, not on the list of licences this project ships.
- Most of the Portuguese list in washyourmouthoutwithsoap: machine-translated, it would star out "bolas" and the surname Pinto.
- Tracery itself: no seed, no memory; it would repeat phrases within one issue.

Pictures in the newspaper are the game's own `art/*.webp`, printed as halftone; crests, kits and faces are drawn by the game.
