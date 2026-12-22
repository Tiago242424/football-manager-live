# Match-day stadium: repositories used

Cloned to `/home/claude/ui-library/stadium/` and read before use. Everything that ships is our own file or listed here.

| Repository | Licence | What we took |
|---|---|---|
| [dgreenheck/ez-tree](https://github.com/dgreenheck/ez-tree) (Daniel Greenheck) | MIT | **Used.** Its tree generator grows the oak, ash and aspen round the grounds. `tools/stadium/trees.mjs` runs it at a low level of detail and bakes the result into `art/3d/stadium/trees.bin` (49 kB). Its leaf and bark pictures are not used; ours are painted in code |
| [jeromeetienne/threex.volumetricspotlight](https://github.com/jeromeetienne/threex.volumetricspotlight) (Jerome Etienne) | MIT | **Ported.** The distance and angle fall-off of the floodlight beams (`beams()` in `js/stadium-turf.js`), moved to GLSL 3, many lamps in one draw call, faded out for the overhead view |
| [jeromeetienne/threex.proceduralcity](https://github.com/jeromeetienne/threex.proceduralcity) (Jerome Etienne, after Mr.doob) | MIT | **Ported.** The town's windows: a tiny canvas of rooms scaled up without smoothing, top and bottom vertex shading. Ours adds a second canvas for the lit rooms at night |
| [agargaro/octahedral-impostor](https://github.com/agargaro/octahedral-impostor) (Andrea Gargaro) | MIT | **Technique.** Photograph a model from several directions into an atlas once, pick the picture by viewing angle in the vertex shader. Our crowd uses 4 heights x 2 turns x 8 poses; the code is ours |
| [mrdoob/three.js](https://github.com/mrdoob/three.js) r170 | MIT | EffectComposer, RenderPass, UnrealBloomPass, OutputPass (already vendored in `vendor/three-addons`) for the High preset |

Read, and left out:

| Repository | Licence | Why not |
|---|---|---|
| [spacejack/terra](https://github.com/spacejack/terra) | CC BY-NC (whole), MIT (some shaders) | Non-commercial. Blades of grass are also invisible from a camera 180 m up |
| [James-Smyth/three-grass-demo](https://github.com/James-Smyth/three-grass-demo) | MIT | Same reason: 100,000 blades for nothing on this camera. The turf is one shaded plane instead |
| [N8python/n8ao](https://github.com/N8python/n8ao) | CC0 | Good, but a full-screen pass every frame for a scene that never moves. Contact shade is baked into the vertex colours |
| [Ameobea/three-good-godrays](https://github.com/Ameobea/three-good-godrays) | zlib-style | Needs a shadow map per light every frame |
| [StrandedKitty/three-csm](https://github.com/StrandedKitty/three-csm) | MIT | The camera is fixed and high, so one 2k-4k shadow map drawn once is sharper and free after that |
| [pmndrs/postprocessing](https://github.com/pmndrs/postprocessing) | zlib | three.js's own bloom was enough |
| [pmndrs/assets](https://github.com/pmndrs/assets) | CC0 | HDR skies of 1.5 MB each; the sky is drawn in a shader so it can follow the weather and the hour |
| [pmndrs/drei](https://github.com/pmndrs/drei), [FarazzShaikh/THREE-CustomShaderMaterial](https://github.com/FarazzShaikh/THREE-CustomShaderMaterial) | MIT | Tied to React, or a layer over `onBeforeCompile` we did not need |

MIT notice for the three projects whose code or output ships:

> Copyright (c) 2024 Daniel Greenheck. Copyright (c) 2013 Jerome Etienne. Copyright (c) 2011 Jerome Etienne.
> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions: The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
