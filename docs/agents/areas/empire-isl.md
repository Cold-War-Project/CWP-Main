# Dependencies choose a status (`cwp_emp_isl`)

Package P4 of the end-of-empire story. **Untested in game.** Needs P3 (`cwp_emp_new_*`: the shared popup pause, the culture step, the terms). Three commits; join and association can be reverted alone, in that order. Files: `cwp_emp_isl_*`, events in `events/cwp_emp/cwp_emp_isl_events.txt`, the table of countries in `common/scripted_effects/cwp_emp_isl_tables.txt`.

## How it works

- **Who counts** (`cwp_emp_is_dependency`, state scope): unincorporated land of an independent colonial power (`cwp_is_colonial_metropole_tag`). Left out: French Algeria, the Dutch Indies, land next to an incorporated state of the owner, land where one of the owner's primary cultures is half of the people or more, land that a war is fought over. Marked monthly as `cwp_emp_isl_waits` until it has voted. The capital's strategic region is **not** a test: Cape Verde is in the same one as Lisbon, and the culture test already keeps out the Azores, Madeira, the Canaries and Alaska.
- **The question** (`cwp_emp_isl.1`): at tide tier 2, or when a dependency is restless (turmoil or secession progress 25%). The answer `cwp_emp_ballot` stands for 120 months: 1 independence, 2 association, 3 provinces (bureaucracy -5%, 60 months), 0 no vote (activism +10% on their movements, 60 months). A human gets it at most once in the shared pause `cwp_emp_popup_cd`.
- **The votes**: one dependency a month at most, never one that an enemy occupies. 6% a month; restless ones first at 25%; one whose people is 75% of the way to secession votes at once. The result goes to the owner as a toast.
- **No secession war beside a promised vote.** While a dependency waits, the movements of its peoples have activism -15% (`cwp_emp_vote_promised`) and secession progress stands still (`cwp_emp_vote_before_secession`, `country_secession_progress_mult` -1). That modifier covers the whole country, so it is left out while another people of the owner is seceding (Algeria); then only the lower activism and the vote at 75% help.

## The vote

| Result | Ballot 1 / 2 / 3 | Shifts |
|---|---|---|
| Independence | 45 / 0 / 0 | +20 secession progress 25%; +20 over 500,000 people; +15 tide tier 3; +10 a free former colony in the region |
| Association | 20 / 55 / 5 | +20 under 150,000 people; +10 owner is a superpower |
| Province | 5 / 10 / 60 | +20 acceptance 40; +10 literacy 60% |
| Stay | 20 / 25 / 15 | +20 under 150,000 people; +15 standard of living at 80% of the owner's |
| Join the neighbor | 60 / 60 / 0 | only if one independent country owns all the rest of the state region and has the largest people as a primary culture, and that people is at home there (Goa and India; not Timor, whose people have no homeland there). A group joins together or not at all: the same country must own the rest of every region the group lies in |

Independence and association need a free tag and 50,000 people; the question states how many territories have both (`cwp_emp_isl_future_countries`). Weights: `cwp_emp_isl_w_*`.

- **Independence**: `create_country`, a capital in the territory itself (the definitions of MCN and TML name land that they do not get), the owner's laws copied, recognized, `cwp_former_colony`, `cwp_metropole`, `cwp_emp_consent`; P3 then applies the terms. While Britain is a monarchy with an elected parliament its crown is shared; any other owner leaves a republic. `cwp_shared_crown_var` is set from the owner's laws **before** `copy_laws`: afterwards the monarchy law has already chosen a government with a king of its own. `cwp_crown_tradition_var` is removed.
- **Color bar and settlers**: the owner's segregation or ethnostate law is not taken over, because the whole territory voted (Hawaii would otherwise start as a settler state). The owner's own people does not become primary (Americans in Hawaii 36%, French in New Caledonia 30%), unless no other people could be.
- **Association**: the same birth as a dominion with `cwp_emp_association` (P1: no demand, P2: no republic event); any owner that is a monarchy with an elected parliament shares its crown. Three days later `cwp_emp_isl.3` looks at the pact; if there is none, the territory returns to its owner and counts as stayed. If it becomes independent later, `cwp_emp_isl_leave_association` clears the variable and makes it a former colony: it counts for the tide and gets the terms (or `cwp_decolonization.2` after a war); a crown other than the British one ends.
- **Province**: incorporated, acceptance +15. **Stay**: acceptance +10, votes again after 240 months.
- **Spanish Guinea** votes once, in Rio Muni; Fernando Po follows (`cwp_emp_isl_follows`), whatever the result.

