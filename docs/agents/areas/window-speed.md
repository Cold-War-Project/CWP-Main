# Window speed: how often an open window refreshes

Built 26 Dec 2026 after the companies list ([companies.md](companies.md), "The companies panel's speed"). Untested in game.

**What is slow.** A widget without `max_update_rate`, itself or on a parent, most likely asks for every text, picture and condition in it again on every frame, rows out of view included. That vanilla's files treat it so is certain (its own comments call two pop lists and the construction list "very expensive" and cap them); that the number means refreshes a second is inferred, and the companies test fits it. Vanilla caps the top bar, sidebar, construction strip (8 a second), outliner (10), map markers (8), the buildings window (10) and one tab of the country panel (8). It caps nearly nothing else.

**What we changed** (display only; saves, the AI and the simulation are untouched)

| File | Change | Reaches |
|---|---|---|
| `gui/block_windows.gui` | `max_update_rate = 10` on `content_container`, the scrolled content of `default_block_window` and `default_block_window_vbox` | Nearly every side window: country, states, diplomacy, military, war, market, journal, construction, power blocs, pops, goods, budget, company |
| `gui/politics_panel.gui` | the same on each of the four tabs | Politics (a full-screen window with its own content) |
| `gui/map_list_panel.gui` | the same on the scrolled lists | The lists beside the map: where to build, decrees, treaty partners, map mode lists |

Headers, tabs above the content and footers are not capped. A click is answered at most a tenth of a second later.

**Left alone.** `treaty_panel`, `sea_region_panel` and `political_movement_panel` replace the shared content with their own (one object each, small lists). Always on screen without a cap: the message feed (about 1,000 data calls written in the file for one message, most of them hidden variants), the alert button, war shields, lens bar. The feed's timer rings move, so a cap could make them jump; cap it only if the test with many messages shows a loss. Right-click menus and popups are open briefly.

**For new windows.** A window built on `default_block_window` is covered. Any other window needs its own `max_update_rate`: 8 to 10, or 1 for a map or a table nobody clicks. Lists of more than about 50 rows also want a `fixedgridbox` with `datamodel_reuse_widgets = yes`. The sprint windows (Cold War, Military Balance, space, intelligence, organizations, nuclear, nations) have their caps already; the Currency tab sits in the budget window and is covered.

**A launch must check.** Frame rates before and after; windows and tabs still fade in; scrolling is smooth and rows fill in; search boxes, tariff and tax buttons, sort buttons answer; the build list counts up on fast clicks; the government reform tab shows a moved party at once; tooltips; no new error.log lines from the three files.
