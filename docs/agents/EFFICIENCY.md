# Token-lean development (from 15 Dec 2026)

The goal is the same game quality for far fewer tokens. Every agent and the lead follow these rules.

## Planning
- One agent per feature, and only for features bigger than about 2 hours of work. Small fixes are done by the lead directly, with no agent.
- At most 2 agents run at once. Parallel agents on one 13k-line file caused merge conflicts, reruns and timeouts that cost more than they saved.
- Models:
  - Sonnet for routine work (UI wiring, tests, CSS, data).
  - Opus only for engine, economy rules and tricky 3D.
  - Fable only for visual design judgement.
- Briefs stay short: point to files and functions, never paste code or background the repo already has.

## Reading code
- Never read index.html whole. Use `grep -n` to find the spot, then `sed -n 'a,bp' | cut -c1-200` to read about 40 lines.
- Search for a symbol before exploring around it.
- Don't re-read files you just edited.

## Editing
- Make small Python or sed replacements anchored on unique strings. No full-file rewrites.
- Keep each feature self-contained in its own module block, with one-line hooks into shared code. This also keeps merges conflict-free.

## Testing
- Run only the new feature's test plus the suites that touch the same code:
  - economy changes: econ2 and contracts;
  - room changes: office;
  - match changes: stadium3d.
- The full suite runs once a day, in the background, with output filtered to `passed|FAIL`.
- Tests have fixed waits that fail when the machine is busy. Retry a failed check once on its own before investigating; a known flake is not a bug.
- Pipe test output through `grep -E "passed|^FAIL"`. Never print full logs.

## Screenshots
- Each feature gets one screenshot at 1470px, and a phone shot only when the layout changes.
- Review screenshots at reduced scale.
- Send Tiago 1–3 images per feature, not sets of 10.

## Reports
- An agent report is at most 25 lines: what shipped, its tests, the files touched, and what's left.
- Lead replies to Tiago are short, and lead with the result.

## Art
- Make images in batches on the Mac, queued once (ComfyUI workflows in comfy/workflows/).
- Prefer Blender scripts and procedural art: the build is free and repeatable.
