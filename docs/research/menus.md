# Menus: World League Football layout patterns, and how we use them

Sources read on 15 Dec 2026 with WebSearch and WebFetch:
- thisiswlf.com, the official site.
- worldleaguefootball.wiki: its home page, /guides/ and /beginner-guide/.
- The Steam page for app 5484940. A stored copy loaded.
- footballmanager.com, "FM26's Reimagined User Interface". This is the second reference.

YouTube pages and press reviews found nothing specific to WLF.

## What the public sources actually say about WLF
- **Home screen:** you can "arrange your home screen panel by panel" and switch between a light and a dark theme (thisiswlf.com, Steam, wiki beginner guide). The home is therefore a set of panels of different kinds, not one list.
- **Inbox:** in week one the inbox holds the board welcome, an assistant squad briefing, pending tasks and sponsor deals. You should "review board expectations, sponsor offers and flagged weak spots before spending transfer funds" (wiki beginner guide). So board, finances and tasks sit next to the inbox.
- **Tactics board:** you drag players into new positions and their roles adapt. Squad depth is checked on this board (Steam, wiki). This is why squad and formation pitch belong on the same screen.
- **Transfers:** scouting reports come with "low-knowledge scouting masks" (a rating range until the player is known well), a medical screen, and talks with clubs or agents, or delegation to a sporting director (Steam, wiki guides).
- **Notifications:** a single bell, plus a one-click phone panel for office visits and promises (wiki beginner guide).
- **X-Ray panel:** a four-tab analysis panel beside the 2D match (thisiswlf.com). This is the sub-tab-plus-side-panel pattern, applied to the match.

The public pages do not describe the top bar, the table styling or the search filters in detail. No screenshot text was available. For those parts we follow the shared conventions of WLF's genre and FM26's published UI notes:
- **Tiles open into cards:** "tiles are the component parts of every in-game screen" and "each tile opens up into a Card that carries more detail".
- **Message filters:** the inbox filters messages by All, New, Tasks and Unread.

## Patterns we adopted
1. **Top context bar.** One glass strip on every rail screen holds:
   - the club crest and name;
   - the competition, plus the league place once a game has been played;
   - today's date;
   - the next match (opponent crest, H/A, kick-off time), which you can click to open it;
   - the bank balance with the net per day.

   All of it comes from `econ()`, `standings()` and `S.matches`.
2. **Sub-tab strip.** Each screen's existing `.fmsub` becomes a flat strip with the page title on the left. The active tab has a 3px underline; there are no pills.
3. **Dense data tables** (`.mnt`):
   - 44px rows with zebra striping;
   - sticky uppercase headers that sort when clicked and carry `aria-sort`;
   - tabular figures;
   - inline bars for points in the league and for value in the market;
   - a gold left edge on your own club and the selected row.
4. **Right-side detail panel.** On every screen the right column shows the selected item:
   - **Squad:** the player you pick.
   - **Market:** the search result you pick.
   - **League:** the club you pick.
   - **Inbox:** the message you pick.
   - **Tactics:** the next opponent.
   - **Club:** the club profile.
   - **Home:** the finances and board panels.
5. **Home dashboard, asymmetric.** The panels are deliberately of different sizes:
   - a next-match hero across 7 columns;
   - a league snapshot of 8 rows around your place, tall and 5 columns wide;
   - fixtures and form as result-coloured cards;
   - "Waiting for you" tasks;
   - the inbox;
   - club news.

   Finances (with an income split bar) and Board (reputation, place, prize money, facilities) sit in the detail column.
6. **Squad with a pitch.** The table stays in the main column. The detail panel draws the saved eleven on a pitch, placed by each player's role. Tapping a player there fills the player card below it.
7. **Transfer search with filters.** Filters sit in a left column: who, position, age, minimum rating and maximum fee. The results table is in the middle and the player file on the right. A scouting mask shows ratings as a range until scouting is high enough. This is the existing fog rule, and sorting uses the lower bound so that it does not leak the true rating.

## Rules we kept
- The left rail is untouched.
- The material is the `--lq` glass (blur 28px, saturate 1.8, 0.14 hairlines).
- There are no emoji icons. The page title sits in the tab strip, and section headings have no eyebrow.
- Motion: the detail panel slides in with transform and opacity in 0.35s, and presses scale in 0.12s. Both are turned off under reduced motion.
- No number is invented. Every figure is read from `econ()`, `standings()`, `inboxItems()` or the dashboard model that `FMCt.dash` already builds.
