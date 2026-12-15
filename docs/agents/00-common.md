# Shared brief for every agent (read first)

**Read docs/agents/EFFICIENCY.md first: it overrides anything below about agents, testing, screenshots and report length.**

## The product
football-manager-live: an online football management game for a group of friends. It is one file, `index.html` (about 10k lines), in repo Tiago242424/football-manager-live, deployed to Railway (https://web-production-1de31b56.up.railway.app) from `main`. The data lives in Supabase project ytkfiuqubskhenrdmmeu, table `fml_events` (event-sourced).

## Code map
Modules in index.html:
- `Sim`: the deterministic match engine.
- `CR`: career and economy helpers (`CR.wage`, `CR.value`, `CR.fair`).
- `FMSoc`: social and custom clubs. State comes from replaying `soc` events through `reduce()`; actions must be on the `ACTS` allow-list.
- `FMMk`: the market.
- `Badge`: crest SVGs. 10 shapes, 12 patterns, 13 emblems, and every club gets a unique design from `spec.idx`.
- `Kit`: shirt SVGs.
- `Online`: every screen.

How screens work:
- Screens render through `ofront(active, html, wide)`.
- Clicks dispatch on `data-o`; new code may also use `data-kf`.
- The economy is replayed in `econ(t)`. New economy event types go in the raw-push allow-list and get a handler in the event loop, and every rule must be deterministic.
- The `ROOMS` / `CLOSE` system draws the office, training, dressing, boardroom and scouting rooms as photos with hidden hotspots and liquid-glass close-ups.
- Art is in `art/*.webp`.

## Design rules
Tiago reads on a phone. Lead with the result, keep it short, and show screenshots.
- **Visual reference:** World League Football (ALP Interactive) is the main visual reference, with FM26/FM27 and FM Live second. Take inspiration from their layout and hierarchy, but copy no art, logos, names, screens or code.
- **One material:** Liquid Glass everywhere. Use the `--lq` gradient, blur 28px with saturate 1.8, 1px white hairlines at 0.14 alpha, and inset highlights.
- **Navigation:** keep the left rail as it is. Tiago loves it.
- **No AI slop:**
  - No emoji used as icons.
  - No identical card grids.
  - No eyebrow over every heading.
  - No filler text.
  - No visible button outlines on immersive scenes.
- **Motion:** animate only transform and opacity, with ease-out or spring curves, presses at 100–150ms and panels at 300–450ms. Respect reduced motion.
- **Real people:** no photos of real people anywhere in the game or the repo. Player faces are generated and stylised.

## Process
1. Work only in your own worktree and branch, named `agent/<topic>`.
2. Do not push to `main`. Commit to your branch and push the branch; the lead merges.
3. Test first. Every new feature gets a Playwright test in `tests/<topic>_test.py`, built on the pattern of `tests/econ2_test.py` (the MOCK, PIN and SHIFT harness).
4. Before you finish, run `office_test`, `kits_test`, `econ2_test`, `fair_test` and `contracts_test`. All must still pass.
5. Do not install anything system-wide. npm/pip packages for build scripts are fine. Ask the lead before adding a runtime dependency to index.html (CDN libraries from cdn.jsdelivr.net are acceptable if justified).
6. Do not edit code outside your area. If you must touch a shared function, keep the change minimal and list it in your report.

## Tools and limits
- **ComfyUI and Z-Image:**
  - These run on Tiago's MacBook Air M4 (16 GB), which you cannot reach.
  - If you need images, write ComfyUI workflow JSONs to `comfy/workflows/<topic>-NN.json`, using the format of the existing room workflows: 1280×720 or 1024×1024, int8 Z-Image Turbo, fixed seeds.
  - List the prompts in your report. The lead queues them on the Mac.
  - Until the images arrive, ship procedural or SVG fallbacks.
- **X/Twitter:** usually does not load for agents. Use WebSearch/WebFetch on Steam (app 5484940), thisiswlf.com, the worldleaguefootball.wiki, YouTube page descriptions, and press coverage. Use the FM27 and FM Live public pages the same way.

## Final report
Your final message to the lead must give:
- what shipped and on which branch,
- the commits,
- the test results,
- the screenshots (paths),
- the files and functions you touched,
- what is left,
- any image prompts for the Mac.
