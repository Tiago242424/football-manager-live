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

## UI27 pass (css/ui27.css, js/ui27.js) - snippets from the game-ui-polish skill
- Magic UI (magicuidesign/magicui, MIT): border-beam (next match card), shimmer-button (primary match CTA), blur-fade (section stagger), magic-card spotlight (KPI tiles, market cards), ripple-button (touch), animated-list (chat/inbox lines).
- shadcn/ui (MIT): Command (cmdk) pattern for the Ctrl/Cmd+K and "/" Go to palette (screens + visible players).
- sonner (Emil Kowalski, MIT): stacked toasts that fan out on hover (over the existing polish toasts).
- Uiverse.io galaxy (MIT, authors credited): SujitAdroja/nice-otter-97 switch, guilhermeyohan/white-cheetah-13 checkbox tick, cbolson/ugly-yak-75 radio, satyamchaudharydev/fresh-frog-39 dot loader, Bodyhc/plastic-dodo-97 input focus line, akshat-patel28/cold-chicken-82 tooltip.

## UI pass 30 (css/ui30.css, js/ui30.js)
Ported to vanilla HTML/CSS/JS via the game-ui-polish skill's game kit (no framework at runtime):
- daisyUI (MIT, Pouya Saadeghi): progress/XP bars, radial countdown ring, steps, toast, table, skeleton patterns.
- Motion Primitives (MIT, ibelick): reward reveal (morphing-dialog), segmented thumb (animated-background), text-scramble.
- HyperUI (MIT, Mark Mead): leaderboard table, button groups, badges, empty state.
- Flowbite (MIT, Themesberg): coach-mark popover positioning.
- NES.css (MIT, B.C.Rikko): segmented stock pips.

## Menu motion and sound (22 Dec 2026)
css/motion.css and js/motion.js are our own code. Timings and distances start from transitions.dev's shared scale (Jakub Antalik, Transitions.dev License: free use in projects, no redistribution as a library).
Read for ideas, nothing copied: codrops PageTransitions, ImageTilesMenu, RepeatingImageTransition, OnScrollViewSwitch (MIT), swup (MIT), barba (MIT), GoogleChromeLabs view-transitions-toolkit (Apache 2.0),
mdn dom-examples (CC0), Emil Kowalski's skill (MIT), websfx, uisfx and spanda (MIT). Not used because of their licences: animate.css (Hippocratic), Hover.css (paid for commercial use).

## Desktop build and options (22 Dec 2026)
Shipped: three.js 0.170 and 0.128 with GLTFLoader (MIT), supabase-js 2.121.0 (MIT), Barlow, Barlow Condensed and Bitter (OFL 1.1) are now served from our own files. The Steam build adds Electron (MIT) with Chromium (BSD and others, texts in the build) and steamworks.js 0.4.0 (MIT).
js/desk.js, css/desk.css and steam/ are our own code. Read for ideas, nothing copied: tinykeys, joypad.js, stats-gl (MIT), web-vitals (Apache 2.0).

- People in the 3D rooms (dressing room, press room, physio room, scouting, training, the directors): Microsoft Rocketbox Avatar Library, Copyright (c) 2020 Microsoft, MIT. Details: [credits/people3d.md](credits/people3d.md)
