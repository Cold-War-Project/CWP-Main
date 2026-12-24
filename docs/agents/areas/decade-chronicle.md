# Decade chronicle (`cwp_chron_`)

A page every ten years for each human player, "The World in the 1950s": what changed and why. It only reports: no gameplay effect, nothing for the AI or observers to do.

## Files

- `common/on_actions/cwp_chron_on_actions.txt`: game start, the yearly and monthly pulse, and the hooks that write down what happened.
- `common/scripted_effects/cwp_chron_effects.txt`: causes, snapshot, writing, keeping and reading pages. The variable names are listed at its top.
- `common/script_values/cwp_chron_values.txt`: output per head, unemployment.
- `common/customizable_localization/cwp_chron_custom_loc.txt`, `localization/english/cwp/chron/`: the text.
- `common/decisions/cwp_chron_decisions.txt`: "Look through the Chronicle".
- `events/cwp_chron_events.txt`: `cwp_chron.1` the page; debug events below.

## When

The first yearly pulse on or after 1 January 1950, 1960, ... 2040. This is a date on purpose: the page is a report on the calendar and decides nothing. A page opens by itself once per decade.

**Only with a human player.** The yearly pulse lists the human players (global list `cwp_chron_players`); if there is none, `cwp_chron_init` is not set and every hook and the monthly part stop at that one check, and `cwp_chron_report` does nothing. A game that a player takes over from an observer run, or a save from before this feature, starts its chronicle at the next 1 January and gets its first page at the end of the decade that day falls in; nothing older is told.

**Running cost.** Yearly: one pass over all countries for the players and one for everything else (camps, sovereignty, the bomb), and two short ones for the bloc champions while the Cold War is open. Monthly: about 120 cheap checks on globals and no pass over countries (`running_cost.py cwp_chron`: under 0.01M of 29M statements a year). Once per decade the page itself; after a won revolution one pass that puts the new country's name in the old one's place.

## How a page is kept

`cwp_chron_compile` writes the page into globals `cwp_chron_w_<field>`, then files them as `cwp_chron_p<N>_<field>` (N: 1 = the 1940s ... 10 = the 2030s); a player's own lines go to country variables `cwp_chron_o<N>_<field>`. To show page N, `cwp_chron_load` copies it to country variables `cwp_chron_v_<field>` of the player who looks, and the text reads only those. So players in one game can look at different pages. A story is told once, so `cwp_chron_show_<JE>__<END>` simply holds the number of its page. At most 10 pages of 26 fields, and 14 of the player's own. A new field goes into every list between "Keeping and reading pages" and `cwp_chron_file_page`, and, if it names a country, into `cwp_chron_repoint_page`.

A country that is no longer on the map is not loaded, and the text falls back to a sentence without its name ("The country it overtook has since fallen", "A great power defaulted on its debts."). A country shows its present name on old pages. A player who held another country then reads "The chronicle has no record of our country in this decade."

**Past pages.** The decision (players only, once there is a page) opens the newest page; the page's options lead one decade back or on. After a won revolution `cwp_chron_repoint` puts the new government's country in place of the old one on every page, in the reported stories and in what other countries remember of it. A player's own lines are handed over at the start of the revolution, and once more if a page is written while it is fought (`cwp_chron_brief_rebels`), so both sides have them.

All open pages share the `cwp_chron_v_*` variables of the player: if an old page is left open when the new one arrives, the first window changes to the new page as well. No cheap fix; close one page before opening another.

## What is on the page

1. Largest economy, and if it changed, why. The two camp leaders, only on a page with fewer than two stories.
2. How many independent countries changed camp since the start of the decade (net), naming up to two by GDP with the cause (one on a full page); new independent states (nothing is said if there are none), up to two names, how many by war, and who had ruled most of them (left out on a page with two or three stories).
3. Up to three stories that ended since the last page, some with a cause.
4. Flavor text, the player's own country: its biggest story of the decade, a record it holds, and whether its people live better or worse, and why.

Length, from the loc with one-word country names: median 76 words, 99% of random combinations under 107, longest found 122. **Not seen on screen.**

The end of an occupation (Japan, Austria, the German and Korean states, Eastern Europe) is not decolonization: such a country is not counted among the new states, its occupier not among their rulers, and its own paragraph says "The occupation of our country ended, and we became sovereign." Former colonies under military administration that the decolonization layer tracks (Libya, Somalia: `cwp_qualifies_as_colony`) do count as new states.

