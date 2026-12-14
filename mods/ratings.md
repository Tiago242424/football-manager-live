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
Position group: goalkeeper flag from Wikidata; otherwise goals per game >= .22 ATT, >= .07 MID, else DEF (a documented heuristic: the source has no outfield positions).

Attributes (sho, pas, tac, hea, pac, sta, dri, kee) = r + a position-template offset + a deterministic jitter of -4..+4 (hash of the player id). Legends: same formula at peak age 27 with their career, +4.

How ratings are used in game: they decide which real player stands in for which generated player at each club (best real keeper -> strongest generated keeper). The match engine keeps the game's own attributes so squads stay level and every browser replays the same economy; cards show the game's numbers.

Hand edits: `mods/liga-portugal/overrides.json`, keyed by Wikidata QID, any of `n, pos, r, a{...}, face{...}`.
