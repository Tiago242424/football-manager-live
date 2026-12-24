/* atmos.js: what kind of match this is, worked out from the league as it stands: a derby, a cup or continental night, a title or relegation match, an ordinary Saturday, a friendly.
   The stand cameras, the crowd, the tifo, the torches and the fireworks all read this one answer. FMAtmos.of(M, { derby, table, teams, left, ct, cup }) -> { k, label, heat 0..1 } */
(() => { "use strict";
  const K = { derby: ["Derby day", .95], europe: ["Champions night", 1], cup: ["Cup night", .8], title: ["Title match", 1], relegation: ["Relegation fight", .75], big: ["Top of the table", .7], league: ["League match", .3], friendly: ["Friendly", .05] };
  function of(M, c) { let k = "league"; const h = c.pos ? c.pos(M.h) : 0, a = c.pos ? c.pos(M.a) : 0, n = c.teams || 20, played = c.played || 0;
    if (M.ct || c.ct) k = "europe"; else if (M.round != null && M.round < 0 && !M.cup) k = "friendly"; else if (c.derby) k = "derby"; else if (M.cup) k = "cup"; else if (played >= 5 && h && a) { const left = c.left == null ? 99 : c.left; if (left <= 6 && Math.min(h, a) <= 2 && Math.max(h, a) <= 6) k = "title"; else if (left <= 6 && Math.min(h, a) > n - 6) k = "relegation"; else if (h <= 4 && a <= 4) k = "big"; }
    return { k, label: K[k][0], heat: K[k][1] }; }
  window.FMAtmos = { of, K }; })();
