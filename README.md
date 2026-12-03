# Football manager — web app

A static web app: `index.html` is the whole game, `config.js` holds the online settings.

## Run it locally
    npx serve .        (or: python3 -m http.server 8080)

## Put it on Vercel
1. Sign in at vercel.com and install the CLI: `npm i -g vercel`
2. In this folder run `vercel` (preview) and then `vercel --prod`.
   Or push the folder to a GitHub repository and import it in Vercel; no build step, output directory is the root.

## Turn on real online play
Without a server the game runs in demo mode: a league works only between tabs of the same browser.
Already done: `config.js` points at the football-manager-live Supabase project and the table exists. To use another project:
1. Create a Supabase project.
2. Open its SQL editor and run `supabase/schema.sql`.
3. Copy the project URL and publishable key into `config.js`, then redeploy.

## How online play works
- A league is an append-only list of events (join, pick club, team sheet, match, input, result) stored in one table.
- A match is a seed plus the managers' inputs. Every browser replays the same deterministic engine against a shared
  kick-off time, so both managers and any spectators see the same match. Inputs land 5 game seconds ahead; a late
  input makes that browser replay the match from the seed.
- League rounds kick off at 19:00 Lisbon time, one round a day. A club whose manager sent no team sheet is run by
  the assistant. Matches nobody watched are simulated by the first browser that notices.

## Known limits of this phase
- No accounts: identity is a random id kept in the browser, and anyone with the league code can join.
- Results are reported by browsers and cross-checked by hash, not yet re-simulated on a server.
- Squad changes made in single-player careers do not carry into a league; each league has its own generated world.