## Causes

Rule: a cause is a recorded game fact. If none is known, the page says nothing. "After" is order in time, not proof.

| What | Causes, first match wins | Recorded |
|---|---|---|
| Largest economy (`topwhy`) | the old leader is gone, a subject, had a civil war, defaulted, lost a war, lost a fifth of its people; else both growth figures | `cwp_chron_d_*` hooks; GDP and population at the decade's start |
| Regime change (to or from communism) | revolution, coup, lost war, election within 13 months before, while the country was still on its old side | `cwp_chron_ev_*`: timed, the value is the side at that moment |
| To or from the West | joined or left the leader's power bloc, closer ties with the West's leader, cooler ties with either leader, cordial with both | compared with last year's look (`cwp_chron_in_west_bloc`, `_near_west`, `_near_east`); the leader is stored with the cause (`cwp_chron_side_who`) |
| New states | by war: it fought its overlord (`cwp_fought_overlord`) or began as a secession | `cwp_chron_how`, `cwp_chron_lord` |
| Better or worse life | famine, lost war, civil war, default, jobs, output per head | hooks, and figures at the decade's start |
| Stories | table in `cwp_chron_watch_stories` (hyperinflation, Berlin blockade, naval mutiny ...) | within a month of the ending |

Camp changes are noticed once a year (`cwp_chron_watch_side`, on 1 January and so also right before a page). If the West's leader is another country than a year ago, whole blocs change sides without doing anything: then no cause that rests on ties is given. The page tells the change since the start of the decade; the cause is that of the last move, and it is left out if that move started from another side (`cwp_chron_side_from`). A country that changes and changes back within one year is not noticed. Coups come from the coup system's `cwp_coup_on_succeeded` hook only. Lost and won wars count only if a war goal was enforced, and never civil wars; an enemy that has left the map is not named, but the war is told (`cwp_chron_d_won`, `cwp_chron_d_lost`).

## The player's own story