## The 30 dependencies of 1 January 1946

Computed from `common/history`. A tag in brackets can be born; the others can only become a province, stay or join.

| Owner | Territories (thousand people) |
|---|---|
| Britain (12) | Jamaica 1,409 (JAM), West Indies 879 (WIN), Guiana 373 (GUY), Solomon Islands 219 (SLM), Vanuatu 94 (VNT), Fiji 94 (FJI), Bahamas 82 (BAH), Belize 66 (ALT), Bermuda 65 (BMD), Tonga 63 (TNG), Indian Ocean 22, East Micronesia 3 |
| United States (6) | Puerto Rico 2,205 (PCO), Hawaii 485 (HAW), West Micronesia 110 (MCN), Virgin Islands 27, East Micronesia 23, American Samoa 17 |
| France (4) | West Indies 521 (GDL), Tahiti 143, New Caledonia 85 (NCD), Indian Ocean 19 |
| Portugal (4) | Goa 458, Timor 414 (TML), Cape Verde 188 (CVD), Sao Tome 36 |
| Spain (2) | Rio Muni 140 and Fernando Po 53 (EQG) |
| Netherlands (2) | Suriname 203 (SUR), West Indies 35 |

French Guiana is incorporated at the start, so it does not count. Western Samoa 68 (SMO, New Zealand) and Nauru 3 (Australia) join the list once New Zealand and Australia are sovereign: at the start both are British dominions. 19 territories can become a country; 8 are under 50,000 people.

## Records

`emp_dependency` (cases): `independence`, `association`, `province`, `stayed`, `joined`, `no_vote` (once per territory; a later vote adds its own ending), `seceded`. A paper simulation of one round (guessed AI answers, tier 3 half of the time) gives independence 12%, association 16%, province 15%, stayed 36%, no vote 21%, joined under 1%. Secession progress and a second round after 120 months (Portugal and Spain under a new regime) raise independence. Levers: the weights, then the AI weights of `cwp_emp_isl.1`.

## Console

`event cwp_emp_isl.90 <owner>` asks now. `.91` to `.94 <owner>`: its most populous dependency (for the first two, one that can become a country) becomes independent, associated, a province, or stays. `.95 POR`: Goa joins an independent India. `.96`: every dependency to the log.

## What a launch must check

1. `.96` on day 1: 30 states, no Java, no Algiers, Goa among them (a treaty port has to count as unincorporated).
2. `.91` for GBR, FRA, SPA: name, flag, laws, government, primary cultures after three days; only the owner's part of the West Indies or Guiana leaves; Spanish Guinea leaves whole.
3. `.92` for GBR and USA: a dominion after three days, no log line "no dominion pact".
4. `.93`: an incorporated state, and what it costs. `.95` after India's independence: no line about a dead state.
5. While a vote is promised, the secession bar of a waiting people stands still; no secession war starts from a waiting territory. Today 4 to 7 of 7 runs have such wars.
6. With `.92` and then freedom for the dominion: it gets the terms within a month or two, and Jamaica, Hawaii and New Caledonia have the right primary cultures and no color bar.
7. After `.91 GBR`: the British monarch, a Prime Minister, no king of its own and no royalist movement.
8. Screens: the four options of `.1` (long tooltips), the toasts.
