# Credits (UI polish, agent/polish)

Vendored code (all MIT, licence headers kept, files in vendor/):
- anime.js 3.2.2, Julian Garnier: list/card flip/bar fill enter, score bug bounce. vendor/anime.min.js
- shifty, Jeremy Kahn: money counters. vendor/shifty.js (+ shifty.js.LICENSE.txt, Penner easings BSD)
- ola, Francisco Presencia: rating counters. vendor/ola.min.js
- Motion (motiondivision/motion) mini animate + spring, bundled with esbuild: toast spring. vendor/motion-mini.js
- lottie-web light, Airbnb: goal ring burst (hand-made JSON), lazy-loaded on first goal. vendor/lottie_light.min.js
- gifenc, Matt DesLauriers: "Share goal" GIF, lazy-loaded. vendor/gifenc.esm.js
- CreateJS TweenJS (gskinner, MIT): Ease.getBackOut(1.7) formula for the card flip (js/polish.js).
- affectUI (flohoeller/affectui, MIT, Florian Hoeller): number-ticker roll keyframe and ease, used on the scoreline (css/polish.css).
- Uiverse.io (all elements MIT): dot loader and tab-underline patterns, rewritten in WLF colours.
- 21st.dev: toast category (shadcn/sonner pattern); implemented from scratch, no component code copied.

Principles applied, no code copied: Vercel Web Interface Guidelines; Emil Kowalski (animations.dev, sonner, vaul);
Make Interfaces Feel Better; Impeccable; uizze.com Anti UI Slop; Taste Skill (Leonxlnx); ThinkUI.

- two.js (jonobr1, MIT): flowing dashed attacking run lanes over the tactics pitch (.fmpitch/.mnpitch). Lazy-loaded. vendor/two.min.js
- Konva (konvajs, MIT): "Chalk cones" toggle on the corner board (#board), three draggable cones with spring scale. Lazy-loaded. vendor/konva.min.js
- Blender: already the source of our stadium GLBs (blender/ folder); no new asset.

Not used at runtime, and why:
- lume (MIT): lume 0.3.0-alpha.46 does not bundle (its @lume/element imports `__isPropSetAtLeastOnce`, which no published classy-solid exports; tried 0.4.4-0.5.2). three.js is already in the app for 3D.
- manim, remotion, motion-canvas: offline video renderers (Python/LaTeX, headless Chrome + ffmpeg pipelines); not rendered in this pass. Candidate: a 3 s goal sting video.
- flohoeller/affectui is React/TSX; only its MIT CSS keyframe/ease was adapted.
