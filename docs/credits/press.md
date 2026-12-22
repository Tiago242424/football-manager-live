# Credits: the press conference

Files: `js/press.js`, `js/press-room.js`, `js/press-bank.js`, `css/press.css`, `art/3d/press/`, `tools/press/bake_people.py`. Everything is served from our own folder; nothing is built or fetched at run time.

## In the game
| Repo | Licence | What was taken |
|---|---|---|
| [makehumancommunity/makehuman](https://github.com/makehumancommunity/makehuman) | code AGPL-3.0, **assets CC0-1.0** (LICENSE.md, section C) | Assets only: `base.obj`, `default.mhskel`, `default_weights.mhw` and the macro body targets. They are the bodies of all 15 people in `art/3d/press/people.bin`. None of its program code is in ours |
| [lohanidamodar/makehuman-threejs](https://github.com/lohanidamodar/makehuman-threejs) | code MIT, `data/wardrobe` **CC0-1.0** | Clothes, shoes and hair (suit, suit with tie, jacket, shirt, jumper, T-shirt, short01-04, bob01-02, ponytail01, long01, shoes02). Each file's own header says CC0; the bake stops at any that does not |
| [mrdoob/three.js](https://github.com/mrdoob/three.js) 0.170 | MIT | Already in `vendor/`: the renderer, `UnrealBloomPass`, `FullScreenQuad`, `RoundedBoxGeometry`, `mergeGeometries` |
| [pmndrs/postprocessing](https://github.com/pmndrs/postprocessing) | zlib, (c) 2015 Raoul van Rueschen | The method of `circle-of-confusion.frag` and `convolution.bokeh.frag`: near and far blur kept apart, the near field widened before the gather. The shaders in `js/press-room.js` are written again for one half-size pass; no lines copied |
| [productdevbook/seslen](https://github.com/productdevbook/seslen) | MIT | The recipe idea for short sounds: one noise buffer, a filter and a fast exponential envelope. The shutter, chair, microphone and murmur are ours |

Used only while baking, not shipped: [fast-simplification](https://github.com/pyvista/fast-simplification) (MIT), numpy, scipy, numba, Pillow.

## Read for the idea only
- [neurixone/ograf-templates](https://github.com/neurixone/ograf-templates) (MIT) and [osamah-haj/nodecg-lower-third](https://github.com/osamah-haj/nodecg-lower-third) (MIT): how long a lower third takes to wipe in, name above title, text changed only while hidden.

## Looked at and left out
- [makehumancommunity/mpfb2](https://github.com/makehumancommunity/mpfb2): GPL-3.0 code; its CC0 assets are the same as above.
- [dmaugis/makehuman-py3-assets](https://github.com/dmaugis/makehuman-py3-assets): the same clothes, but the 2016 copies still carry an AGPL header. Only its thumbnails were looked at.
- `kwnet_at_optical_glasses` in makehuman-threejs' wardrobe: its header says AGPL although the folder says CC0. Not used, so nobody in the room wears glasses.
- [Vuena/free-low-poly-characters-cc0](https://github.com/Vuena/free-low-poly-characters-cc0), [chibifire-stages/quaternius-stage](https://github.com/chibifire-stages/quaternius-stage), [KayKit-Furniture-Bits](https://github.com/KayKit-Game-Assets/KayKit-Furniture-Bits-1.0) (CC0): the first two seen in search only, the third cloned. Toy proportions; the brief asks for people who do not look like toys.
- three.js example characters (Michelle, Xbot, Soldier): Mixamo files, not free to pass on.
- [KhronosGroup/glTF-Sample-Assets](https://github.com/KhronosGroup/glTF-Sample-Assets): CesiumMan and RiggedFigure are CC-BY and far too simple; no microphone or conference chair. Table, microphones, chairs, cameras and lamps are modelled in `js/press-room.js`.
- [nodecg/nodecg-obs](https://github.com/nodecg/nodecg-obs), [bbc/VideoContext](https://github.com/bbc/VideoContext): nothing needed.
