# Area notes: South Asia after independence (`cwp_sa_`)

New states of South Asia (and any other country in the same position) meet these entries. Every entry opens by
condition, never by tag or date; tags and state regions only choose names and text. Each entry has its own files
(`cwp_sa_<piece>*`), its own events (`events/cwp_sa/`), its own on_actions, and works alone: revert its commit to take it out.
Text on the shared Cold War templates (Kashmir, East Bengal, emergency rule) stays in [asia-cold-war.md](asia-cold-war.md).

Common pattern: a yearly or monthly opener sets `cwp_sa_<x>_opened` and calls `add_journal_entry`; the entry has no
`possible` (it would block the script opener); every ending records itself with `cwp_record_ending` and calls
`cwp_sa_<x>_cleanup`; a yearly check clears the flag if the entry vanished. Target shares are in outcome-targets.tsv.
Nothing here has run in the game yet.

## Text on the shared templates

Added to the Asian selectors (`cwp_asia_tmpl.txt`): the Himalayan frontier with either China (`dt`), emergency rule in
Pakistan and Burma (`er`), army and communists in Burma (`ac`), the Shan and Kachin
states (`sr`). Text only.

## The princely states (`je_cwp_sa_princely`)

- Opens within a month of independence for a former colony that owns land once under indirect rule
  (`cwp_sa_princely_region`: the large Indian states, Kalat, the Shan states, Buganda, the northern Nigerian emirates),
  at most 6 AI countries at once. It needs two states, so a Uganda of one state (Buganda's) stays out.
- Every 4 months of peace one ruler decides: pension and titles (event 1), a variant when another country claims the
  land (event 2, Kashmir), or the army. Follow-ups: inquiry after force (3), purses questioned once landowners are out
  of an elected government (4), a promised plebiscite three years on (5).
- Levers: `ai_chance` of event 1 (70 purse, 13 army, 17 wait) and event 2 (55/35/10); the 10-year limit `cwp_sa_pr_long`.
- Seams: Buganda and the emirates also belong to the Africa work; the entry only touches state modifiers and its own variables.

## The language question (`je_cwp_sa_language`)

- Opens (35% a year) for a former colony with at least three provinces where a language other than that of the capital's
  region has the majority; not while a break-up entry is open, and not where one non-primary people is 30% or more
  (that is `je_cwp_sa_majority`). At most 8 AI countries.
- Event 1 sets the policy; event 2 brings one demand every two years; a refusal is answered by a fast (3); the
  national-language policy has a deadline after ten years (4).
- Unrest counts only in refused provinces (turmoil 20% or more) or during a secession of their people.
- Levers: `ai_chance` in events 2 and 3, the 3-state goal in `cwp_sa_lg_states_done`, 24 months of unrest for conflict.

## After the founder (`je_cwp_sa_succession`)

- Two years after independence the ruler of an elected republic or dominion is marked as the founder (`cwp_sa_founder` on the
  character, interest group in `cwp_sa_sc_ig`); a handover governor or a ruler of another culture is not. The entry
  opens when that ruler is gone after at least five more years, by death, retirement or party vote, while the same
  interest group governs. At most 8 AI countries.
- Event 1 the successor, 2 the regional bosses, 3 the first campaign. The founder's child is Indira Gandhi (figure pool
  template) for India, a generated character elsewhere; the figure pool's guards are respected, so she is never created twice.
- Endings are read from two elections (`on_election_campaign_end`), government membership and the coup system.
- Levers: `ai_chance` of the family options (20 in event 1, 25 in event 2), 12 months out of government.

## Civil-military relations (`je_cwp_sa_army`)

- Opens for a former colony of minor-power rank or more when the Armed Forces hold 15% clout or govern, and legitimacy is
  under 50 or a coup succeeded in the last two years. Not together with `ac` or bureaucratic authoritarianism. At most 6 AI countries.
- It never makes a coup. It counts what the coup system and the elections produce, and gives the officers a choice of
  how to govern (event 3) and when to leave (event 4). Handing over calls an election, or without a franchise activates universal suffrage and uses the shared `cwp_military_returns_power`;
  both events wait while a caretaker promise (`cwp_coup_caretaker`, answered by `cwp_coup.5`) is running.
- Levers: 120 months for each side, `cwp_sa_ar_goal_value`, `ai_chance` in event 4 (45 leave, 55 stay).

