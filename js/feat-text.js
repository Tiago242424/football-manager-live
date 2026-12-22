/* feat-text.js: the newspaper's writer. A small grammar engine and a phrase book of football English.
   The idea of the engine is Tracery's (Kate Compton, galaxykate/tracery, Apache-2.0): rules that expand other rules, #slots# and .modifiers.
   Written again from scratch for this game, with three things Tracery does not have: a fixed seed (everybody in the league reads the same
   paper), a memory (no template and no sentence is used twice in one issue), and conditions, so a line is only offered when its facts are true.
     #name#        a fact, or another rule          #name.cap#  first letter large      #name.s#  possessive
     {a|b|c}       one of these, chosen by the seed
   A line whose fact is missing is never printed: say() gives "" instead. */
(() => {
  "use strict";
  const WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"], ORDW = ["", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth"];
  const num = n => n >= 0 && n <= 12 ? WORDS[n] : String(n), cap = s => s ? s[0].toUpperCase() + s.slice(1) : s, poss = s => /s$/i.test(s) ? s + "'" : s + "'s", ordw = n => n >= 1 && n <= 12 ? ORDW[n] : FMFeat.ord(n);
  const MOD = { cap, s: poss, num: v => num(+v), ord: v => FMFeat.ord(+v), ordw: v => ordw(+v), up: s => s.toUpperCase() };

  function Writer(seed) {
    const r = FMFeat.rng(seed), used = new Map(), seen = new Set(); let missing = false;
    const w = { r, int: n => Math.floor(r() * n), pick: a => a[Math.floor(r() * a.length)], used, seen };
    // take the least-used alternatives first, so a phrase comes back only when every other one has had its turn
    function choose(id, list, c) { const ok = []; let low = 1e9; list.forEach((x, i) => { const cond = Array.isArray(x) ? x[0] : null, t = Array.isArray(x) ? x[1] : x; if (cond && !cond(c)) return; const u = used.get(id + ":" + i) || 0; if (u < low) { low = u; ok.length = 0; } if (u === low) ok.push([i, t]); }); if (!ok.length) return null; const k = ok[Math.floor(r() * ok.length)]; return { k: id + ":" + k[0], t: k[1], u: low }; }
    function fill(t, c, depth) { if (depth > 8) { missing = true; return ""; }
      t = t.replace(/\{([^{}]*)\}/g, (_, a) => { const L = a.split("|"); return L[Math.floor(r() * L.length)]; });
      return t.replace(/#([A-Za-z0-9_]+)((?:\.[a-z]+)*)#/g, (_, k, mods) => { let v = c[k]; if (typeof v === "function") v = v(); if (v == null) { if (LEX[k]) { const ch = choose("lex." + k, LEX[k], c); if (!ch) { missing = true; return ""; } used.set(ch.k, ch.u + 1); v = fill(ch.t, c, depth + 1); } else { missing = true; return ""; } }
        v = String(v); for (const m of mods.split(".").filter(Boolean)) v = MOD[m] ? MOD[m](v) : v; return v; }); }
    const skeleton = (s, c) => { let t = s; for (const k in c) { const v = c[k]; if (typeof v === "string" && v.length > 2) t = t.split(v).join("~"); } return t.replace(/\d+/g, "0").replace(/[^\p{L}~0 ]/gu, "").toLowerCase().trim(); };
    // one sentence (or headline) from a rule. Never one that has been printed in this issue; "" when the rule has nothing true and new to say
    w.say = (rule, c, tries) => { const list = LEX[rule]; if (!list) throw new Error("No rule " + rule); for (let i = 0; i < (tries || 14); i++) { const ch = choose(rule, list, c); if (!ch) return ""; if (ch.u > 0 && !(tries > 20)) { return ""; } missing = false; const s = tidy(fill(ch.t, c, 0)); if (missing) { used.set(ch.k, ch.u + 1); continue; } const sk = skeleton(s, c); if (seen.has(sk) || seen.has(s)) { used.set(ch.k, ch.u + 1); continue; } used.set(ch.k, ch.u + 1); seen.add(sk); seen.add(s); return s; } return ""; };
    // the same, for rules made of interchangeable parts (goals): the template may come back, the finished sentence may not
    w.mix = (rule, c) => { for (let i = 0; i < 24; i++) { const ch = choose(rule, LEX[rule], c); if (!ch) return ""; missing = false; const s = tidy(fill(ch.t, c, 0)); used.set(ch.k, ch.u + 1); if (missing) continue; const sk = skeleton(s, c); if (seen.has(sk) || seen.has(s)) continue; seen.add(sk); seen.add(s); return s; } return ""; };
    w.part = (rule, c) => { for (let i = 0; i < 12; i++) { const ch = choose(rule, LEX[rule], c || {}); if (!ch) return ""; used.set(ch.k, ch.u + 1); missing = false; const s = fill(ch.t, c || {}, 0); if (!missing) return s; } return ""; };
    return w; }
  const tidy = s => cap(s.replace(/\s+/g, " ").replace(/ ([,.;:!?])/g, "$1").replace(/\.\./g, ".").replace(/,(\s*,)+/g, ",").replace(/,\s*([.;:])/g, "$1").trim());

  const is = (k, v) => c => c[k] === v, has = k => c => !!c[k], no = k => c => !c[k], gt = (k, v) => c => c[k] >= v, lt = (k, v) => c => c[k] <= v, all = (...f) => c => f.every(g => g(c));
  /* ---------- the phrase book ---------- */
  const LEX = {
    /* ---- how a goal was scored: past tense, the scorer is the subject ---- */
    vp_pen: ["scored from the penalty spot", "converted the penalty", "tucked away the penalty", "put the spot-kick in the net", "made no mistake from the spot", "dispatched the penalty", "took the penalty himself and scored it"],
    vp_fk: ["scored direct from a free kick #d# metres out", "put a #d#-metre free kick into the net", "beat the goalkeeper with a free kick from #d# metres", "settled over a free kick #d# metres out and found the net"],
    vp_chead: ["headed in from a corner", "met a corner with his head and found the net", "nodded in a corner", "got his head to a corner kick and scored", "scored with a header at a corner", "turned a corner in with his head"],
    vp_corner: ["turned in a corner", "forced the ball in at a corner", "scored after a corner was not cleared", "finished off a corner", "made a corner count"],
    vp_head: ["headed home from #d# metres", "nodded the ball in", "scored with his head", "headed past the goalkeeper", "found the net with a header"],
    vp_far: ["let fly from #d# metres and scored", "found the net from fully #d# metres", "scored from #d# metres out", "beat the goalkeeper from #d# metres", "had a go from #d# metres and was rewarded", "hit one from #d# metres that the goalkeeper could not keep out"],
    vp_near: ["finished from close range", "turned the ball in from #d# metres", "scored from no distance at all", "put it away from #d# metres", "bundled the ball over the line", "scored from inside the six-yard box"],
    vp_counter: ["finished off a counter-attack", "scored on the break", "ended a quick break with a goal", "made a counter-attack pay", "ran on to the end of a break and scored"],
    vp_cross: ["turned in a cross", "met a cross and scored", "got on the end of a cross", "put a cross into the net", "converted a cross from #d# metres"],
    vp_rebound: ["scored the rebound", "was first to the loose ball and put it in", "followed up to score", "reacted quickest when the ball came back out"],
    vp_lball: ["made a long ball count", "ran on to a long ball and scored", "turned a long pass into a goal", "chased a long ball and finished"],
    vp_set: ["scored from a set piece", "finished off a set piece", "made a set piece pay", "found the net from a dead ball"],
    vp_open: ["scored", "found the net", "beat the goalkeeper from #d# metres", "finished from #d# metres", "put the ball in the net", "took his chance", "scored from #d# metres", "applied the finish"],
    as_: ["", "", "", ", set up by #as#,", " from #as.s# pass", ", with #as# the provider,", " after #as# picked him out", " thanks to #as#", " off a pass from #as#"],
    ph_open: [" to put #T# in front", ", and #T# had the lead", " for the opening goal", " to break the deadlock", ", and #T# were ahead", " to open the scoring", " to give #T# the lead", " for the first goal of the night"],
    ph_eq: [" to bring #T# level", ", and it was level at #cur#", " to make it #cur#", " for the equaliser", " to draw #T# level", ", and #T# were back in it at #cur#", " to cancel out the lead"],
    ph_again: [" to put #T# back in front", ", and #T# led again", " to restore the lead", ", and #T# were ahead once more"],
    ph_turn: [" to turn the match around", ", and suddenly #T# were in front", [has("won"), " to complete the comeback"], ", and #T# had come from behind to lead"],
    ph_two: [" to double the lead", " to make it #cur#", ", and #T# had two goals to defend", ", and it was #cur#", " for a two-goal cushion"],
    ph_more: [" to make it #cur#", ", and it was #cur#", " to stretch the lead to #lead#", " to put the match out of reach", ", and the scoreboard read #cur#", " to pile on the pain"],
    ph_back: [" to give #T# hope at #cur#", " to halve the deficit", ", and #T# had a way back", " to make it #cur# and set up a nervous finish"],
    ph_cons: [", though it was no more than a consolation", " to make it #cur#, too late to matter", ", which spared a few blushes and nothing else", " for a goal that changed only the scoreline"],
    ph_win: [" to win it", " for the winner", ", and that was the match", ", and there was no way back", " to settle it"],
    tm_early: ["after only #m# minutes", "inside #m1# minutes", "with #m# minutes on the clock", "in the #mord# minute", "almost before the crowd had settled"],
    tm_mid: ["after #m# minutes", "in the #mord# minute", "on #m# minutes", "with #m# minutes gone"],
    tm_ht: ["just before the break", "on the stroke of half-time", "shortly before half-time", "with the interval in sight"],
    tm_re: ["soon after the restart", "early in the second half", "moments into the second half", "within minutes of the restart"],
    tm_hour: ["on the hour", "around the hour mark", "an hour in"],
    tm_late: ["with #left# left", "in the #mord# minute", "with #left# to play", "late on", "with #left# on the clock"],
    tm_end: ["in stoppage time", "deep into stoppage time", "in added time", "with the referee checking his watch"],
    goal: ["#tm.cap#, #p# #vp##as_##ph#.", "#p# #vp##ph# #tm#.", "#p# #vp# #tm##ph#.", "#tm.cap# #p# #vp##ph#.", [has("as"), "#as# created it and #p# #vp# #tm##ph#."], [has("as"), "#tm.cap#, #as# found #p#, who #vp##ph#."], "It was #p# who #vp# #tm##ph#."],
    owngoal: ["#tm.cap#, #p# put the ball into his own net#ph#.", "#p# turned the ball past his own goalkeeper #tm##ph#.", "The next goal was an own goal: #p#, #tm##ph#.", "Nobody will thank #p# for the own goal #tm##ph#."],
    pair: ["Then came two goals in #gap# minutes.", "What followed was #gap# minutes that decided the match.", "Two more arrived in the space of #gap# minutes.", "The match turned inside #gap# minutes."],
    goals_plain: [[is("n", "many"), "#list# got the goals for #T#."], [is("n", "many"), "The scorers for #T# were #list#."], [is("n", "many"), "#T# had #list# to thank for the goals."], [is("n", "many"), "On the scoresheet for #T#: #list#."], [is("n", "one"), "#list# scored for #T#."], [is("n", "one"), "The goal for #T# came from #list#."], [is("n", "one"), "#list# was the man who scored for #T#."],
      [is("n", "both"), "#list# scored both goals for #T#."], [is("n", "both"), "Both #T# goals came from #list#."], [is("n", "alone"), "#list# scored every goal #T# got."]],

    /* ---- the first paragraph of a report ---- */
    in_win: ["#W# beat #L# #sc# in a match that {was closer|had more to it} than {some expected|the score suggests}.", "#W# took the points from #L# with a #sc# win at #V#.", "There was not much between them for long spells, but #W# left with a #sc# win over #L#.", "#W# did enough, and enough was #sc#, to see off #L#.", "A #sc# win for #W# at #V#, and #L# will feel they {have been here before|know the feeling}.", "#L# went down #sc# to #W# and can have few complaints.", "#W# are better off by three points after a #sc# win over #L#.", "The points went to #W#, #sc# winners against #L#.", "#sc# to #W#, and #L# are left to pick over what went wrong.", "#W# got the better of #L# at #V#, #sc# the final score.", "For #L# it was one to forget; for #W#, #sc# winners, one to {frame|file away}.", "#W# had an answer for most things #L# asked, and won #sc#."],
    in_thrash: ["#W# were {ruthless|merciless|rampant}. #L# were beaten #sc# and it could not be called unfair.", "#L# will want this one struck from the record. #W# won it #sc#.", "A hiding, plain and simple: #W# #sc# #L#.", "There are bad days, and then there is losing #sc#, which is what #L# did against #W#.", "#W# ran up #Wgw# against #L# at #V# and did not look tired of it.", "By the end #L# were counting the minutes. #W# won #sc#."],
    in_narrow: ["One goal was enough. #W# beat #L# #sc# at #V#.", "#W# edged #L# #sc# in a match that never quite let anybody relax.", "It was tight, it was tense and it finished #sc# to #W#.", "A single goal separated #W# and #L#, and it was #W# who had it.", "#W# squeezed past #L#, #sc#, and the final whistle was the best sound of the night.", "By the narrowest of margins, #sc#, #W# got past #L#."],
    in_draw: ["#H# and #A# shared the points after a #sc# draw at #V#.", "Nobody won and nobody quite deserved to: #H# #sc# #A#.", "#H# and #A# cancelled each other out, #sc#.", "A point each for #H# and #A#, and both will say it should have been three.", "All square at #V#, where #H# and #A# drew #sc#.", "#sc# it finished between #H# and #A#, and there will be no arguments here.", "Neither #H# nor #A# could find a winner in a #sc# draw."],
    in_goalless: ["#H# and #A# played out a goalless draw at #V#.", "No goals at #V#, where #H# and #A# took a point apiece.", "Ninety minutes, no goals: #H# and #A# finished as they started.", "The scoreboard operator at #V# had the night off. #H# 0–0 #A#."],
    in_feast: ["#tgw.cap# goals, and nobody left early. #H# #hs#–#as# #A# was a match for the neutral.", "Defending was optional at #V#, where #H# and #A# shared #tgw# goals.", "If you like your football tidy, look away: #H# #hs#–#as# #A#.", "#tgw.cap# goals went in at #V# and several people will be asked to explain them."],
    in_upset: ["The table said one thing and #W# said another. They beat #L# #sc#.", "#W# started the day in #wpos.ord# place and #L# in #lpos.ord#. You would not have known.", "Nobody gave #W# much of a chance against #L#. They won #sc#.", "Somebody forgot to tell #W# how this was supposed to go. They beat #L# #sc#.", "#L# were expected to win. #W# had not been informed, and won #sc#."],
    in_derby: ["The derby belongs to #W#, who beat #L# #sc# at #V#.", "Local pride was at stake and #W# took all of it, #sc# against #L#.", "There is one match #L# do not want to lose, and they lost it: #W# won the derby #sc#.", "The neighbours will be insufferable. #W# beat #L# #sc# in the derby."],
    in_derbydraw: ["The derby finished #sc#, which leaves #H# and #A# exactly where they were: arguing.", "Honours even in the derby. #H# #sc# #A#, and the argument goes on."],
    /* ---- the turning point ---- */
    red: ["The match changed {when|the moment} #p# was sent off #tm#.", "#R# finished with ten men after #p# saw red #tm#.", "#p# was sent off #tm# and #R# had to do the rest a man short.", "A red card for #p# #tm# did #R# no favours."],
    penmiss: ["#p# had a penalty and did not score it, which is the sort of thing that keeps a man awake.", "It might have been different had #p# scored his penalty.", "#p# will replay his missed penalty for a day or two.", "There was a missed penalty too, and #p# will not need reminding whose."],
    comeback: ["#W# had been #def# down, which made it all the sweeter.", "Not bad for a side that had trailed by #defw#.", "It is worth remembering that #W# were behind by #defw# at one stage.", "Being #defw# down did not seem to trouble them for long."],
    lead_lost: ["#L# had led #ldsc# and will wonder where it went.", "#L# were #ldsc# up and let it slip.", "The lead #L# held was gone long before the end."],
    /* ---- chances: the expected-goals story in plain words ---- */
    xg_fair: ["On chances alone it was about right: #xw# expected goals to #xl#.", "The better chances went to the winners, #xw# expected goals against #xl#.", "The numbers back the result up, #xw# to #xl# on expected goals.", "Nobody can say the result lied: the chances added up to #xw# goals against #xl#."],
    xg_rob: ["#L# will point to the chances: theirs were worth #xl# goals, and #W# made do with #xw#.", "The numbers tell a different story. #L# had the better chances, #xl# expected goals to #xw#.", "Smash and grab is a fair description: #W# won it on chances worth #xw# goals to #xl#.", "Football does not pay out on chances. If it did, #L# would have won, #xl# to #xw#."],
    xg_draw: ["The chances were worth #xh# goals to #H# and #xa# to #A#, so a point each will do.", "On expected goals it was #H# #xh#, #A# #xa#.", "Add up the chances and you get #xh# for #H# and #xa# for #A#."],
    xg_waste: ["#T# had #sh# shots and will not enjoy the video.", "#sh# shots, #gl# goals: #T# need to be sharper than that.", "#T# took #sh# shots to score #gl#, which is a lot of work."],
    keeper: ["#k# made #sv# saves and needed every one.", "Without #k#, who made #sv# saves, it could have been much worse.", "#sv# saves for #k# in the #KT# goal tell you who was busier.", "#k# was the busiest man on the pitch, with #sv# saves."],
    wood: ["#T# hit the woodwork as well.", "The frame of the goal got in the way of #T# too.", "#T# also struck the woodwork, which never appears on the scoreboard."],
    poss: ["#T# had #po# per cent of the ball and not enough to show for it.", "All that possession, #po# per cent of it, and #T# got nothing.", "#T# kept the ball for #po# per cent of the match. It did not help."],
    /* ---- the best player ---- */
    star: ["Best on the pitch was #p#, who earned #art# #rt# in our marks.", "#p# was the pick of the players with a mark of #rt#.", "Our reporter gave #p# #rt# out of ten, the best mark of the match.", "If there was a match ball to hand out, #p# would have had it: #rt# out of ten.", "Nobody played better than #p#, marked at #rt#.", "#p# stood out, and #rt# is the mark that says so.", "The best mark, #rt#, went to #p#."],
    star_goals: ["#p# scored #ngw# and earned #art# #rt#, the best mark on the pitch.", "#p#, with #ngw# goals and a mark of #rt#, had the kind of day players talk about for years.", "#ngw.cap# goals and #rt# out of ten: #p# can have the week off."],
    /* ---- what it means ---- */
    up: ["The win lifts #W# to #wp.ordw#.", "#W# climb to #wp.ordw# as a result.", "It moves #W# up to #wp.ordw# in the table.", "#W# are now #wp.ordw#, and looking up."],
    top: ["#W# are top, and top is where they mean to stay.", [has("stay"), "It keeps #W# at the head of the table."], [no("stay"), "It sends #W# to the top of the table."], "The table has #W# at the top of it.", "#W# lead the league, and nobody can say they have not worked for it."],
    down: ["#L# drop to #lp.ordw#.", "#L# slip to #lp.ordw# and the questions start.", "It leaves #L# #lp.ordw#, which is not where they planned to be."],
    bottom: ["#L# are bottom, and somebody has to be.", "#L# are at the foot of the table and need a result soon.", "The table does not flatter #L#, who prop up the rest."],
    nexty: ["Next for #To#: #O#, #wh#.", "#T# go again {when they meet|against} #O# #wh#.", "#T# have #O# next, #wh#.", "Then it is #O# for #To#, #wh#.", "#O# are waiting #wh#."],

    /* ---- headlines: the front page ---- */
    h_upset: ["#Ws# tear up the script", "Nobody told #Ws#", "#Ls# brought back to earth", "The form book goes out of the window", "#Ws# do what nobody saw coming", "Down go #Ls#", "Reality bites #Ls#", "Small print: #Ws# can play"],
    h_derby: ["Derby day belongs to #Ws#", "Bragging rights: #Ws#", "#Ws# own the neighbourhood", "Next door's trouble", "The derby is #Ws.s# to keep", "Quiet, please, #Ls#: the neighbours won"],
    h_derbydraw: ["Honours even, tempers less so", "Neighbours, still not speaking"],
    h_thrash: ["#Ws# hit #Wgw#", "#Wgw.cap#, and counting", "#Ls# taken to pieces", "No mercy from #Ws#", "A long night for #Ls#", "#Ws# run riot", "Mercy rule needed at #Vs#"],
    h_feast: ["#tgw.cap# goals and no apologies", "Defenders wanted", "The night nobody defended", "Goals, goals, goals at #Vs#", "#hs#–#as#: catch your breath"],
    h_late: ["#pn# at the death", "Late, later, #pn#", "#pn# leaves it late", "The last word goes to #pn#", "Stay to the end, always", "#Ws# steal it at the finish"],
    h_comeback: ["From #defw# down to three points up", "#Ws# refuse to lie down", "Never write off #Ws#", "Dead and buried? Not #Ws#", "#Ls# let it slip"],
    h_hat: ["Three cheers for #pn#", "#pn# helps himself to #ngw#", "#ngw.cap# of the best from #pn#", "#pn# keeps the ball", "The #pn# show"],
    h_leader: ["#Ws# go top", "New name at the top: #Ws#", "Catch #Ws# if you can", "#Ws# take the wheel", "There are new leaders, and they are #Ws#"],
    h_race: ["#gapw.cap# in it at the top", "#Ws# and #Ls#, neck and neck", "Nobody blinks at the top", "A title race, a proper one"],
    h_clear: ["#Ws# pull clear", "Who stops #Ws#?", "#Ws# out in front, alone", "Daylight for #Ws#"],
    h_wonder: ["#pn#, #age#, remember the name", "First of many for #pn#", "The boy #pn#", "#pn# is off the mark at #age#", "Too young to be nervous: #pn#"],
    h_slump: ["#Ls# stop the rot? Not yet", "#nw.cap# defeats and falling", "Where do #Ls# go from here?", "The longest week at #Ls#", "#Ls# lose their way, again", "No way out for #Ls#"],
    h_streak: ["#nw.cap# in a row for #Ws#", "#Ws# cannot stop winning", "Make it #nw#: #Ws# roll on", "The habit #Ws# will not break"],
    h_unbeaten: ["Still nobody has beaten #Ws#", "#nw.cap# matches, no defeats: #Ws#", "Who will beat #Ws#?"],
    h_record: ["Record broken: #price# for #pn#", "#Ws# smash the record for #pn#", "The #price# man", "#pn# becomes the league's dearest"],
    h_rob: ["Daylight robbery at #Vs#", "#Ws# take the money and run", "How did #Ls# lose that?", "One for the insurance claim, #Ls#"],
    h_first: ["At last: #Ws# get their win", "Lift the shutters, #Ws# have won", "The wait is over for #Ws#"],
    h_champ: ["Champions: #Ws#", "#Ws# take the crown", "It is #Ws.s# title"],
    h_cupwin: ["The cup goes to #Ws#", "#Ws# lift the cup", "Silver for #Ws#"],
    h_win: ["#Ws# take the points at #Vs#", "#Ws# get the job done", "Business as usual for #Ws#", "#Ws# find a way past #Ls#", "Too much #Ws# for #Ls#", "#Ws# hold their nerve", "#Ls# come up short", "#Ws# keep it simple", "A good day to be from #Ws#"],
    h_draw: ["Nothing to choose between #Hs# and #As#", "A point each and a long drive home", "#Hs# and #As# call it quits", "Stalemate at #Vs#", "Even Stevens at #Vs#"],
    /* headlines for the shorter reports */
    r_win: ["#Ws# see off #Ls#", "#pn# points the way for #Ws#", "#Ls# leave with nothing", "#Ws# too good for #Ls#", "#pn# makes the difference", "Job done for #Ws#", "#Ls# caught cold", "#Ws# make it count", "#pn# lights it up at #Vs#", "Points in the bag for #Ws#", "#Ws# keep their heads", "#Ls# out of answers"],
    r_draw: ["#Hs# and #As# share it", "All square at #Vs#", "A point apiece", "No winner at #Vs#", "#Hs# held by #As#", "#As# dig in for a point"],
    r_big: ["#Ws# in the mood", "Rough night for #Ls#", "#Ws# fill their boots", "#Ls# swept aside", "#Ws# turn on the style"],
    r_narrow: ["#Ws# squeeze home", "One is plenty for #Ws#", "#Ws# by a whisker", "Fine margins favour #Ws#", "#pn# settles it"],
    r_goalless: ["Blanks fired at #Vs#", "Goals wanted, apply at #Vs#", "Nil, nil and not much else"],

    /* ---- the line under the front-page headline ---- */
    d_match: ["#W# #sc# #L#, and {plenty to talk about|a result with consequences|the week's big story}.", "#W# beat #L# #sc# and the table {feels|looks} different this morning.", "It finished #sc# at #V#, and #L# are still working out how.", "#sc# at #V#: how #W# did it, and what #L# do now."],
    d_draw: ["#H# #hs#–#as# #A#: a point each, and more questions than answers.", "It finished #hs#–#as# at #V#. Both sides wanted more."],
    d_leader: ["#W# lead the table with #pts# points after a week that {changed the picture|shook things up}.", "#pts# points from #plm# and a clear view of everybody else: #W# are the team to catch."],
    d_race: ["#W# have #pts# points, #L# have #pts2#, and there is a long way to go.", "First against second, with only #gapp# between them."],
    d_slump: ["#nw.cap# straight defeats have left #L# #lp.ordw# in the table.", "#L# have now lost #nw# in a row. {Something has to change|The mood is not good}."],
    d_streak: ["#nw.cap# straight wins have taken #W# to #wp.ordw# in the table.", "#W# have won #nw# in a row and are making it look {routine|easy}."],
    d_unbeaten: ["#nw.cap# league matches without defeat, and #W# sit #wp.ordw#."],
    d_wonder: ["A first goal for #club# at the age of #age#: #p# made his mark against #L#.", "He is #age#, he plays for #club#, and he has just scored his first goal."],
    d_record: ["#to# paid #price# for #p#, the highest fee this league has seen.", "The league has a new record fee: #price#, from #to#, for #p#."],
    d_champ: ["#W# win the league with #pts# points."],

    /* ---- running stories, one paragraph each, for the front page of a quiet week ---- */
    s_leader: ["#W# are top of the table with #pts# points from #plm#, #gapp# ahead of #S#.", "The leaders are #W#, with #pts# points; #S# are #gapp# behind."],
    s_leader2: ["#W# have scored #gf# and let in #ga#.", "The record of #W# reads #w# won, #dr# drawn, #lo# lost.", "#W# have won #w# of #pl#."],
    s_change: ["A week ago it was #O# at the top.", "They took over from #O#, who led the way seven days ago.", "#O# had been in front until this week."],
    s_race: ["At the top there is almost nothing in it: #W# on #pts# points and #L# on #pts2#.", "#W# lead #L# by #gapp#, which is to say by very little."],
    s_slump: ["#L# have lost #nw# matches in a row, the last of them #lsc# against #O#.", "The defeat by #O#, #lsc#, was the #nord# in succession for #L#."],
    s_slump2: ["In that time they have scored #gf# and conceded #ga#.", "#gf.num.cap# scored, #ga# conceded: the run in numbers."],
    s_slump_m: ["#mg# is the man in charge, and the man who has to find an answer.", "The answer has to come from #mg#, who picks the team.", "All eyes are on #mg# now."],
    s_streak: ["#W# have won #nw# on the trot, the latest #lsc# against #O#.", "Win number #nw# in a row came against #O#, #lsc#."],
    s_streak_m: ["#mg# has them believing.", "Credit #mg#, who has hardly put a foot wrong.", "#mg# picks the team, and the team keeps winning."],
    s_unb: ["#W# have gone #nw# league matches without losing.", "Nobody has beaten #W# in #nw# league matches."],
    s_wonder: ["#p# is #age# and, as of this week, a goalscorer.", "Remember where you were: #p#, aged #age#, has his first goal for #club#."],
    s_wonder2: ["It came against #O# in a match that finished #lsc#.", "#O# were on the receiving end, in a match that ended #lsc#."],
    s_record: ["#p# has moved from #from# to #to# for #price#.", "#to# have made #p# the most expensive player this league has known, at #price#."],
    s_record2: ["The old mark was #old#, paid for #op#.", "It beats the #old# paid for #op#."],
    s_record3: ["He is #age#, #art2# #posn#, and he arrives with everything to prove.", [lt("age", 23), "At #age#, the #posn# has time on his side, and a price to live up to."], [gt("age", 24), "At #age#, the #posn# should be in his best years. At that price he had better be."]],

    /* ---- in brief ---- */
    b_win: ["#W# won #sc# against #L#.", "#sc# to #W# against #L#.", "#L# lost #sc# to #W#."],
    /* ---- transfers ---- */
    t_head: ["Money moves", "Who went where", "The week in the market", "Signed, sealed", "Comings and goings", "Ink still wet"],
    t_fee: ["#to# have signed #p# from #from# for #price#.", "#p# joins #to# from #from#. The fee is #price#.", "#price# takes #p# from #from# to #to#.", "It cost #to# #price# to prise #p# away from #from#.", "#from# have let #p# go to #to# for #price#."],
    t_free: ["#to# have picked up #p#, who was without a club.", "#p# is off the market: #to# have given him a contract.", "A free agent no more: #p# has signed for #to#.", "#to# have added #p#, who had been looking for a club."],
    t_rel: ["#p# has left #from# and is a free agent.", "#from# and #p# have parted.", "#p# is looking for a club after leaving #from#."],
    t_ret: ["#p# has hung up his boots.", "#p# has retired. We wish him well."],
    t_who: ["He is #age#, #art2# #posn#.", "The #posn# is #age#.", [lt("age", 25), "At #age#, the #posn# should have good years in him."], [gt("age", 30), "At #age#, the #posn# knows his way around a dressing room."]],
    t_quiet: ["A quiet week in the market. Nobody bought, nobody sold, and the agents went hungry.", "No business to report this week. The cheque books stayed shut.", "Not one transfer this week. Everybody seems to like what they have, or nobody can afford anything else."],
    /* ---- the numbers column ---- */
    n_gpm: ["#g# goals in #m# matches this week, #avg# a match.", "The week produced #g# goals from #m# matches. That is #avg# a time."],
    n_home: ["Home sides won #h# of #m#; visitors won #a#.", "#h# home wins, #d# draws, #a# away wins."],
    n_top: ["#p# leads the scorers with #n#.", "Top of the scorers' list: #p#, #n# goals."],
    n_best: ["Best mark of the week: #p# (#club#), #rt# against #O#."],
    n_big: ["Biggest win: #txt#."],
    n_xg: ["Unluckiest of the week: #L#, who created chances worth #xl# goals against #W# and still lost #sc#."],
    n_far: ["Longest-range goal: #p#, from #d# metres."],
    n_quick: ["Quickest goal: #p#, in the #mord# minute."],
    /* ---- team of the week ---- */
    w_head: ["The eleven of the week", "Our best eleven", "If we picked the team", "Eleven who earned it"],
    w_star: ["#p# is our player of the week. #ap# and an average mark of #rt# say why.", "Player of the week: #p#. #ap#, and #rt# out of ten on average.", "It had to be #p#: #ap#, average mark #rt#."],
    w_most: ["#club# supply #nw# of the eleven.", "#nw.cap# of the eleven come from #club#."],
    /* ---- the managers' column ---- */
    m_head: ["In the dugouts", "The view from the bench", "Managers' corner", "Who is sleeping well"],
    m_good: ["#mg# (#T#): #w# won, #dr# drawn, #lo# lost this week. Sleeping well.", "#mg# has #T# #pos.ordw# and took #pp# this week. No complaints there.", "A good week for #mg#: #pp# for #T#.", "#pp# out of #mx# for #mg# and #T#. The biscuits are on him."],
    m_bad: ["#mg# (#T#): #pp# from #plm#. It has been a long week.", "#mg# will be glad to turn the page. #T# took #pp# from #plm#.", "Not a week #mg# will want framed: #T# managed #pp#.", "#T# took #pp# from a possible #mx#, and #mg# knows it is not enough."],
    m_ok: ["#mg# (#T#): #pp# from #plm#. Steady, no more.", "#pp# for #mg# and #T#. Neither party nor panic.", "Middling, says the table, and #mg# would not argue: #pp# for #T#."],
    m_press: ["In the press room #mg# chose to {keep things calm|stay measured}.", "#mg# kept his voice down in front of the microphones."],
    m_praise: ["#mg# praised his players in front of the press.", "There was public praise for the squad from #mg#."],
    m_hit: ["#mg# did not hold back in the press room.", "#mg# said exactly what he thought to the press."],

    /* ---- letters: invented readers, true subjects ---- */
    l_bottom: ["Sir, I have followed #T# through thick and thin and I would like to ask when the thick is due. #pos.ordw.cap# is not a position, it is a cry for help.", "Sir, my son asked me why we support #T#. I have told him to ask his mother.", "Sir, would it be possible to print the table upside down? #T# would look much better.", "Sir, #T# have #pts# points. I have more than that on my driving licence."],
    l_top: ["Sir, everybody says it is early days. I say cut the picture of the table out now and frame it. #T# are top.", "Sir, #T# are first and I have never been so nervous. It was easier when we were rubbish.", "Sir, please stop writing nice things about #T#. You will only bring us bad luck."],
    l_derby: ["Sir, my neighbour supports #W#. Since the derby I have been looking for a new house.", "Sir, I lost a bet on the derby and must now ask you to print that #W# are the finest club in the land. I hope he is happy.", "Sir, #L# lost the derby and my brother-in-law has not stopped singing. Is there a law?"],
    l_xg: ["Sir, my nephew tells me #L# won on expected goals. I expected goals too. That was the trouble.", "Sir, you write that #L# had the better chances against #W#. I had a better chance of marrying a film star. It does not count.", "Sir, what is an expected goal? I expected several and #L# scored #lg#."],
    l_scorer: ["Sir, #p# has #n# goals. I have named the cat after him.", "Sir, if #p# scores again next week I shall run around the square in my pyjamas. Kindly send a photographer.", "Sir, #n# goals for #p#. In my day a man scored that many and then went back to work at the cannery."],
    l_feast: ["Sir, #tgw# goals in one match at #V#! My doctor has asked me to follow basketball instead.", "Sir, I left #V# ten minutes early to miss the traffic. Please do not tell me what I missed."],
    l_goalless: ["Sir, I paid good money to see #H# against #A#. Nil–nil. I enjoyed the pie.", "Sir, the best moment of #H# against #A# was a pigeon. I would like to nominate it for your team of the week."],
    l_red: ["Sir, #p# was sent off and quite right too. In my house we call that a tackle, but in my house we have no referee.", "Sir, about the red card for #p#: I have watched it many times and I am still furious, though I forget with whom."],
    l_price: ["Sir, #price# for #p#! For that money I would play myself, and I am seventy-one with a bad hip.", "Sir, #to# spent #price# on #p#. My wife asks whether they would like to buy a used car."],
    l_table: ["Sir, I have worked out that if everybody else loses every match, #T# can still win the league. I remain hopeful.", "Sir, #T# are #pos.ordw#. Not good enough to dream, not bad enough to panic. Please advise.", "Sir, can somebody explain to my husband that shouting at the wireless does not help #T#?"],
    l_paper: ["Sir, your marks out of ten are a disgrace. Nobody in my family has ever been given more than a six.", "Sir, I use your newspaper to wrap fish, and I must say the fish are better informed than most.", "Sir, more pictures, please. Fewer adjectives.", "Sir, I read your back page first and work forwards. I find it helps with the disappointment.", "Sir, my dog brings in the paper every Sunday. Last week he read it first and refused his breakfast."],
    l_keeper: ["Sir, #k# made #sv# saves. I made none, and I was asleep by the second half. We all do what we can.", "Sir, give #k# a statue. #sv# saves! He can have the spot where the fountain never worked."],
    l_long: ["Sir, #p# scored from #d# metres. I cannot see that far.", "Sir, a goal from #d# metres by #p#, and I had bent down to tie my shoe."],
    l_reply: ["(Thank you. Ed.)", "(We have passed this on. Ed.)", "(Duly noted. Ed.)", "(This correspondence is now closed. Ed.)", "(Our sympathies. Ed.)", "(We only print them. Ed.)"],
    /* ---- the match to watch ---- */
    p_head: ["The one to watch", "Circle this one", "Next stop", "Do not make plans"],
    p_watch: ["#H# are #ph.ordw#, #A# are #pa.ordw#, and they meet at #V# #wh#.", "#wh.cap#, #H# (#ph.ordw#) receive #A# (#pa.ordw#) at #V#.", "If you see only one match, make it #H# against #A#, #wh#: #ph.ordw# against #pa.ordw#."],
    p_derby: ["It is a derby, so ignore the table.", "It is a derby. The form book stays at home."],
    p_form: ["#T# have taken #pp# from their last #k#.", "#pp.cap# from #k# is what #T# bring with them.", "The recent form of #T# reads #pp# from #k#."],
    p_last: ["The last time they met it finished #sc#.", "Their last meeting ended #sc#."],
    /* captions */
    c_match: ["Lights on at #V#, where #W# won #sc#.", "#V#, scene of the week's biggest story.", "Where it happened: #V#.", "The stage was #V#. The points went to #W#."],
    c_draw: ["#V#, where neither side would give way.", "Lights on at #V# for a #sc# draw."],
    c_goal: ["How it was done: the move that ended with #p# scoring.", "The goal, drawn: #p# finishes the move.", "Pass by pass: the goal by #p#."],
    ear: ["Late scores inside", "All the marks", "Letters: page six", "Table: page four"]
  };
  FMFeat.Writer = Writer; FMFeat.lex = LEX; FMFeat.words = { num, cap, poss, ordw };
})();
