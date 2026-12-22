/* press-bank.js: what the reporters ask and what you can say back. Data only, all of it written for this game; every name and outlet is invented.
   Q(id, reporters, when(x), weight, questions, answers)
     x        the facts of the day, collected in js/press.js from the league as it stands; nothing here is made up about the match
     answers  "tone|who hears it|what you say"; tone c = measured, p = backs the players, r = goes for the referee or the league (weekly: calm, bold, fiery)
              hears: p players, b board, f fans, r the league office, each with + or -; the words in [brackets] are what the papers print */
(() => {
  "use strict";
  const B = [], Q = (id, who, when, w, q, a) => B.push({ id, who: who.split(" "), when, w, q, a: a.map(s => { const [t, h, x] = s.split("|"); return { t, h: h ? h.split(" ") : [], x }; }) });
  const any = () => true, M = f => x => x.match && f(x);

  /* ---- after a win ---- */
  Q("win1", "gaz rad loc", M(x => x.res === "w"), 3, ["{gfW} on the board and three points. Where was this one won?", "You beat {opp} {score}. When did you know it was yours?"],
    ["c|b+ r+|In the hour before kick-off, mostly. [We did our jobs and went home.]", "p|p+ f+|On the pitch, by them. [I would not swap one of these players today.]", "r|f+ r-|Despite the officials, since you ask. [We had to beat fourteen men to get it.]"]);
  Q("win2", "tab", M(x => x.res === "w" && x.margin >= 3), 5, ["{score}. Did you feel sorry for them at any point?", "That was a beating. Did you tell your lot to ease off?"],
    ["c|b+ r+|No, and I would not insult {opp} by saying yes. [Every goal counts in this table.]", "p|p+ f+|I told them to keep going. [This team does not do mercy.]", "r|f+ r-|It should have been more. [We were denied two clear penalties at three up.]"]);
  Q("win3", "tac", M(x => x.res === "w" && x.margin === 1), 4, ["You protected a one-goal lead for a long time. Was the line meant to drop that deep, or did it just happen?", "One goal in it at the end. Control, or crossed fingers?"],
    ["c|b+ r+|A bit of both, and I will show them which was which. [We sat too deep and got away with it.]", "p|p+ f+|They read it better than I did. [They solved that one without me.]", "r|f+ r-|We sat deep because every tackle was a free kick. [You cannot press when the whistle never stops.]"]);
  Q("win4", "loc", M(x => x.res === "w" && x.home), 3, ["I walked in past the old boys at the gate and they were singing. What does a home win do for {town}?", "The ground was bouncing tonight. Could you hear it from the bench?"],
    ["c|b+ f+|It buys everybody a nicer Monday. [That is all we owe them: a nicer Monday.]", "p|p+ f+|The players heard every word. [They ran the last ten minutes on that noise.]", "r|f+ r-|I heard it best when the free kicks went the other way. [The whole ground saw it. One man did not.]"]);
  Q("win5", "rad for", M(x => x.res === "w" && !x.home), 3, ["Three points on the road. What did you say on the bus?", "Away wins are supposed to be hard. You made {opp} look like hosts with manners."],
    ["c|b+ r+|I said eat something and sleep. [Nobody wins anything on a bus.]", "p|p+ f+|I did not need to say much. [This group travels like a grown-up team.]", "r|f+ r-|I said never expect a decision away from home. [You win these games twice: once for you, once for the referee.]"]);
  Q("win6", "tab gaz", M(x => x.res === "w" && x.wins >= 3), 5, ["{wins} wins in a row. Am I allowed to write the word title?", "That is {wins} on the spin. When do you start dreaming?"],
    ["c|b+ r+|You can write what you like, I only read the fixtures. [Three weeks ago you had us in crisis.]", "p|p+ f+|They have earned the right to be asked. [Let them dream. I will do the worrying.]", "r|f+ r-|Write it and watch the appointments change. [When we win, the hard referees arrive.]"]);
  Q("win7", "gaz", M(x => x.res === "w" && x.skid >= 1), 4, ["You needed that after the last one. How heavy was the week?", "Relief or satisfaction?"],
    ["c|b+ r+|Relief, and I am not too proud to say it. [One win fixes a mood, not a season.]", "p|p+ f+|They carried it, I only carried the bags. [They answered on the pitch. That is the only place.]", "r|f+ r-|Heavy, because the last one was taken from us. [We needed a win and a fair whistle. We got one of them.]"]);
  Q("win8", "tac for", M(x => x.res === "w" && x.cs), 4, ["A clean sheet. {keeper} had a quiet night by his standards. Is that the part you will frame?", "Nothing conceded. Is this the defence you drew on the board in summer?"],
    ["c|b+ r+|Clean sheets pay the wages. [One goal should always be enough.]", "p|p+ f+|Look at the way they threw themselves at things. [They defend like it is their own front door.]", "r|f+ r-|And that includes a penalty shout nobody believed. [We kept them out. Then we kept the referee out.]"]);

  /* ---- after a defeat ---- */
  Q("los1", "gaz rad", M(x => x.res === "l"), 3, ["{score}. What went wrong?", "You lost to {opp}. Give me the honest version."],
    ["c|b+ r+|We were second to too many balls. [We got what we deserved, and it was nothing.]", "p|p+ f+|They left everything out there. [Blame me. Do not touch the players.]", "r|f+ r-|You watched the same game I did. [One man decided that match and he was not a player.]"]);
  Q("los2", "tab", M(x => x.res === "l" && x.margin >= 3), 6, ["{ga} conceded. Did anyone defend tonight, or was it a day off?", "That was a hiding. Whose fault is it, and please do not say everyone's."],
    ["c|b- r+|Mine, then. Write that down. [I picked them. It is on me.]", "p|p+ b-|You want a name and you will not get one. [I do not throw players to you lot.]", "r|f+ r-|Ask the man who gave the first goal. [It was a foul. The rest was a collapse. In that order.]"]);
  Q("los3", "tac", M(x => x.res === "l" && x.margin === 1), 4, ["You lost by one. Was it the plan or the details?", "Tight game, wrong side of it. What would you change if we rewound ninety minutes?"],
    ["c|b+ r+|Our set-piece marking and my second change. [I got one decision wrong and it cost us.]", "p|p+ f+|Not the effort and not the plan. [Play that game ten times and we lose it twice.]", "r|f+ r-|I would change the man with the whistle. [We lost by one goal and three decisions.]"]);
  Q("los4", "loc", M(x => x.res === "l" && x.home), 4, ["People stayed to the end tonight. What do you say to them?", "They still clapped the team off. That is {town} for you. What do they get back?"],
    ["c|b+ f+|I say thank you, and sorry. [They were better than us tonight.]", "p|p+ f+|I say these players are hurting as much as they are. [Nobody in that dressing room is hiding.]", "r|f+ r-|I say you were not imagining it. [The whole ground saw that foul.]"]);
  Q("los5", "tab rad", M(x => x.res === "l" && x.skid >= 2), 6, ["That is {skid} defeats in a row. Is your job safe?", "{skid} straight defeats. Have you had the phone call yet?"],
    ["c|b+ r+|The chairman has my number, he knows I answer. [I am not packing. I am working.]", "p|p+ f+|Ask the players whose side they are on. [Nobody has downed tools here. Nobody.]", "r|f+ r-|Give me one afternoon without a scandal and ask me again. [Somebody owes this club six points.]"]);
  Q("los6", "for gaz", M(x => x.res === "l" && x.gf === 0), 4, ["No goals. Where do they come from?", "You could have played until midnight without scoring. Is that fair?"],
    ["c|b+ r+|From patience, and from standing in better places. [We had the ball and no idea what it was for.]", "p|p+ f+|From the same people as before. [Strikers do not forget. They wait.]", "r|f+ r-|From the penalty spot, in a normal world. [Two shouts, no whistle, no goals. Do the maths.]"]);
  Q("los7", "tac", M(x => x.res === "l" && x.pos && x.pos <= 4), 3, ["You are still {posOrd}. Is defeat to {opp} a warning, or weather?", "One loss, still {posOrd}. How seriously do you take it?"],
    ["c|b+ r+|Very. [Good teams lose. Good teams do not lose twice.]", "p|p+ f+|Weather. [I have seen this team. I am not worried for a second.]", "r|f+ r-|As seriously as the league takes its referees. [We are high in the table in spite of them.]"]);

  /* ---- after a draw ---- */
  Q("dra1", "gaz rad for", M(x => x.res === "d"), 3, ["{score}. A point won or two dropped?", "A draw with {opp}. How does it taste?"],
    ["c|b+ r+|Ask me in May. [A point is a point.]", "p|p+ f+|Won, with the legs they had left. [They refused to lose. I like that in people.]", "r|f+ r-|Two dropped, and I know who dropped them. [We got a point. The referee kept the other two.]"]);
  Q("dra2", "tab", M(x => x.res === "d" && x.gf === 0), 5, ["Nil-nil. Do you apologise to anyone who paid?", "I had a coffee at half-time and missed nothing. Entertaining enough for you?"],
    ["c|b+ r+|I enjoyed the shape of it, but I know I am alone. [It was not pretty. It was a point.]", "p|p+ f+|I will never apologise for a clean sheet. [My defenders enjoyed it very much.]", "r|f+ r-|There was a goal in it, you just were not allowed to see it. [We scored. Somebody rubbed it out.]"]);
  Q("dra3", "tac", M(x => x.res === "d" && x.goalsN >= 4), 5, ["{score}. Wonderful for me, terrible for the notebook. Who switched the structure off?", "{goals} goals and no winner. Is that chaos or ambition?"],
    ["c|b+ r+|Chaos. Good television, bad football. [I would have paid not to watch our defending.]", "p|p+ f+|Ambition. [I would rather draw like that than win asleep.]", "r|f+ r-|You cannot keep a structure when half their goals are offside. [Two of those goals should not exist.]"]);
  Q("dra4", "loc rad", M(x => x.res === "d"), 2, ["The dressing room door was shut for a while after. Can I ask what was said?", "Your players looked angry coming off. Good angry or bad angry?"],
    ["c|p- b+|You can ask. [What is said in there stays in there.]", "p|p+ f+|Good angry. [They think they should win every match. So do I.]", "r|f+ r-|The kind you get from being talked down to all evening. [The referee spoke to my captain like a schoolboy.]"]);

  /* ---- people in the match ---- */
  Q("sco1", "gaz rad", M(x => x.scorer && x.res !== "l"), 4, ["{scorer} scored again. Is he the first name on the sheet now?", "A word on {scorer}?"],
    ["c|b+ r+|He knows what I want from him, and it is the running. [The goal is a bonus.]", "p|p+ f+|I have run out of words for him. [Put him on a stamp.]", "r|f+ r-|He scores and still walks off with stud marks. [{scorer} gets kicked and gets told to get up.]"]);
  Q("sco2", "tab", M(x => x.hat), 9, ["{hat} takes the ball home. How much is he worth this morning, and how much by tonight?", "A hat-trick. Which clubs called first?"],
    ["c|b+ r+|He is worth more to me than to them. [The ball is his. The boy is ours.]", "p|p+ f+|There is no number. [Tell them to save the phone call.]", "r|f+ r-|Three goals and he had one more taken off him. [It should have been four. Ask the linesman.]"]);
  Q("sco3", "loc", M(x => x.scorer && x.res === "l"), 4, ["{scorer} got one at least. Small comfort?", "Your goal was a good one. Does {scorer} leave with his head up?"],
    ["c|b+ r+|He would swap it for a point, and so would I. [Nobody celebrates a goal in a defeat.]", "p|p+ f+|He should. [If they all had his appetite I would sleep at night.]", "r|f+ r-|He should have had two. [The second one was good. I have seen it six times.]"]);
  Q("bst1", "tac", M(x => x.best), 3, ["{best} was the best player on the pitch for me. What does he see that others do not?", "I counted how often {best} was free between their lines. How do you coach that?"],
    ["c|b+ r+|He looks before the ball comes. [You can teach it. He just learnt it faster.]", "p|p+ f+|You do not coach it. You get out of the way. [He plays the game in slow motion.]", "r|f+ r-|He sees the tackle coming, because nobody else will. [One of these days they will break him.]"]);
  Q("ast1", "tac loc", M(x => x.maker), 2, ["{maker} made a goal with a pass I had to watch twice. Does he get enough credit?", "Everybody will write about the finish. Can we talk about {maker}?"],
    ["c|b+ r+|He gets it from the people who matter. [The pass is always better than the goal.]", "p|p+ f+|Please do. [I would pay to watch him, and I am paid to watch him.]", "r|f+ r-|He could make three a game if they stopped pulling his shirt. [He needs a new shirt after every match.]"]);
  Q("low1", "tab", M(x => x.low && x.res === "l"), 4, ["{low} had a shocker. Will he be dropped?", "Be straight with me about {low}. Was that good enough?"],
    ["c|p- b+|He knows, and he heard it from me before he hears it from you. [Nobody is guaranteed a shirt here.]", "p|p+ f+|He will play again and he will be good again. [I judge players over a year, not an evening.]", "r|f+ r-|Any player looks bad when the game is stopped every minute. [Judge him in a match that is allowed to breathe.]"]);
  Q("red1", "tab gaz rad", M(x => x.red), 8, ["{red} is sent off. Stupid or unlucky?", "Red card for {red}. Was it one?"],
    ["c|p- b+ r+|It was one. [He let ten men do his running.]", "p|p+ f+|He went for the ball, because he cares. [I want eleven of him.]", "r|f+ r-|It was never a red. [The referee wanted to be on the front page. Give him my regards.]"]);
  Q("ban1", "gaz tac", x => x.banned, 4, ["{banned} is suspended. Who plays there?", "No {banned} for the next one. How big is that hole?"],
    ["c|b+ r+|Somebody who has waited for it. [One man's card is another man's chance.]", "p|p+ f+|We will miss him and we will manage. [There are no passengers in this squad.]", "r|f+ r-|He misses a match for a card I still do not understand. [They hand out bans like flyers.]"]);

  /* ---- form and the table ---- */
  Q("tab1", "gaz for", x => x.pos === 1 && x.played >= 2, 6, ["You are top. Does the view change anything?", "First place. Is it a good place to be, or a target on your back?"],
    ["c|b+ r+|I looked, it is only a list. [Nobody hands out medals for being top early.]", "p|p+ f+|Let them enjoy it. [They got here. I just drew the map.]", "r|f+ r-|You notice who gets the difficult referees. [First in the table, last in the queue for a penalty.]"]);
  Q("tab2", "tab rad", x => x.n && x.pos > x.n - 3 && x.played >= 3, 7, ["{posOrd} of {n}. Are you in a relegation fight?", "The table says {posOrd}. What do you say?"],
    ["c|b+ r+|I say the table can read. [We are where our results put us.]", "p|p+ f+|I say come and watch them train. [This squad is too good to go down. I will say it once.]", "r|f+ r-|I say add up the decisions and print that table. [There is a second table. We are mid-way up that one.]"]);
  Q("tab3", "tac gaz", x => x.pos > 1 && x.pos <= 4 && x.played >= 3, 4, ["{posOrd}, {gap} off {leader}. Can they be caught?", "Only {gap} behind {leader}. Do you look at their results first?"],
    ["c|b+ r+|I look at ours. The rest is gossip. [We chase points, not clubs.]", "p|p+ f+|By us? Yes. [I would not want us in my mirror.]", "r|f+ r-|If the same rules apply to them. [We lose points in the box. They win theirs there.]"]);
  Q("tab4", "rad loc", x => x.pos && x.pos > 4 && x.pos <= x.n - 3 && x.played >= 3, 3, ["{posOrd}. Is mid-table a place or a feeling?", "You are {posOrd} with {pts} points. Would you have taken that at the start?"],
    ["c|b+ r+|I would have bargained. [Mid-table is a corridor. We are walking through it.]", "p|p+ f+|No, and neither would they. [This team has not shown you its good side yet.]", "r|f+ r-|I would have taken a fair start. [Three points went missing. We filled in the form.]"]);
  Q("frm1", "tac", x => x.unb >= 4, 5, ["{unb} without defeat. What is the common thread?", "Unbeaten in {unb}. What have you stopped doing wrong?"],
    ["c|b+ r+|We stopped giving the ball away in our own half. [Boring answer, good habit.]", "p|p+ f+|They trust each other's mistakes. [You can see who covers for whom. All of them, for all of them.]", "r|f+ r-|We have learnt to win in spite of the appointments. [Unbeaten, and not thanks to anyone in black.]"]);
  Q("frm2", "gaz tab", x => x.winless >= 4, 6, ["{winless} without a win. What are you telling yourself at three in the morning?", "No win in {winless}. How do you break it?"],
    ["c|b+ r+|That the work is right and the finishing is late. [You break it on the training pitch, not in here.]", "p|p+ f+|With the same people. [I will not change the people. I trust the people.]", "r|f+ r-|With an honest referee, for a start. [Give us one normal afternoon.]"]);
  Q("frm3", "for", x => x.played === 1, 4, ["First match gone. What have you learnt about this league?", "One game in. Is it what you expected?"],
    ["c|b+ r+|That everyone runs. [Ask me again after ten.]", "p|p+ f+|I learnt something about my own team. [They do not know how good they can be. I do.]", "r|f+ r-|That the whistle here has a mind of its own. [Welcome to the league. Bring a lawyer.]"]);
  Q("gls1", "tac", x => x.played >= 3 && x.gfAvg < 1, 4, ["{gfT} goals in {played} matches. Is it the service or the strikers?", "You create, you do not finish. The numbers say it, do you?"],
    ["c|b+ r+|I say it louder than the numbers. [We need to be uglier in front of goal.]", "p|p+ f+|It will come in a flood. [I have seen them in training. Buy a coat.]", "r|f+ r-|Count the goals that were taken away and call me back. [We are second in disallowed goals. Proudly.]"]);
  Q("gls2", "tac tab", x => x.played >= 3 && x.gaAvg >= 2, 5, ["{gaT} goals conceded in {played}. Do you work on defending?", "Opponents average two against you. Where does it start?"],
    ["c|b+ r+|Every day, and it starts with the ball at our own feet. [We defend like we have somewhere else to be. That ends now.]", "p|p+ f+|Not with the back four. [I will not hang four men for eleven men's mistakes.]", "r|f+ r-|With soft free kicks thirty metres out. [Half of them began with a whistle, not a pass.]"]);

  /* ---- what comes next ---- */
  Q("nxt1", "gaz loc", x => x.next, 3, ["{nextOpp} next. What do you know about them?", "It is {nextOpp} {nextAt}. Are you ready for that?"],
    ["c|b+ r+|Enough to be polite about them. [We respect them until the whistle.]", "p|p+ f+|I know they have to deal with us too. [Let them lose sleep for a change.]", "r|f+ r-|I would like to know who the referee is first. [Tell me the referee and I will tell you the chances.]"]);
  Q("nxt2", "tab", x => x.next && x.nextPos && x.pos && x.nextPos < x.pos, 4, ["{nextOpp} are above you. Scared?", "On paper {nextOpp} beat you. Do you own any other paper?"],
    ["c|b+ r+|I am old enough to be careful and that is different. [They are the better team in the table. Not on the day.]", "p|p+ f+|Of what? [I have eleven lads who cannot wait.]", "r|f+ r-|Only of what happens in the last ten minutes. [Big clubs get big minutes at the end.]"]);
  Q("nxt3", "tac", x => x.next && x.nextPos && x.pos && x.nextPos > x.pos, 3, ["{nextOpp} will sit deep and wait. Do you have the patience for it?", "You are favourites against {nextOpp}. Does that change the plan?"],
    ["c|b+ r+|It changes the crowd. The plan is the plan. [Favourites is a word for people who bet.]", "p|p+ f+|We have the players to open anyone. [If they park a bus, we have the keys.]", "r|f+ r-|They will kick us for an hour and nobody will count. [Somebody should count the fouls.]"]);
  Q("nxt4", "rad for", x => x.nextSoon, 3, ["You play again very soon. Will you rotate?", "Not much rest before {nextOpp}. Who looks tired?"],
    ["c|b+ r+|The physio has a longer list than me. [Legs decide. I only sign it.]", "p|p+ f+|Nobody has put their hand up. [Try taking one of them off. I dare you.]", "r|f+ r-|Whoever drew this calendar has never run for a bus. [The fixture list is a joke with no ending.]"]);

  /* ---- injuries ---- */
  Q("inj1", "gaz rad loc", x => x.inj, 5, ["{inj} is out. How long?", "What is the news on {inj}?"],
    ["c|b+ r+|About {injDays}, and we will not gamble with him. [He comes back when he can sprint, not when I am nervous.]", "p|p+ f+|About {injDays}, and he is already asking to train. [I had to take the boots off him.]", "r|f+ r-|{injDays}, for a challenge that earned a telling-off. [My player gets the crutches. The other one gets a chat.]"]);
  Q("inj2", "tac tab", x => x.injN >= 3, 7, ["{injN} players injured. Bad luck or bad training?", "The treatment room is fuller than the bench. Who answers for that?"],
    ["c|b+ r+|I do, and we are checking the loads. [That many is a pattern. I do not ignore patterns.]", "p|p+ f+|Whoever is left. [Eleven will walk out, and eleven will be enough.]", "r|f+ r-|Look at the tackles we take and then look at the cards. [Protect the players or stop pretending to.]"]);

  /* ---- the kids ---- */
  Q("kid1", "loc for", x => x.kid, 4, ["{kid} is {kidAge}. How do you keep his feet on the ground?", "Everyone in {town} is talking about {kid}. How good can he be?"],
    ["c|b+ p+|By making him collect the cones. [He is a boy with a gift and homework.]", "p|p+ f+|As good as he wants. [In five years you will say you were in the room.]", "r|f+ r-|Good enough for grown men to kick him. [He is {kidAge}. Referees should remember that.]"]);
  Q("kid2", "tab", x => x.kid && x.kidOvr >= 65, 4, ["{kidAge} years old. I hear big clubs send people to watch {kid}. Will you sell?", "Name your price for {kid}. I will not tell anyone."],
    ["c|b+ r+|You would tell everyone, it is your job. [He is not in the shop window.]", "p|p+ f+|There is a statue in him, and it will stand here. [They can watch. It is free.]", "r|f+ b-|Tell them to come through the front door. [I know who is ringing his mother. I have the names.]"]);
  Q("kid3", "tac", x => x.kid && x.kidGoal, 6, ["{kid} scored at {kidAge}. What did you see in training that made you pick him?", "You trusted a {kidAge}-year-old and he scored. Nerve or logic?"],
    ["c|b+ r+|Logic. He was the best one that week. [I do not pick birth certificates.]", "p|p+ f+|His nerve, not mine. [He asked for the ball in the first minute. That told me.]", "r|f+ r-|He got no favours out there. [They tried to frighten a child. He scored.]"]);
  Q("kid4", "loc", x => x.academy, 3, ["The academy is growing. Will we see more local lads?", "What do you say to a kid from {town} who wants to wear that shirt?"],
    ["c|b+ f+|I say be on time and be brave. [The door is open. It is not wide, but it is open.]", "p|p+ f+|I say we are waiting for you. [The best signing this club can make lives down the road.]", "r|f+ r-|I say learn to fall quietly, nobody will help you up. [Our kids get less protection than the corner flags.]"]);

  /* ---- transfers and money ---- */
  Q("tra1", "tab", x => x.bid, 6, ["{bidBy} want {bid}. Is he going?", "I have {bid} on his way to {bidBy}. Confirm or deny?"],
    ["c|b+ r+|I confirm that {bidBy} have a telephone. [Every player has a price. That is not the same as a sale.]", "p|p+ f+|Deny. [He is staying. Print it in the big letters.]", "r|f+ r-|Ask how they knew his number. [There are rules about this. Somebody might read them.]"]);
  Q("tra2", "gaz rad", x => x.signing, 5, ["{signing} is in the building. What does he bring?", "Why {signing}?"],
    ["c|b+ r+|Something we did not have. [He was the first name on a short list.]", "p|p+ f+|Trouble, for everybody else. [Wait until you see him with these lads.]", "r|f+ r-|Speed, and I hope he brought shin pads. [He will find out how defenders are treated here.]"]);
  Q("tra3", "tab gaz", x => x.signing && x.signFee >= 5e6, 6, ["{signFeeS} for {signing}. That is a lot of money for one pair of legs.", "You spent {signFeeS} on {signing}. Does he have to be a star by Sunday?"],
    ["c|b+ r+|The price is my problem, the football is his. [He did not write the cheque.]", "p|p+ f+|In a year you will call it a robbery. [Cheap. I will remind you I said it.]", "r|f+ b-|Funny, nobody asked about the money when others spent it. [The big clubs spend and it is ambition. We spend and it is a scandal.]"]);
  Q("tra4", "loc rad", x => x.sold, 5, ["{sold} has gone. The fans liked him. Why now?", "How do you explain selling {sold}?"],
    ["c|b+ f-|He wanted it and the club needed it. [You cannot keep a man with a photograph.]", "p|p+ f+|I thanked him, and then I looked at who is left. [I still have the squad I want.]", "r|f+ b-|I explain it the way it was explained to me, quickly. [There were things said in that room. I was not one of them.]"]);
  Q("tra5", "tab rad", any, 2, ["Is there business to be done this week?", "My phone says you are after a striker. Is my phone right?"],
    ["c|b+ r+|Your phone is always after something. [If there is news you will hear it from the club.]", "p|p+ f+|I have strikers. [I look at my bench and I like it.]", "r|f+ r-|I am after eleven men and one fair decision. [You cannot buy a penalty. I have asked.]"]);
  Q("bnk1", "gaz tac", x => x.bank != null && x.bank < 5e5, 6, ["The accounts say {bankS} in the bank. How worried are you?", "{bankS} left. Can this club afford you?"],
    ["c|b+ r+|I count players, others count coins, and we talk every day. [We will not spend what we do not have.]", "p|p+ f+|Money runs out. Running does not. [These players would turn up for the bus fare.]", "r|f+ r-|Less worried than I would be without the fines. [The league takes our money and calls it discipline.]"]);
  Q("bnk2", "tab", x => x.bank > 2e7, 5, ["You are sitting on {bankS}. What are you waiting for, Christmas?", "{bankS} in the bank and no star signing. Are you saving for a rainy day?"],
    ["c|b+ f-|It is raining in most of this league. [Money is only stupid when you hurry it.]", "p|p+ f+|I am waiting for somebody better than what I have. [Show me one and I will buy him tonight.]", "r|f+ r-|I am keeping some for the fines. [With this lot of referees you need a budget line.]"]);
  Q("con1", "gaz tab", x => x.contract, 5, ["{contract}'s contract runs out in {contractH}. Is he staying?", "The clock is running on {contract}. Have you spoken?"],
    ["c|b+ r+|We have spoken, and we will speak again. [He knows where the pen is.]", "p|p+ f+|He belongs here. [I would sign it for him if they let me.]", "r|f+ b-|I hear others have been speaking to him as well. [Some clubs smell ink from three towns away.]"]);

  /* ---- cup, crowd, club ---- */
  Q("cup1", "for rad", M(x => x.cup && x.res === "w"), 7, ["Through in the cup. Do you want this one badly?", "Cup nights. Is there anything better?"],
    ["c|b+ r+|One round at a time, and yes. [You win a cup by forgetting it is a cup.]", "p|p+ f+|Look at them. [Tell these boys it does not matter. Go on.]", "r|f+ r-|A cup night with a cup referee. [We had to win it twice.]"]);
  Q("cup2", "for tab", M(x => x.cup && x.res === "l"), 7, ["Out of the cup. How long does that sting?", "No cup run this year. Will the fans forgive it?"],
    ["c|b+ r+|Until the next kick-off, and a bit after. [We are out because they were better for an hour.]", "p|p+ f+|They gave the fans a night. [They went out standing up.]", "r|f+ r-|Ask the officials, they knocked us out. [You need luck in a cup. Or a referee.]"]);
  Q("fri1", "rad for", M(x => x.friendly), 6, ["Only a friendly. Learn anything?", "A run-out against {opp}. Was it worth the laundry?"],
    ["c|b+ r+|Two things, and I am keeping both. [Nobody remembers a friendly. I do.]", "p|p+ f+|That they do not know how to play a friendly. [They would tackle their grandmothers.]", "r|f+ r-|That even friendlies have unfriendly referees. [He should have brought his cards to a real match.]"]);
  Q("fan1", "loc", any, 2, ["Your people have followed you all over the country. One message for them?", "I get letters, you know. They ask if you know what this club means. Do you?"],
    ["c|b+ f+|Tell them I read the names on the wall when I arrive. [I know whose club this is. It is not mine.]", "p|p+ f+|Tell them the players do. [They wear it like it is theirs. Because it is.]", "r|f+ r-|Tell them to keep shouting, somebody has to. [If the league will not listen to us, it can listen to them.]"]);
  Q("fan2", "loc rad", M(x => x.att), 3, ["{att} people in the ground. Did it feel like that?", "A crowd of {att}. Does it move a ball?"],
    ["c|b+ f+|It moved mine. [You can hang your coat on that noise.]", "p|p+ f+|Ask the lads who found a sprint at the end. [That sprint belonged to the stand behind the goal.]", "r|f+ r-|It did not move the linesman. [All those witnesses and no verdict.]"]);
  Q("sty1", "tac", any, 2, ["Describe your football to someone who has never seen it.", "If I freeze any second of your matches, what should I see?"],
    ["c|b+ r+|Eleven people who know where the other ten are. [It should look simple. That is the hard part.]", "p|p+ f+|Courage, and somebody asking for the ball. [I want players who want it when it hurts.]", "r|f+ r-|One of ours on the floor and nobody whistling. [Freeze it there and send it to the league.]"]);
  Q("sty2", "tac for", any, 1, ["Which match, any match, would you show a young coach?", "Who did you steal from as a coach? Everybody steals."],
    ["c|b+ r+|From everyone who beat me. [Defeats are cheaper than courses.]", "p|p+ f+|From players. [My best ideas came from people who thought I was not listening.]", "r|f+ r-|From lawyers, lately. [You need to know the rule book better than the men who carry it.]"]);
  Q("per1", "tab rad", any, 2, ["You look tired. Is the job getting to you?", "When did you last have a day off?"],
    ["c|b+ r+|This is my face, I have had it for years. [I sleep fine. I dream in formations.]", "p|p+ f+|I will rest when they do. [You do not get tired of a group like this.]", "r|f+ r-|I sleep badly after certain refereeing. [Send the league my regards and my alarm clock.]"]);
  Q("per2", "tab", any, 2, ["People say you are difficult. Are you?", "Three words to describe yourself. Go."],
    ["c|b+ r+|Early, stubborn, polite. [Two out of three on match days.]", "p|p+ f+|Ask the players, and stand back. [I am difficult for everybody who is not on my bench.]", "r|f+ r-|Fined, fined, and right. [I would rather be right and poorer.]"]);
  Q("brd1", "gaz", any, 2, ["How is your relationship with the board?", "Do you and the chairman agree on what success is?"],
    ["c|b+ r+|We talk before we spend, which is rarer than you think. [We agree on Mondays. The rest is negotiation.]", "p|p+ b-|He pays them and I defend them. [I stand with the dressing room. He knows that.]", "r|f+ b-|We agree the league should answer its letters. [We have written four times. The post must be slow.]"]);
  Q("cap1", "loc gaz", x => x.captain, 2, ["What sort of example is {captain} in there?", "I saw {captain} the last one off the pitch. Is that normal?"],
    ["c|b+ r+|Quiet, on time, every day. [You do not need a loud captain. You need a present one.]", "p|p+ f+|That is him. [If I went to war I would want him driving.]", "r|f+ r-|He was asking the referee a question and is still waiting. [A captain is allowed to ask. In theory.]"]);
  Q("ovr1", "for", x => x.foreign, 2, ["For our viewers at home, who do not know {club}: who are you?", "We came a long way for this. Tell us why {club} is worth the flight."],
    ["c|b+ f+|A football club, with a good canteen. [Come for the football, stay for the soup.]", "p|p+ f+|A group that nobody has worked out yet. [Learn their names now. It will save you time.]", "r|f+ r-|The club that has to score twice for one goal. [Bring your own replay machine.]"]);

  /* ---- they remember ---- */
  Q("mem1", "tab gaz tac for rad loc", x => x.mem && x.mem.fined, 9, ["Last time you told us: “{memq}” The league fined you. Any regrets?", "You sat there and said “{memq}”. Do you still think so?"],
    ["c|b+ r+|I regret the bill. [I said it. I paid for it. Next question.]", "p|p+ f+|I regret that it took attention from the players. [Write about them this time.]", "r|f+ r-|Not one word. [Put the same quote in again. It still fits.]"]);
  Q("mem2", "tab gaz tac rad", x => x.mem && x.mem.t === "p" && x.res === "l", 9, ["Last time it was “{memq}”. After {score}, do you still say it?", "“{memq}” That was you, last time. Want it back?"],
    ["c|b+ r+|I would say it more quietly tonight. [I was not wrong. I was early.]", "p|p+ f+|Word for word. [I do not change my mind about people after one defeat.]", "r|f+ r-|Yes, and the only one who let us down wore black. [I stand by my players. Who stands by the referee?]"]);
  Q("mem3", "gaz loc rad", x => x.mem && x.mem.t === "p" && x.res !== "l", 7, ["You said “{memq}”. It looks as if you had a point.", "“{memq}” I wrote it down and I underlined it. More?"],
    ["c|b+ r+|Underline it in pencil. [Football hears you when you are pleased with yourself.]", "p|p+ f+|Now write it in ink. [I told you. I will keep telling you.]", "r|f+ r-|They did it again, and again with no help. [I am running out of ways to say it politely.]"]);
  Q("mem4", "tab", x => x.mem && x.mem.t === "c", 6, ["Last time you gave me “{memq}”, and my editor gave me page nineteen. Anything stronger today?", "You are a hard man to quote. Last time I got “{memq}”. Try harder?"],
    ["c|b+ r+|I like page nineteen. It is quiet there. [I will not raise my voice to sell your paper.]", "p|p+ f+|Put my players on page one. [They are the story. I am the furniture.]", "r|f+ r-|Fine, get your pen. [The refereeing in this league is not good enough. Page one, please.]"]);
  Q("mem5", "loc", x => x.mood >= 3, 5, ["You have always been straight with us. So, straight: are we going to be all right?", "Between us, and the forty microphones: are you happy here?"],
    ["c|b+ f+|We are going to be fine, slowly. [Good things here have always taken a while.]", "p|p+ f+|More than all right. [I would not be anywhere else, with anybody else.]", "r|f+ r-|If they let us play, yes. [Leave us alone for a month and watch.]"]);
  Q("mem6", "tab gaz for", x => x.mood <= -3, 6, ["I will ask it quickly, because you do not like me. Is this team good enough?", "You did not enjoy my last piece. Fair enough. Was any of it untrue?"],
    ["c|b+ r+|The spelling was fine. [You do your job, I do mine. Let us both get better.]", "p|p+ f+|The part about my players. [Say what you like about me. Leave them out of it.]", "r|f+ r-|You believed the referee's version. [One of us watched the match.]"]);
  Q("mem7", "tac rad", x => x.nPress >= 3, 3, ["I have sat through {nPress} of these with you. Do you prepare what you say?", "You are getting good at this. Do you enjoy the room?"],
    ["c|b+ r+|I prepare what I will not say. [The best answers never leave the car.]", "p|p+ f+|I enjoy talking about them. [Ask me about any player. Any of them. I have all night.]", "r|f+ r-|I prepare a budget for it. [Honesty costs fifteen thousand a sentence here.]"]);

  /* the people who ask. mood: -5 hates you, 5 is on your side; likes: what they warm to, per tone */
  const PEOPLE = {
    tab: { name: "Berto Malafaia", outlet: "O Estoiro", kind: "tabloid", flag: "O ESTOIRO", color: "#d3201b", ink: "#fff", rest: "chin_m", ask: "rec_m", seat: [0, 3], look: { skin: "#b98463", hair: "#241a14", suit: "#d9c8b4" }, likes: { c: -1, p: 0, r: 2 }, start: -1, hall: "Loud, quick, needs a headline by eight" },
    loc: { name: "Alzira Pinho", outlet: "{town} Courier", kind: "local", flag: "{TOWN} COURIER", color: "#ece6d6", ink: "#1b1d22", rest: "write_f", ask: "raise_f", seat: [0, 6], look: { f: 1, skin: "#d9a98a", hair: "#b9b2a6", tint: "#5c2f33" }, likes: { c: 1, p: 2, r: 0 }, start: 3, hall: "Has a season ticket and a soft spot" },
    tac: { name: "Iris Valdemar", outlet: "Meio-Espaço", kind: "tactics", flag: "MEIO ESPAÇO", color: "#e9b213", ink: "#15171c", rest: "type_m", ask: "look_f", seat: [1, 7], look: { f: 1, skin: "#c98f6c", hair: "#17120f", tint: "#33505a" }, likes: { c: 2, p: 0, r: -2 }, start: 0, hall: "Counts passes for a living" },
    for: { name: "Anders Holmqvist", outlet: "Vestkanal 8", kind: "tv", flag: "VEST 8", color: "#104c86", ink: "#fff", rest: "fold_m", ask: "raise_m", seat: [1, 2], look: { skin: "#e2b89c", hair: "#c9c4b8", tint: "#4a4d53" }, likes: { c: 1, p: 1, r: 0 }, start: 0, hall: "Flew in, wants the big picture" },
    gaz: { name: "Teresa Vilhena", outlet: "Gazeta Desportiva", kind: "daily", flag: "GAZETA", color: "#1c6b45", ink: "#fff", rest: "look_f", ask: "raise_f", seat: [2, 4], look: { f: 1, skin: "#d2a07e", hair: "#3a2418", tint: "#2b3550" }, likes: { c: 1, p: 1, r: -1 }, start: 0, hall: "National daily, fair and hard to charm" },
    rad: { name: "Celso Quintã", outlet: "Rádio Três Toques", kind: "radio", flag: "TRÊS TOQUES", color: "#8a3a12", ink: "#fff", rest: "phone_m", ask: "phone_m", seat: [0, 5], look: { skin: "#8a5a3e", hair: "#15100d", tint: "#8a6a48" }, likes: { c: 0, p: 1, r: 1 }, start: 1, hall: "Live on air, hates silence" } };
  // what they do while you answer
  const REACT = { tab: { c: ["Malafaia stops writing.", "Malafaia looks at the clock."], p: ["Malafaia writes half of it down."], r: ["Malafaia has his headline.", "Malafaia is already on the phone."] }, loc: { c: ["Pinho nods."], p: ["Pinho smiles at her notebook."], r: ["Pinho winces, and writes it down."] }, tac: { c: ["Valdemar types every word."], p: ["Valdemar waits for the second half of the answer."], r: ["Valdemar closes one tab."] }, for: { c: ["Holmqvist thanks you in two languages."], p: ["Holmqvist gives his cameraman a thumbs up."], r: ["Holmqvist asks his neighbour to translate."] }, gaz: { c: ["Vilhena moves on to the next line."], p: ["Vilhena underlines a name."], r: ["Vilhena raises an eyebrow and writes the time."] }, rad: { c: ["Quintã fills the pause himself."], p: ["Quintã holds the phone a little higher."], r: ["Quintã lets it run live."] } };
  const TONE = { c: { m: "calm", w: "calm", l: "Measured" }, p: { m: "praise", w: "bold", l: "Backs the players" }, r: { m: "referee", w: "fiery", l: "Goes for the referee" } };
  // the last word: three ways to leave the room, one for each tone the league knows
  const LAST = { m: { c: ["That is all from me. [We work, we improve, we go again.]", "Thank you all. [Judge us in May.]"], p: ["One last thing and you can quote it. [I am proud of every one of them.]", "Leave me out of it tonight. [This is about the players.]"], r: ["I will say it once and pay for it. [The referee decided too much tonight.]", "You can send me the bill. [The officials were not good enough.]"] },
    w: { c: ["No drama from me. [We keep our heads and we keep working.]"], p: ["Write this down. [Nobody will enjoy playing us.]"], r: ["One more, and nobody interrupt me. [Anyone who doubts this team can come and say it here.]"] } };
  const API = { B, PEOPLE, REACT, TONE, LAST }; if (typeof window !== "undefined") window.PressBank = API; if (typeof module !== "undefined") module.exports = API;
})();
