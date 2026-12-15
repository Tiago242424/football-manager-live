# Master prompt checklist

Every item from prompts 1–5 and the lead's addenda. ✅ = merged into main, 🔄 = an agent is working on it in round 2, ⛔ = blocked.

## 1. 3D stadium
- ✅ three.js loads only on the match screen; quality Low/Med/High; disposed on exit; falls back to 2D
- ✅ Deterministic stadium spec (capacity, tiers, roof, floodlights, colours)
- ✅ Pitch, goals and nets; stands; crowd in home and away colours; tifo; day, dusk and night; rain and snow; LED boards flash on a goal; broadcast camera; set-piece zoom; 8-second intro
- ✅ Readable crowd (one draw call, 4 poses), stand depth, trusses, pylons, dugouts
- ✅ Running players with numbers, celebration, goal replay, half-time camera, net ripple, mowing per club, pitch wear
- ✅ Glass scoreboard visible in 3D
- ⛔ Side-by-side check against WLF screenshots (Steam blocked; needs the Mac or Tiago)
- ⛔ 60fps check on a real GPU (needs the Mac)

## 2. 3D asset pipeline
- ✅ Audit and decision table, Meshy costs in €, Mac install list
- ✅ Proof asset (league trophy GLB) and the Model3D viewer in the trophy shelf
- ✅ 23 more assets made in code; trophy cabinet from real wins; 3D drill kit, treatment bed and ice bath
- ⏳ Office and stadium props not yet placed in a scene
- ⛔ Z-Image texture atlases (8 workflows ready; needs the Mac)
- ⏸ Meshy human figures (needs Tiago to approve about €18)

## 3. Crest studio
- ✅ Badge v2, 200 unique crests with contrast checked, transparent everywhere, studio with undo, randomise, compare and export
- ✅ Lion, eagle, wolf, stag and shell redrawn; 8 Portuguese emblems; save-button contrast; phone bubble

## 4. Immersion and motion
- ✅ Dolly between rooms, parallax in close-ups, View Transitions on the rail, training impact scene from real econ diffs, sounds, glass notes, reduced motion
- ✅ Placeholder spots for academy, medical and tunnel
- ✅ Menus rebuilt on WLF's layout: context bar, sub-tabs, main column, detail panel on 8 screens
- ⛔ Room photos for academy, medical and tunnel (needs the Mac)

## 5. Mods, faces, cards
- ✅ Liga Portugal open-data pack with legends; league-wide setting; generated faces
- ✅ Realistic cards (all tiers); EA FC CSV and FM view importer; local facepack import
- ✅ Barlow Condensed, 157 flags, corner shadow fixed, holographic tilt with parallax, new EA FC-style layout
- ✅ Five more leagues (England, Spain, Germany, Italy, France), one per world; legends at 27; squads up to 21; 99.7% import match; realnames.json removed
- ⛔ Outfield positions from Wikidata P413 (wikidata.org blocked; builder accepts the file)

## World League Football audit (from the earlier list)
- ✅ Contract talks
- ✅ Medicals on signings (grade, withdraw / renegotiate / sign, replayed)
- ✅ Team Report (units vs league, depth, ages, contracts, recruitment needs)
- ✅ X-Ray panel (pass network, build-ups, sprints, xG race, momentum, pitch control, team shape)
- ✅ Broadcast packages per league (8 fictional channels) and VAR check moments
- ⏳ Pro mode, academies abroad, TV punditry, sponsors, custom home: round 4