One story, the first that applies (codes in `cwp_chron_write_own_story`): independence, the end of an occupation, revolution, coup, civil war survived, war lost or won, default, change of camp (unless the second paragraph already names this country), three or more places up or down in GDP, plain growth. Records: the highest standard of living in the world, else the largest economy of its continent (by capital, among independent countries; not said of the world's largest economy). A record held on two pages in a row is worded "still", and left out on a full page.

## Stories

No edit to the outcome ledger. One shared edit: the Round Table outcome of `je_cwp_indonesian_revolution` (`common/journal_entries/cwp_decolonization.txt`) recorded no ending, so it now calls `cwp_record_ending_global_first` for `independence`. Entries recorded with `cwp_record_ending_global_first` (Indonesia, Indochina, Algeria) keep only the first conclusion of a run, so a later ending of a reopened entry is never reported. An ending is "new" when `cwp_end_<JE>__<END>` exists and `cwp_chron_told_<JE>__<END>` does not. At each page all new endings are marked told, so a story left off a full page does not return. A story that ends, reopens and ends the same way again (unions aside, most entries end once) is told only once.

Priority: endings with a target ceiling (`hi` in `outcome-targets.tsv`) under 20 come first and say "Unexpectedly"; then the rest. Within each group: Cold War, China, German question, two Germanies, India, Israel, Indochina, Algeria, Japan, France's constitution, Portuguese Africa, Indonesia, Congo, Kenya, Gold Coast, the four unions, Saar, Newfoundland, royal question, end of the colonial empires.

Sentences: the `cwp_chron_s_<JE>__<END>` keys, one for every visible `runs` ending, in the past tense. With a cause `<n>` the key is `..._w<n>`, which repeats the plain sentence. A new such ending needs a `cwp_chron_take` line, a custom-loc branch and a sentence; a new journal entry also needs its `GetCustom` call in `cwp_chron.1.d`.

## Interface: stories from other features

**World story**, any scope:

    cwp_chron_report = { KEY = my_story WHO = this RANK = 2 }

**Own story**, in the country's scope; shown only if a player holds the country at the end of the decade:

    cwp_chron_report_own = { KEY = my_story WHO = scope:other RANK = 2 }

- All three parameters are needed. `WHO` is a country (`this`, `scope:x`, `c:TAG`) that exists; pass `this` if the text names nobody. No spaces inside a value.
- `RANK` 3: changes the world / the government fell; 2: a major event; 1: worth a line if there is room. One reported world story per page: highest rank, first come among equals. Rank 2 and 3 go before the likely journal entry endings, rank 1 after them. An own story replaces the country's own if its rank is the same or higher (independence, revolution and coup are 3; wars, default and a change of camp 2; economy 1).
- Text, in this feature's files. World story: two `text` blocks in the custom localization `cwp_chron_reported`, first with the trigger `var:cwp_chron_v_report ?= flag:my_story has_variable = cwp_chron_v_report_who` and the key `cwp_chron_r_my_story`, then with the first condition alone and the key `cwp_chron_r_my_story_x`: the same fact without a name, for a page whose country has left the map. Own story: a block in `cwp_chron_own_reported` (triggers `var:cwp_chron_v_own_story ?= 20 var:cwp_chron_v_own_key ?= flag:my_story`) and the key `cwp_chron_o_my_story`; with a second block in the same way if the text names `WHO`. At most 12 words, past tense, a full stop and a space at the end; own stories say "we". The country: `[ROOT.GetCountry.MakeScope.Var('cwp_chron_v_report_who').GetCountry.GetNameNoFlag]`, for own stories `cwp_chron_v_own_who`.
- **A `KEY` without a text block still takes one of the three story places and shows nothing.** Add the text in the same commit as the call.
- Call it from a `hidden_effect` or an on_action, once, where the thing happens; never from a pulse that looks for it.
- Report a fact when it happens, in the feature's own effect. It cannot be taken back.
- Built in, as examples: `great_revolution`, `great_defeat` (WHO = the victor), `great_default`, `bomb` (world and own).

**The last page.** From a player's country scope, for example in the `immediate` of `cwp_sh_world.4`:

    cwp_chron_count_century = yes

Then `[ROOT.GetCountry.GetCustom('cwp_chron_century')]` is the story of the century in one sentence (the end of the Cold War, else the weightiest ending of the run, unlikely ones first), and `[ROOT.GetCountry.GetCustom('cwp_chron_century_economy')]` says which country had the largest economy at the end of more than half of the decades (nothing before the first page, if no country did, or if it is no longer on the map). `cwp_chron_open_last = yes` opens the archive, in a `hidden_effect` of an option; ask for `has_global_variable = cwp_chron_last` first.

### Ready to link

Not added: each needs its feature on the same branch. A link commit adds the call, the text blocks (above) and the sentences.

**A famous coup** (a great or major power). In `cwp_chron_on_coup`, `common/on_actions/cwp_chron_on_actions.txt`, at the end of the `effect`; the country's own story is already there (code 5):

    if = {
    	limit = { country_rank >= rank_value:major_power }
    	cwp_chron_report = { KEY = coup WHO = this RANK = 2 }
    }

     cwp_chron_r_coup: "A coup overthrew the government of [ROOT.GetCountry.MakeScope.Var('cwp_chron_v_report_who').GetCountry.GetNameNoFlag]. "
     cwp_chron_r_coup_x: "A coup overthrew the government of a major power. "

**A leadership struggle** (`feat/coup-variants`). In `common/scripted_effects/cwp_party_coup_effects.txt`, inside the `hidden_effect` of `cwp_party_coup_leader_falls`:

    cwp_chron_report_own = { KEY = leader_removed WHO = this RANK = 2 }
    if = {
    	limit = { country_rank >= rank_value:great_power }
    	cwp_chron_report = { KEY = leader_removed WHO = this RANK = 2 }
    }

and at the end of `cwp_party_coup_leader_prevails`:

    hidden_effect = { cwp_chron_report_own = { KEY = leader_prevailed WHO = this RANK = 1 } }

     cwp_chron_r_leader_removed: "The ruling party of [ROOT.GetCountry.MakeScope.Var('cwp_chron_v_report_who').GetCountry.GetNameNoFlag] removed its leader. "
     cwp_chron_r_leader_removed_x: "The ruling party of a great power removed its leader. "
     cwp_chron_o_leader_removed: "The party removed our leader. "
     cwp_chron_o_leader_prevailed: "Our leader defeated a rival in the party. "

**A famine denied** (`feat/disaster-relief`). In `common/journal_entries/cwp_drought.txt`, in the `effect` of the outcome that records `END = denied`, after `cwp_record_ending`:

    hidden_effect = { cwp_chron_report_own = { KEY = famine_denied WHO = this RANK = 1 } }

and, when it comes out, in `events/cwp_dis_events.txt`, in the `immediate` of `cwp_dis.13`. Only this one reaches the other players' pages, and its higher rank replaces the first:

    cwp_chron_report = { KEY = famine_exposed WHO = this RANK = 2 }
    cwp_chron_report_own = { KEY = famine_exposed WHO = this RANK = 2 }

     cwp_chron_r_famine_exposed: "[ROOT.GetCountry.MakeScope.Var('cwp_chron_v_report_who').GetCountry.GetNameNoFlag] was found to have hidden a famine. "
     cwp_chron_r_famine_exposed_x: "A government was found to have hidden a famine. "
     cwp_chron_o_famine_denied: "We denied a famine among our people. "
     cwp_chron_o_famine_exposed: "It came out that we had hidden a famine. "

**An Olympic doping scandal** (`feat/the-games`). In `common/scripted_effects/cwp_games_effects.txt`, at the end of `cwp_games_strip`:

    cwp_chron_report = { KEY = doping WHO = this RANK = 1 }
    cwp_chron_report_own = { KEY = doping WHO = this RANK = 1 }

     cwp_chron_r_doping: "[ROOT.GetCountry.MakeScope.Var('cwp_chron_v_report_who').GetCountry.GetNameNoFlag] lost Olympic medals after its athletes failed drug tests. "
     cwp_chron_r_doping_x: "One country lost Olympic medals after its athletes failed drug tests. "
     cwp_chron_o_doping: "Our athletes failed drug tests and lost Olympic medals. "

## To tune

| What | Value | Where |
|---|---|---|
| Stories on a page | 3 | `cwp_chron_take` |
| Living-standard change worth a sentence | 1 | `cwp_chron_write_home` |
| Growth or fall of output per head named as a cause | +10%, -5% | `cwp_chron_write_home` |
| Unemployment named as a cause | half as much again (or a third less), and at least 0.03 | `cwp_chron_write_home` |
| How long a coup, revolution, defeat or election counts as a cause | 13 months (the look is yearly) | `cwp_chron_mark_event`, `cwp_chron_on_civil_war_won` |
| Places in the GDP ranking worth a sentence | 3 | `cwp_chron_write_own_story` |

## Game launch check

- Console `event cwp_chron.2` (throwaway game): two sample pages. Check the window's fit, the paragraph breaks, that every country name and number shows and that no sentence is run together.
- On that page: the options lead back to the 1940s and on again. The decision opens the newest page. **The green "decisions available" alert may stay lit because this decision is always possible**: if it annoys, drop the decision or its `possible`.
- Observe past 1 January 1950 or use `event cwp_chron.90` (writes the next page at once from real facts). Causes plausible; `error.log` clean.
- A civil war: that `on_civil_war_won` has the winner as root and fires after `on_revolution_end`, and that the rebels keep the variables given at `on_revolution_start` (the government's side carries `cwp_chron_government`, five more days after the end; a winner with both markers is not reported). Win one as the rebels with a page written in between: the old pages keep their last paragraph.
- That a variable or global that points to an annexed country still passes `?=`, reads as dead (`is_country_alive = no`) and logs nothing; the change of names after a revolution rests on it.
- Annex an enemy, then `event cwp_chron.90`: "We won a war."
- An observer game past a new year: no global `cwp_chron_init` in the save. Then load it as a country: it appears on the next 1 January.
- Release Japan from occupation, then `event cwp_chron.90` as Japan: the sentence on the occupation, and Japan not among the new states.
- Two pages open at once: the first changes to the second page (known, see "How a page is kept").
- `event cwp_chron.91` after a page: the two sentences of the story of the century.

## Not built

Endings of the case-by-case entries (`unit` = `cases`); die Wende. Causes for every ending (the rest explain themselves or have no recorded fact). A union of states counts as whatever its country object was before.
"First in space": no such record exists on this branch.
