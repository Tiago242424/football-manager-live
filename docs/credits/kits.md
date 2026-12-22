# Kits and crest: sources and licences (22 Dec 2026)

Everything shipped is our own code and our own geometry, except where a line below says "shipped". No commercial game, brand or real kit was copied. The maker's mark (three rising blades), the league patch and the sponsor wordmarks are invented here.

## Shipped, or shipped in a changed form
| Source | Licence | What was taken |
|---|---|---|
| [matthias-research/pages](https://github.com/matthias-research/pages) (Ten Minute Physics 9, 14, 15) | MIT, Matthias Mueller | The cloth solver idea and structure: XPBD distance and bending constraints, hashed self collision. Rewritten in Python/numba in `tools/kits/cloth.py`, which drapes the shirts at build time. The solver itself is not in the game; the draped shirts are. |
| [makehumancommunity/makehuman](https://github.com/makehumancommunity/makehuman), asset files only | CC0 1.0 (base mesh, targets, weights) | The body the shirts were dropped on (`tools/kits/body.py`). It is not shipped: only the cloth that fell on it is. None of the AGPL program code was used. |
| [Evercoder/culori](https://github.com/Evercoder/culori) | MIT, Dan Burzo | CIEDE2000 difference and OKLab/OKLCH conversion, ported into `js/kits.js` (clash check, colour names, suggestions). |
| [meodai/color-names](https://github.com/meodai/color-names) | MIT, David Aerne | 99 of its names with their values, picked by hand, in `js/kits.js`, for colours the player mixes. |
| [mrdoob/three.js](https://github.com/mrdoob/three.js) 0.170 | MIT | Already in the game; physical material with sheen, PMREM, shadows. |
| Barlow, Barlow Condensed, Bitter | OFL 1.1 | Already in the game; lettering on the shirts. |

MIT notices for the ported parts: culori, Copyright (c) 2018 Dan Burzo; color-names, Copyright (c) 2017 David Aerne; Ten Minute Physics, Copyright 2022 Matthias Mueller. The full MIT text is the one in `vendor/three.LICENSE.txt`.

## Tools used to build, not shipped
Blender 5.3 as a Python module (GPL; only its ray casting, to bake occlusion, and test pictures), numpy, scipy, numba (BSD).

## Read, idea only
- [maria-korosteleva/GarmentCode](https://github.com/maria-korosteleva/GarmentCode) (MIT): how a T-shirt is described as flat panels with matched seams, and that sleeve cap length must equal the armhole. Our pattern is drawn from scratch.
- [T14Z-x/jersey-configurator-3d](https://github.com/T14Z-x/jersey-configurator-3d) (MIT): which choices a jersey designer offers and its front/back/side camera stops. Its shirt is a sculpted tube, which is the balloon look we wanted to leave.
- [pmndrs/drei](https://github.com/pmndrs/drei) (MIT): soft and contact shadow techniques.
- [ketaevweb/webcloth2](https://github.com/ketaevweb/webcloth2) (MIT): cloth in the browser. Not needed, the folds are baked.
- [gka/chroma.js](https://github.com/gka/chroma.js) (BSD-3), [web-padawan/vanilla-colorful](https://github.com/web-padawan/vanilla-colorful), [simonwep/pickr](https://github.com/simonwep/pickr), [mdbassit/Coloris](https://github.com/mdbassit/Coloris) (MIT): colour pickers. A book of cloth chips suits a kit better than a hue square.

## Rejected
- [accodes21/tshirt3d](https://github.com/accodes21/tshirt3d) and [Starklord17/threejs-t-shirt](https://github.com/Starklord17/threejs-t-shirt): the code is MIT, but the T-shirt model inside comes from elsewhere with no licence stated.
- [jmmorena/embroidery-shader](https://github.com/jmmorena/embroidery-shader): "Toolcraft Designer License", not open source. Not read beyond the licence; our embroidery is our own (`embroider()` in `js/kits3d.js`).
- [berkyes/realtime-cloth-sim](https://github.com/berkyes/realtime-cloth-sim), [ozkanumutege-png/kitmaker-3d](https://github.com/ozkanumutege-png/kitmaker-3d): no licence.
