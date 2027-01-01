# Window speed: how often an open window refreshes

Built 26 Dec 2026 after the companies list ([companies.md](companies.md), "The companies panel's speed"). First frame rates 26 Dec 2026, below.

**What is slow.** A widget without `max_update_rate`, itself or on a parent, most likely asks for every text, picture and condition in it again on every frame, rows out of view included. That vanilla's files treat it so is certain (its own comments call two pop lists and the construction list "very expensive" and cap them); that the number means refreshes a second is inferred, and the companies test fits it. Vanilla caps the top bar, sidebar, construction strip (8 a second), outliner (10), map markers (8), the full-screen building registry (10; not the Buildings side window, which has no limit in vanilla) and one tab of the country panel (8). Beyond those it caps scattered pieces (parts of the army and journal entry windows, 8; the condensed build rows, 32), which now sit under our cap; which number wins there is unknown.

**What we changed** (display only; saves, the AI and the simulation are untouched)

| File | Change | Reaches |
|---|---|---|
| `gui/block_windows.gui` | `max_update_rate = 10` on `content_container`, the scrolled content of `default_block_window` and `default_block_window_vbox` | Nearly every side window: country, states, diplomacy, military, war, market, journal, construction, power blocs, pops, goods, budget, company |
| `gui/politics_panel.gui` | the same on each of the four tabs | Politics (a full-screen window with its own content) |
| `gui/map_list_panel.gui` | the same on the scrolled lists | The lists beside the map: where to build, decrees, treaty partners, map mode lists |

Headers, footers and whatever a window keeps above its scrolled content are not capped. That part is large in two windows: the market (imports and exports, charts: about 100 data calls) and the single army or fleet window (about 270). A click is answered at most a tenth of a second later.

**First test** (Forge, 26 Dec 2026, a 2002 save, paused, paper map, one reading per window, so under about 10 is noise). Frames a second before and after: no window 86, 88; politics overview 61, 117, government 135, 151, laws 120, 150; Buildings side window 36, 52; armies 50, 69; one army 51, 62; all countries 60, 70. State buildings, build list, market trade, world market, diplomacy overview, a country's treaties and all companies: 2 to 5 more each, not distinguishable from noise. Own market goods read 100 before and 67 after; the 100 is the odd one (more than with no window, read right after a load), to be repeated. Side windows now sit at 52 to 70, so what is left is probably mostly drawing, which this limit does not touch.

**Second test** (same day, after build only; no window 83 to 85). Own market goods 71 right after a load and 72 after other windows, so the order of reading does not explain the old 100; the same readings on the build before are queued. Journal 72, power blocs 76, pops 76, construction 79, budget 80, a movement 76, changing a law 112, treaty draft 70: none is slow enough to need a limit of its own. Five fast clicks in the build list queue five levels; a party move, a tax level and a tariff show within 0.25 seconds. No error lines from the three files. Not seen yet: the glows of a diplomatic play.

**Left alone.** `treaty_panel`, `sea_region_panel` and `political_movement_panel` replace the shared content with their own. The movement window can open long pop lists (already a fixed grid), so it is the first to cap if the test shows a loss. Three full-screen windows have no cap either: changing a law, the technology tree and the treaty draft. Always on screen without a cap: the message feed (about 1,000 data calls written in the file for one message, most of them hidden variants), the alert button, war shields, lens bar. The feed's timer rings move, so a cap could make them jump; cap it only if the test with many messages shows a loss. Right-click menus and popups are open briefly.

**For new windows.** A window built on `default_block_window` is covered. Any other window needs its own `max_update_rate`: 8 to 10, or 1 for a map or a table nobody clicks. Lists of more than about 50 rows also want a `fixedgridbox` with `datamodel_reuse_widgets = yes`. The sprint windows (Cold War, Military Balance, space, intelligence, organizations, nuclear, nations) have their caps already; the Currency tab sits in the budget window and is covered.

**A launch must check.** Frame rates before and after; windows and tabs still fade in; scrolling is smooth and rows fill in; search boxes, tariff and tax buttons, sort buttons answer; the build list counts up on fast clicks; the government reform tab shows a moved party at once; the diplomatic play window's glows and phase changes still move smoothly; tooltips; no new error.log lines from the three files.
