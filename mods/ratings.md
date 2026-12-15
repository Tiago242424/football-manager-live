# Mod ratings (our own formula, 1-100)

Inputs per player, all open facts: career appearances `apps`, career goals `gls`, appearances for clubs in a top-five league `top5`, age, and the current club's level `lvl` (hand-set 68-86 in `tools/build_mod_pack.py`, from league standing).

```
exp  = 18 * log10(1 + apps) / log10(501)          # 0..18
big  = 10 * log10(1 + top5) / log10(201)          # 0..10
gpg  = gls / apps (0 if apps < 10)
out  = ATT 22*min(gpg,.6)/.6 | MID 14*min(gpg,.3)/.3 | DEF 6*min(gpg,.1)/.1 | GK 0
base = 0.55*lvl + exp + big + 0.5*out
age  = 1 - 0.022*(27-age) below 27; 1 to 30; 1 - 0.018*(age-30) above 30
r    = clamp(round(base*age), 1, 99)
```
Position: goalkeeper flag from Wikidata (P413 = goalkeeper). Outfield, in order:
1. Wikidata P413 labels when the builder gets a `--p413` file (centre-back CB, left/right-back LB/RB, defensive midfielder DM, midfielder CM, attacking midfielder AM, winger LW/RW, forward/striker ST).
2. Otherwise career goals per game (15+ games): >= .22 ATT, >= .07 MID, else DEF; inside the group DEF < .025 CB else full-back, MID < .10 DM, >= .15 AM, else CM, ATT >= .38 ST else winger. Full-backs and wingers alternate left/right inside a club.
3. Players with under 15 games fill the outfield group the squad is shortest of (target 3 GK, 8 DEF, 7 MID, 5 ATT).
Each player's `src.pos` says which rule placed him (gk, p413, gpg, fill).

Attributes (sho, pas, tac, hea, pac, sta, dri, kee) = r + a position-template offset + a deterministic jitter of -4..+4 (hash of the player id). Legends: same formula at peak age 27 with their whole career (`src.career_apps/gls`), +4; `peak: 27`.

## In a world whose commissioner picked the pack
- **Legends at their peak.** The club's reborn legend (ids 950000 + club) is the pack legend, aged 27 (not 17): attributes = pack attributes / 5 on the game's 0.2 grid, then the whole profile shifted so his overall = 16.4 + 0.11 * (r - 70), clamped to 16.4-18.6 (the band of the game's own legend ceilings), so no club gets a giant from history alone. He starts in the first team, on the wage the 17-year-old would have had, and his ceiling is his peak (no further growth). Clubs outside the pack keep the 17-year-old legends.
- **Squads.** Every pack club with more than 18 real players gets up to 21 squad places (the squad limit is 25; with the legend and wonderkid a computer-run club has 23). Extra players are clones of the club's weakest player of the position, 0.6 lower in every attribute, on no wage, so cash and wage bills are identical on day one (tests/mods3_test.py checks cash, bills, legend wages, a rebuilt world and a replayed match). They can still be sold or renewed like anyone else; renewals cost normal wages. The strongest real players by our rating take the squad places; the rest of the pack's players are kept in the file but not seated.

How ratings are used in game: they decide which real player stands in for which generated player at each club (best real keeper -> strongest generated keeper). The match engine keeps the game's own attributes so squads stay level and every browser replays the same economy; cards show the game's numbers.

Hand edits: `mods/liga-portugal/overrides.json`, keyed by Wikidata QID, any of `n, pos, r, a{...}, face{...}`.
