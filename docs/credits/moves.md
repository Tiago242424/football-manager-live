# Credits: building a stadium, rooms, the Journey page, menus (Dec 2026)

51 repositories, none of them in the older credit files. Each one does a job in the game; `tests/moves_test.py` opens the pages and checks that it ran.

Bundled by `tools/build_moves.mjs` into `vendor/moves/` (versions: `moves/package.json`, licence texts: `vendor/moves/LICENCES.txt`). Nothing is fetched from elsewhere while the game runs.

| Repository | Licence | What it does here | Key |
|---|---|---|---|
| [Alchemist0823/three.quarks](https://github.com/Alchemist0823/three.quarks) | MIT | Dust where the work is and sparks where steel is joined, while a stadium goes up | `3d` |
| [pmndrs/meshline](https://github.com/pmndrs/meshline) | MIT | The plan of the new stadium drawn in light over the ground | `3d` |
| [jwagner/simplex-noise.js](https://github.com/jwagner/simplex-noise.js) | MIT | How the crane loads sway, and how dust drifts in the light of a room | `3d` |
| [pmndrs/maath](https://github.com/pmndrs/maath) | MIT | The film camera slows down and settles | `3d` |
| [kchapelier/poisson-disk-sampling](https://github.com/kchapelier/poisson-disk-sampling) | MIT | Stacks of material on the site never overlap | `3d` |
| [coverslide/node-alea](https://github.com/coverslide/node-alea) | MIT | The same site is laid out the same way every time | `3d` |
| [Pomax/bezierjs](https://github.com/Pomax/bezierjs) | MIT | The road the lorries drive | `3d` |
| [tweenjs/tween.js](https://github.com/tweenjs/tween.js) | MIT | The clock of the building film: play, pause, drag to any moment | `3d` |
| [lhlGitHub/threejs-architecture-effects](https://github.com/lhlGitHub/threejs-architecture-effects) | MIT | The idea of one timeline that every piece of a building reads in the vertex shader. Rewritten here for our geometry (`js/site3d.js`) | `3d` |
| [gl-transitions/gl-transitions](https://github.com/gl-transitions/gl-transitions) | MIT | `Doorway` opens the next room like double doors, `WhipPan` swings back to the office (both by gre) | `gl-transitions` |
| [oframe/ogl](https://github.com/oframe/ogl) | Unlicense | Runs those two shaders | `ogl` |
| [gre/bezier-easing](https://github.com/gre/bezier-easing) | MIT | The speed of the doors | `bezier-easing` |
| [catdad/canvas-confetti](https://github.com/catdad/canvas-confetti) | ISC | Opening day and new steps, in the club's colours | `canvas-confetti` |
| [nolimits4web/atropos](https://github.com/nolimits4web/atropos) | MIT | Your ground on the Journey page tilts under the pointer | `atropos` |
| [davidjerleke/embla-carousel](https://github.com/davidjerleke/embla-carousel) | MIT | The five grounds you can leaf through on the plans | `embla-carousel` |
| [sneas/img-comparison-slider](https://github.com/sneas/img-comparison-slider) | MIT | Before and after, when a stadium is finished | `img-comparison-slider` |
| [pshihn/rough-notation](https://github.com/pshihn/rough-notation) | MIT | The red ring round the new number of seats | `rough-notation` |
| [steveruizok/perfect-freehand](https://github.com/steveruizok/perfect-freehand) | MIT | The ink of your signature on the plans | `perfect-freehand` |
| [soswow/fit-curve](https://github.com/soswow/fit-curve) | MIT | Smooths the signature when the pen lifts | `fit-curve` |
| [shshaw/splitting](https://github.com/shshaw/splitting) | MIT | The headline at the end of the film arrives letter by letter | `splitting` |
| [veltman/flubber](https://github.com/veltman/flubber) | MIT | The outline of the old ground turns into the new one on the plans | `flubber` |
| [d3/d3-shape](https://github.com/d3/d3-shape) | ISC | The road of the Journey page | `d3-shape` |
| [d3/d3-scale](https://github.com/d3/d3-scale) | ISC | Where the club stands along that road | `d3-scale` |
| [d3/d3-interpolate](https://github.com/d3/d3-interpolate) | ISC | The seat counter and the colour of the film's progress bar | `d3-interpolate` |
| [d3/d3-ease](https://github.com/d3/d3-ease) | BSD-3-Clause | How the plan and the road move | `d3-ease` |
| [nilbuild/driver.js](https://github.com/nilbuild/driver.js) | MIT | "Show me round": a walk through the menus | `driver.js` |
| [floating-ui/floating-ui](https://github.com/floating-ui/floating-ui) | MIT | Names over things in a room and hints on buttons, always on the free side | `@floating-ui/dom` |
| [jamiebuilds/tinykeys](https://github.com/jamiebuilds/tinykeys) | MIT | G then S for the squad, G then T for tactics, ? for the list | `tinykeys` |
| [leeoniya/uFuzzy](https://github.com/leeoniya/uFuzzy) | MIT | Ctrl K finds a screen or player with a slip of the finger | `uFuzzy` |
| [leeoniya/uPlot](https://github.com/leeoniya/uPlot) | MIT | The bank forecast you can read day by day | `uPlot` |
| [Popmotion/popmotion](https://github.com/Popmotion/popmotion) | MIT | The road runs on when you let go of it | `popmotion` |
| [pmndrs/use-gesture](https://github.com/pmndrs/use-gesture) | MIT | Pulling the road along | `@use-gesture/vanilla` |
| [aholachek/react-flip-toolkit](https://github.com/aholachek/react-flip-toolkit) | MIT | Rows slide to their new place when a table is sorted | `flip-toolkit` |
| [fnando/sparkline](https://github.com/fnando/sparkline) | MIT | Bank and points lines on the Journey page | `@fnando/sparkline` |
| [KilledByAPixel/ZzFX](https://github.com/KilledByAPixel/ZzFX) | MIT | Hammer, beam and horn on the building site | `ZzFX` |
| [camwiegert/baffle](https://github.com/camwiegert/baffle) | MIT | The name of each building phase settles into place | `baffle` |
| [inorganik/countUp.js](https://github.com/inorganik/countUp.js) | MIT | The seats counted up at the end of the film | `countup.js` |
| [francoischalifour/medium-zoom](https://github.com/francoischalifour/medium-zoom) | MIT | Photographs in the paper open large | `medium-zoom` |
| [focus-trap/focus-trap](https://github.com/focus-trap/focus-trap) | MIT | Tab stays inside the plans and the film | `focus-trap` |
| [focus-trap/tabbable](https://github.com/focus-trap/tabbable) | MIT | Finds the first thing to stand on when they open | `tabbable` |
| [skevy/wobble](https://github.com/skevy/wobble) | MIT | The road moved with the arrow keys | `wobble` |
| [flozz/StackBlur](https://github.com/flozz/StackBlur) | MIT | The room behind an open panel goes out of focus once, instead of a filter that runs all the time | `StackBlur` |
| [lowmess/hero-patterns](https://github.com/lowmess/hero-patterns) | MIT, patterns by Steve Schoger CC BY 4.0 | Contour lines under the road, drafting lines on the plans | `hero-patterns` |
| [argyleink/transition.css](https://github.com/argyleink/transition.css) | ISC | The finished stadium is wiped in | `transition.css` |
| [argyleink/open-props](https://github.com/argyleink/open-props) | MIT | Spring and ease-out curves used by all of the above | `open-props` |
| [ingram-projects/animxyz](https://github.com/ingram-projects/animxyz) | MIT | The rows of the Journey page arrive one after another | `@animxyz/core` |
| [elrumordelaluz/csshake](https://github.com/elrumordelaluz/csshake) | MIT | A button that cannot be pressed says so | `csshake` |
| [tobiasahlin/SpinKit](https://github.com/tobiasahlin/SpinKit) | MIT | Waiting for the 3D ground | `spinkit` |
| [miniMac/magic](https://github.com/miniMac/magic) | MIT | The "Signed" stamp on the plans (`moves/magic.min.css`) | `magic` |
| [SamHerbert/SVG-Loaders](https://github.com/SamHerbert/SVG-Loaders) | MIT | The ring while a club is founded (`vendor/moves/puff.svg`) | `css` |
| [game-icons/icons](https://github.com/game-icons/icons) | CC BY 3.0 | Signs of the Journey page, by Delapouite and Lorc (game-icons.net) | `game-icons` |
