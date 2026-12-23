# The second half of the game, 1991 to 2046

Design draft: Jack, 23 December 2026 ("just build it, keep it on a separate branch, and I'll tell you what goes in and out"). One commit per part, so each part can be left out. **Nothing here has run in game.** Key prefix `cwp_sh_`, namespaces `cwp_sh_*`.

Rules for every part: no tags, dates or named people in triggers (dates never decide anything); yearly readings cached in variables; no weekly loops and no loops over pops; works without the power bloc and foreign investment content; every ending records itself with `cwp_record_ending`.

## 1. The handover

**Camps are dissolved when the Cold War ends.** `cwp_cw_update_camps` runs only from `je_cwp_cold_war`, so after an ending the last camps used to stay frozen, and about 75 files read them. `cwp_cw_dissolve_camps` (`common/scripted_effects/cwp_cold_war_effects.txt`) now runs last in every ending, after the victory modifiers, which read `cwp_cw_west`. It clears the camp variables and leaders and closes the losing side's military treaty (`cwp_wp_dissolved` / `cwp_nato_dissolved`, read by a new outcome in each treaty's entry). `cwp_cw_has_ended` is the trigger to read.

Readers changed: the three aid pacts end (`requirement_to_maintain`); the non-aligned leader template no longer opens; an open Helsinki conference lapses instead of breaking down. The other readers treat a country with no camp as non-aligned, which is right: coup sponsors back anyone, proxy war decisions close, AI camp motives switch off.

**The Balance of Power** (`je_cwp_sh_world_order`): a page and a map mode, no buttons and no ending. It opens when the Cold War is over or a great power has `economic_globalization`. Once a year `cwp_sh_update_world_order` gives each country a weight: its own economy, its subjects' and half its bloc members'. Unipolar: nobody else above half of the first. Multipolar: the third is at half or more. Bipolar: otherwise. A change must be read three years running, then event `cwp_sh_world.1` reports it to major powers and above. The mood line reads rivalries and wars among the three, and the share of world output in open economies (under 60% = closed blocs).

Other parts read `cwp_sh_pole_1..3`, `cwp_sh_share_2/3` and `cwp_sh_is_leading_power`.

Checked offline on nine observer runs before the build (project files, `sprint-designs/1991-2046/sim/board.py`): 5 bipolar, 3 multipolar and 1 unipolar in 1991.

To check in game: force both endings from a save, then look for frozen camps, the pacts, the two treaties; the map mode and page on screen; whether the page opens on an old save.
