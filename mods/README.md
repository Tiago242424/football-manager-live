# Mod format
`mods/<id>/manifest.json` `{format:"fml-mod", id, version, name, groups?, files:{clubs,players,overrides}}`
`clubs.json` `[{id, n, s (3 letters), a, b (hex colours), legend:{id,n,born,nat,g,pos,r,peak,a,face}}]` - order = game club index.
`players.json` `[{id, club (s), n, age, nat (ISO2), g GK|DEF|MID|ATT, pos, r 1-100, a{sho,pas,tac,hea,pac,sta,dri,kee}, face{sk 0-9,hs 0-11,hc 0-7,bd 0-5,ey 0-3}}]`
`overrides.json` `{players:{<id>:{...partial player}}}`.
A single-file bundle `{manifest, clubs, players, overrides}` can be installed with "Install mod file". Validation: every club needs 18+ players and a legend; bad rows are dropped; a broken pack is refused with a message and the game keeps its own names.
Faces are generated from `face` specs. No photos.
