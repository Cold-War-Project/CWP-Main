# The property boom (`cwp_ab_`, `je_cwp_ab_boom`)

Untested in game. A rich country with cheap money sees its land prices rise. The boom is real money; every year the odds of a crash are printed. After a crash the temptation returns upside down: rolling the bad loans over is mild each year and dearer the longer it lasts.

**Opens** by script only (`cwp_ab_yearly`): independent, at peace, not in default, no command economy, GDP per capita 1.8 times the world average, 40 levels of `building_banks`, five years of GDP memory, and two of four conditions (scaled debt under 10%; investment pool at 12% of GDP; GDP up 40% in five years; `law_corporate_deregulation`). Then 25% a year. At most four AI countries at once; twenty years before it returns.

**Chapters** (`SIT = ab`): `boom`, `landing`, `bust` with phases `none`, `cleanup`, `convoy`, `fund`. A change of phase does not reset the chapter's months, so the phase has its own `cwp_ab_phase_months`. The boom's year is counted from the opening (`cwp_ab_year`), not from January.

| Number | Where |
|---|---|
| Knobs (marked TUNE) | top of `common/script_values/cwp_ab_values.txt` |
| Land price index, level 1 to 5 | `cwp_ab_index`, `cwp_ab_level`; level steps at 160, 220, 280, 340 |
| Crash and soft-landing tables | `cwp_ab_crash_chance`, `cwp_ab_soft_chance`; the same numbers are written out in `cwp_ab_row_1` to `_5` (loc): change both |
| Bad loans 1 to 8 | `cwp_ab_h`, the multiplier of the clean-up, convoy and Fund modifiers |

**The AI** presses none of the buttons. It rolls once a year: 12% to raise the rate at levels 1 and 2, 30% from level 3; 4% to leave the convoy. A Monte Carlo of the tables with the event weights gives soft 16, clean-up 44, lost decade 35, rescue 5 (percent; defaults left out, the Fund open in 15% of crashes by assumption). With 12% and 20% it gave soft 12 to 13.

**A war does not burst the boom** (the first countries that qualify fight far away and often); default and a yearly fall of GDP by 5% do. The entry still opens only at peace.

**Seams.** Two link commits, each revertible alone: `cwp_ab_easy_money` (written by `cwp_tq.8`, read in `cwp_ab_cond_1`) and `cwp_ab_burst` (60 months, written in `cwp_ab_start_bust`, read by the strongman and the party factions). ab.4 reads `cwp_tmpl_dp_opened` and `cwp_pf_opened` (own link commit).

**Launch checks.** Status line and its table of five rows (bold row, ticks for the conditions); the modifier tooltips grow with the level and the bad loans; the odds in the tooltip of Raise the Discount Rate; ab.4 with two and with three options.

**Console.** `cwp_ab.90` opens, `.91` level 4, `.92` burst with bad loans 3, `.93` convoy at month 119, `.99` writes the numbers to debug.log.