## The majority province (`je_cwp_sa_majority`): Pakistan and Bangladesh

- Opens for a former colony where a non-primary people is 30% of the population or more and 70% of a homeland province
  away from the capital. In 1947 that is Pakistan's Bengalis. At most 3 AI countries. On opening the province is
  incorporated, and `cwp_afr_region_skip` keeps the Africa chain "an estranged region leaves" away.
- Events: 1 state language, 2 seats in parliament, 3 cyclone, 4 the election won by the province, 5 the same demand
  without elections, 6 the strike after the arrests, 7 a hostile neighbor eight months into the war.
- Bangladesh comes about in four ways: agreement (event 4, 5 or 6), the engine's secession after the army goes in (only
  causes are pushed: awakening, fervor, radicals, `country_secession_progress_mult`), by a neighbor's help in that war, or not at all. The war itself, its winner
  and the shared `sr` entry with East Bengal text are untouched. A new state gets `cwp_former_colony`, so it meets the
  other entries here in turn.
- The rising is noted on `on_secession_start` in `cwp_sa_mj_rebel`, because the new state exists before war is declared. A neighbor
  that annexes the province ends the entry as `void`, not as independence.
- If Bengalis come to share power in Pakistan, India and Pakistan share a primary culture: `dt` (Kashmir) then stays closed and
  `dn` can open. Known and accepted; an exception belongs in the templates.
- If a run shows arrests but no war of secession, raise the pushes in `cwp_sa_mj_push_revolt` and `cwp_sa_mj_operation`.
- Levers: `ai_chance` in events 4 to 6; India's entry into the war in event 7 depends on `army_power_projection`.

## Between two powers (`je_cwp_sa_buffer`)

- Opens (30% a year) for a country below major rank, in no power bloc, with literacy under 60%, that borders a major
  power and a second higher-ranked country which are rivals (opposite camps, poor relations or war). A protectorate such
  as Nepal counts; it cannot be "dominated" unless it was independent first. At most 6 AI countries.
- Event 1 stance, 2 the power decides whether to pay for a road, 3 the small country answers, 4 a closed border,
  5 kin across the frontier. Event 5 never adds a claim: a claim on Pakistan would open the divided-nation template,
  because Afghanistan and Pakistan share the Pashtuns.
- Levers: 120 months of good terms (in total), the 24-month gap between moves.

## Settlements for border disputes (`cwp_sa_dispute`)

- No journal entry of its own. The events read the shared disputed-territory entry (`dt`) on the holder of the land:
  1 and 2 a line of control after a war the claimant lost, 3 and 4 a summit where the claimant can give up its claim
  (`remove_claim`; the shared entry then ends as `claim_dropped`), 5 and 6 posts on an unmarked mountain frontier (not Kashmir).
- 7 and 8 divide the rivers that a border cut: the Indus tributaries and the Ganges, by pairs of state regions in
  `cwp_sa_rv_yearly`. Another river is one more pair.
- The claimant accepts in event 4 with weight 20 of 100 (35 of 115 with cordial relations). If runs push
  `claim_dropped` over its target, lower it there.
- `dt` allows one dispute per holder at a time, so India meets either Kashmir or the northern frontier first.

## Emergency rule and palace rule (`cwp_sa_regime`)

- Events 1 to 3 hang on the shared emergency entry (`er`) in former colonies, about one every 20 months: the veteran, the
  quotas, the censored press. They change nothing in the entry itself.
- Events 4 and 5 reach poor monarchies without elections and with a crown of their own (Nepal once independent,
  Afghanistan, also Arab kingdoms; not while `je_cwp_mena_reform` is open). The constitution option only makes laws
  easier to enact; the law itself is the player's.

## The minority question (`je_cwp_sa_minority`)

- Opens (30% a year) for a former colony where one primary people is at least half of the population and a non-primary people with a homeland in the country is 5 to 30% of the
  population: Ceylon's Tamils and the Shan in Burma, but also others. At most 8 AI countries.
- Event 1 official language, 2 pact with the minority's party, 3 march against the pact, 4 riots, 5 armed youth.
  A country that chose equality in event 1 meets no more of them.
- "Near revolt" = at least 25% of the minority radical, or a secession; 24 such months in total end in insurgency,
  which starts a national awakening, so the engine's own secession can follow (template `sr` then takes over).
- Levers: the 25% threshold, `ai_chance` in events 1 to 3, 60 calm months.
