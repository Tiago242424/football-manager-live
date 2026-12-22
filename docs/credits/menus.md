# Menus and frame: what was read, what was used

Files: `css/frame.css`, `js/clubtheme.js`, `js/frame.js`, and changes in `js/motion.js`, `css/motion.css`, `js/ui30.js`. Nothing from these repositories is loaded at run time; ported code is inside our own files with its notice.

| Repository | Licence | Used |
|---|---|---|
| [Evercoder/culori](https://github.com/Evercoder/culori) | MIT, (c) 2018 Dan Burzo | **Code ported** into `js/clubtheme.js`: sRGB to linear to OKLab and back, and the chroma search that keeps a colour inside the screen's range |
| [adobe/leonardo](https://github.com/adobe/leonardo) | Apache-2.0 | Idea: choose a colour by the contrast it must reach, not by a fixed lightness |
| [radix-ui/colors](https://github.com/radix-ui/colors) | MIT, (c) 2022 WorkOS | Idea: greys with a character that sit well beside an accent. Our grey is our own (olive, hue about 115) |
| [davidkpiano/flipping](https://github.com/davidkpiano/flipping) | MIT, (c) 2016 David Khourshid | Technique (first, last, invert, play) for table rows that move when the sorting changes, written new |
| [formkit/auto-animate](https://github.com/formkit/auto-animate) | MIT, (c) 2022 FormKit Inc. | Timing and the rule that rows which were not on screen before fade in instead of flying |
| [barvian/number-flow](https://github.com/barvian/number-flow) | MIT, (c) 2024 Maxwell Barvian | Technique: a changed number rolls digit by digit through a column of digits, written new and much smaller |
| [TanStack/virtual](https://github.com/TanStack/virtual) | MIT, (c) 2021 Tanner Linsley | Technique: only the rows in view exist, with an overscan, for the transfer list (it now lists every match instead of the first 60) |
| [argyleink/gui-challenges](https://github.com/argyleink/gui-challenges) | Apache-2.0 | Technique from `game-menu/mouse-parallax.js`: depth that answers the pointer on the match hero |
| [GoogleChromeLabs/view-transitions-toolkit](https://github.com/GoogleChromeLabs/view-transitions-toolkit) | Apache-2.0 | Read for naming and clean-up of shared elements; no code taken |
| [NoriginMedia/Norigin-Spatial-Navigation](https://github.com/NoriginMedia/Norigin-Spatial-Navigation) | MIT | Idea: remember what had the focus and give it back after the page is drawn again; no code taken |

Pages read: Chrome's guidance on same-document view transitions (one name per element, clean up, hand the focus on) and the view-transition skill in vercel-labs/agent-skills (slides only for order or depth, a plain fade for tabs).

Not used: the React wrappers of number-flow, auto-animate and TanStack Virtual (the game has no React and no build step), and Leonardo's and Radix's ready palettes (they would replace the club's colour with somebody else's).

Pictures are the game's own (`art/*.webp`); no picture, font or icon was added.
