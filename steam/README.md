# Steam build

The desktop app is the same game as the website, read from its own files. `main.js` is the window, `preload.js` is the full list of what the page may ask for, `steamlink.js` is the only file that talks to Steam, `stage.mjs` copies the game in and refuses to build if something must not ship.

```
cd steam && npm i && node node_modules/electron/install.js
npm start                 # play it
npm run pack:win          # dist/win-unpacked   (also pack:mac, pack:linux)
npm run release           # the checks for a store build
xvfb-run -a python3 ../tests/steam_test.py     # APP=<packaged program> tests a packaged build
```

## Must be settled before the store page
| What | Why | Who |
|---|---|---|
| A name | "Football Manager" is a registered trade mark of Sports Interactive, and "Football Manager Live" was their game. Set `productName` in package.json. | Tiago |
| Steamworks account, fee, app number | $100 per game, identity and tax forms, 30 days between paying and release, store page public for two weeks. Put the number in `steam_appid.txt` and in `upload/app_build.vdf`. | Tiago |
| The mod | Not in the build, and `stage.mjs` stops if a mod file gets in. Players add it: Options > Mods, or Steam Workshop. Ugandali's permission covers his own work for the friends' league. It cannot cover players' faces and names, or club crests, which are not his to give. Do not show it on the store page. | Tiago |
| Room for players | Five worlds of 100 clubs is 500 managers. A public launch needs worlds that open by themselves, and a Supabase plan and load test to match. | open |
| The game is online only: say so clearly on the store page | It needs the league server and an internet connection. Players must know before they buy. | Tiago |
| Mac signing | Needs an Apple Developer account; sign and notarise on the Mac. | Tiago |
| Player accounts and chat | Public chat needs report, mute and block, terms and a privacy notice, and a way to delete an account. | open |

## Content survey: AI section (draft, check it against what was really used)
Pre-generated: room, office and stadium pictures were made with an image model and chosen by hand; code was written with the help of an AI assistant. Nothing is generated while the game runs.

## Achievements
Names to create in Steamworks (sent by `js/desk.js` from the club's milestones): FIRST_WIN, THREE_WINS, FIVE_WINS, CLEAN_SHEET, THREE_CLEAN_SHEETS, CHAMPIONS, PROMOTED, CUP_WINNERS, CUP_SEMI, RECORD_SIGNING, FIRST_DEAL, ACADEMY_3, ACADEMY_5, ACADEMY_GRADUATE, WONDERKID_DEBUT, WONDERKID_GOAL, WONDERKID_TEN, WONDERKID_BREAKTHROUGH.

## Rules number
`build.json` "rules" is compared with the live website when the game starts and every 15 minutes. An older copy stops and asks for the update, so a Steam player can never replay the league by different rules. Raise it with every engine or economy change; `tests/rules_test.mjs` fails when the engine changed and the number was not looked at. Upload to Steam first, then push the website.

## Not tried yet
A real Windows PC, a Mac, a Steam Deck, a real controller, the Steam overlay, achievements and Workshop downloads: all need the app number or the hardware.
