# Launch checklist

Status: done = in branch agent/harden; open = needs Tiago or the lead.

## Checklist
| Item | Status |
|---|---|
| Full suite passes twice in a row (`bash tests/run_all.sh \| grep -E "passed\|^FAIL"`) | 24 of 25 suites pass; asset3d_test fails its 3D render step in the sandbox (cdnjs blocked), failed before these changes too; second consecutive run was still going |
| Tests no longer point at /home/claude/fm; stale private-league suites moved to tests/retired/ | done |
| Fixed sleeps race-proofed: tests/_settle.py waits for running CSS transitions after every `wait_for_timeout`; fair and medical use condition waits | done |
| First run: Play, name, create club in about 4 taps (3.5 s on a mock backend; the live time is the Supabase round trips) | done |
| Skippable glass guide: create a club, then Office, Tactics, Play hints (launch.js, stored in `fml-onb`; test browsers skip it unless `?onb=1`) | done |
| No TODO, lorem, console.log or debug text in the UI | done (grep clean) |
| Global error and unhandledrejection note (never a blank screen), offline note, Retry button when the league server is unreachable | done (launch.js) |
| echarts deferred, Google Fonts non-blocking, three.js already lazy (dynamic import), room images `decoding=async` | done |
| Long cache on art/, fonts/, stadium/, vendor files; page and scripts revalidate | done in `Caddyfile`, verify after first deploy (see below) |
| Phone 390px: Home, Squad, Market, Club show no horizontal overflow; assistant coach card is a short strip above the controls | done, match view checked by CSS only |
| Domain | open: only web-production-1de31b56.up.railway.app exists; add a custom domain in Railway > web > Settings > Networking, then CNAME it |
| Supabase backups | open: confirm plan has daily backups, and take the manual export below before launch day |

## Hosting
Railway service `web`, builder Railpack, static site (`Staticfile`, root `.`), deployed from `main`. `Caddyfile` in the repo root replaces Railpack's default; it keeps the default's `/health`, gzip and no `.git`/`.env` serving, and adds `Cache-Control`: 30 days on art, fonts, stadium, echarts and icons, `no-cache` on index.html, config.js, launch.js and the manifest. Check after deploy: `curl -sI https://<domain>/art/room-office.webp | grep -i cache-control`. If the deploy fails or serves 404, the Caddy `root` is the likely cause: delete the Caddyfile and the site falls back to the default (no long cache). Art is not content-hashed, so replacing an image can show the old one for up to 30 days; rename the file when you replace it.

First load: index.html is 2.2 MB raw, about 0.7 MB gzipped (it holds the match engine source and every screen). Blocking scripts: config.js, launch.js (tiny), the inline modules. echarts (1 MB) is deferred. three.js loads from jsdelivr only when a 3D screen opens. Splitting index.html further is the next big win but touches the whole file, so it was left alone.

## Environment variables
None. The game reads `config.js` (Supabase URL and publishable key, safe to ship). Railway service has no variables. Anything secret (Supabase service key, Stripe) must never go in config.js.

## Supabase: backing up `fml_events`
The table is the whole game (event-sourced), so losing it loses every league. Rows are append-only (`supabase/guard.sql` revokes update/delete/truncate from the public keys).
1. Dashboard > Database > Backups: daily backups are on for Pro plans; on Free, there are none, so rely on the export below.
2. Manual export, any time: Dashboard > SQL editor, `select * from public.fml_events order by id` > Download CSV. Or from a shell with the database URL: `psql "$DATABASE_URL" -c "\copy (select * from public.fml_events order by id) to 'fml_events_$(date +%F).csv' csv header"`.
3. Restore: create the table from `supabase/schema.sql`, apply `supabase/guard.sql`, then `\copy public.fml_events from 'file.csv' csv header`. Keep the original `id` values; they are the replay order.
4. Suggested rhythm: export before launch, then weekly (a scheduled task can run step 2).

## Known limits
- One 2.2 MB file; first load on a slow phone connection takes several seconds. Gzip makes it about 0.7 MB.
- Each world holds 100 clubs; five worlds. Events are replayed on every device, so very long seasons get slower to open (load_test is retired; measure before the second season).
- The Supabase free tier pauses an idle project after a week and limits realtime connections; upgrade before inviting more than a few dozen players.
- Rate guard (`guard.sql`): 25 events per manager and 300 per world within 10 seconds are rejected ("slow down" or "league busy").
- Libraries load from jsdelivr (supabase-js, three.js) and Google Fonts; if they are blocked, matches in 3D and online play are unavailable (the game now shows the retry note).
- Tests tests/retired/: private league suites, sync (needs a production export), mod, account. account_test needs porting to the Play flow.
