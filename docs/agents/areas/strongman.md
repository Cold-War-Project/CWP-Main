# Strongman (`cwp_sm_`, `je_cwp_sm_strongman`)

**Untested in game.** A ruler without elections whose growth creates the people who will ask him to leave. One country entry, chapters `order`, `demand`, `opening` (chapter tools, `SIT = sm`).

**What opens it.** Yearly (`cwp_sm_yearly`), no tag and no date. `cwp_sm_fits`: independent, at least 1 million people, no franchise or a single-party state, not a monarchy, theocracy or communist state. The tracker counts years (`cwp_sm_years`) and keeps GDP per head at the start of the count (`cwp_sm_base`). The entry opens from the fourth year, at 20% growth since the start and 15% literacy, 35% a year. The count starts again when GDP per head falls below its start, or after ten years without the 20%: a poor state that drifts upward for decades is not a growth story. Not while `je_cwp_eur_transition` is open.

**AI places** (`cwp_sm_has_place`). States under 8 million people share eight places; larger ones never wait. Without this, small countries could fill every place before South Korea or Taiwan grew.

**Why these numbers.** Measured in four saves (1962 from one run; 1970, 1980 and 1991 from another): Taiwan has literacy 0.19, 0.20, 0.39, 0.61, no growth before 1980 and 3.4 times the output per head in 1991 against 1980, so it opens in the 1980s in such a run and earlier in any run in which it grows earlier. South Korea grows about 1.4 to 1.8 times a decade before 1980 and can open from the 1950s. Laos, Eritrea, Paraguay and Costa Rica do not grow and stay out.

**The bar.** The engine freezes a native bar's goal at activation, so the bar is a percentage: share of academics, clerks, engineers, machinists and shopkeepers divided by `cwp_sm_need`. The need is the share at the opening plus 8 points, at least 10, so growth is measured from where the country began; with modifiers it stays between 8 and 60. In the measured shares South Korea is at 71% in 1980 and full by 1991, Taiwan at 58% in 1991. `goal_add_value` is 100 minus the start value. The share is counted once a year (`cwp_sm_social`), because it loops over all pops.

**Knobs** (`common/script_values/cwp_sm_values.txt`, marked TUNE): need floor 10, rise 8, shock at 60% of the bar, opening growth 1.20 and literacy 0.15, big country 8 million, army base 5, army -8 for each broken promise. AI weights are in the events (sm.5, sm.6, sm.9 decide the endings).

**The army.** `cwp_sm_army` is the sum of eight values; 0 or more obeys, no roll. The tooltips print the same values the option triggers test. Add a term in three places: the value, its line in `cwp_sm_army_obeys_tt`, `cwp_sm_army_refuses_tt`, and in `cwp_sm_demand_explain_tt`.

**The election.** The engine leaves the government as it was after a vote. Three months after it, `cwp_sm_regime_leads` asks that the regime's group leads the government and that no group outside has more clout; otherwise the opposition has won.

**Broken promises** (`cwp_sm_broken`). 36 months in `opening` without the franchise is one. The first brings the petition back. From the second, an army that would refuse sends its officers (`cwp_sm.9`); at the third the regime falls. The -8 each keeps a player who lets every event time out from circling for ever.

**The general** (`cwp_sm.11` a) is kept in `cwp_sm_general_man`. If he dies or loses power within 24 months, chapter `order` goes on; `taken_over` needs him still in office.

**The anniversary** (`cwp_sm.7`) counts from the first shooting (`cwp_sm_since_shot`), 25% a year, at most once in three years.

**Titles** have date floors so that a program's name does not appear before the program. No date decides anything else.

The founder, the strongman and the capital never run in one country at the same time (`cwp_ls_opened`, `cwp_sm_opened`, `cwp_cm_opened` in the three candidate triggers; own link commit).

**Seams.** Read, never written: `cwp_tmpl_er_opened`, `cwp_tmpl_er_lifted`, `recently_lost_war`. Ends with `handed_on` when `je_cwp_eur_transition` opens. `cwp_coup_on_succeeded` gives `taken_over`. The entry does not pass to a victorious uprising: `cwp_sm_revolution_start` marks the uprising and `cwp_sm_civil_war_won` records `fell` on it. The patron (`cwp_sm_patron`) is a country of higher rank with a pact, or the leader of our power bloc. AI law wish: block in `cwp_je_ai_law_triggers.txt`. A property crash (`cwp_ab_burst`) is a shock (own link commit). Not linked yet: `cwp_corruption`. The African one-party entry and this one shut each other out (link commit).

**What stays after the ending.** `cwp_sm_shots`, `cwp_sm_city`, modifier `cwp_sm_blood` (until the trial, `cwp_sm.13`, five years after an elected ending), `cwp_sm_done`. No `cwp_sm_done` after `taken_over` (four new tracker years) and `ran_dry` (10 years).

**Launch checks.** Bar shows x/100; status tooltips open on hover and fit; army tooltip has eight rows and the total matches the option offered; a ruler seated by effect survives a reshuffle; the AI passes the franchise within 36 months; the investigating general is ruler at the next monthly pulse (otherwise his rule is dropped at once); the old ruler is gone from the country after `cwp_sm.9` c; no log lines when the bar's variable is removed at the end.

**Console.** `event cwp_sm.90` opens; `.91` demand with 4 signs (patron next month, square in two); `.92` a shooting; `.93` opening with franchise; `.94` dinner conditions; `.99` numbers to debug.log.
