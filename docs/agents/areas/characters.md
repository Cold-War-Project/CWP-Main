# Characters: the 1946 roster

Area notes for historical characters. Script rules are in `.claude/rules/characters.md` and `.claude/rules/history.md`; this file holds what exists, the conventions, the party mapping and the plan.

## What exists

- **Templates:** `common/character_templates/cwp_1946_<tag>.txt`, one file per starting country, vanilla style (`TAG_given_family = { ... }`). Every starting country has one.
- **Placement:** `common/history/characters/<tag> - <name>.txt` only does `create_character = { template = ... }` for those templates, as vanilla 1.15 does.
- **Names:** `localization/english/cwp/characters/cwp_character_names_l_english.yml` holds only the name keys that vanilla's `names_l_english.yml` does not already define. A key vanilla has with different text gets a `_cwp` suffix.
- **Other templates:** `00_default_template.txt` (hard-coded, must exist), `colonial_governor_templates.txt`, `test_template.txt`, and `cwp_vanilla_script_templates.txt`. The last one keeps template keys that live vanilla script still creates; see "Vanilla template references".

Count the roster with `grep -c "^[A-Z]\{3\}_.* = {" common/character_templates/cwp_1946_*.txt`. Count roles by grepping `ruler = yes`, `ig_leader = yes` and so on in the same files. Current counts: 929 characters, 107 rulers, 9 heirs, 34 background crown characters (`role = character_role_cwp_`), 334 IG leaders, 159 generals, 29 admirals and 75 agitators. Every starting tag has at least one character. The ~50 major tags have historical leaders for most IGs, plus 5-10 commanders for the main powers.

**Source and generator:** the roster comes from `tools/character_roster/roster/*.txt`, one pipe-separated line per person. `tools/character_roster/gen.py` validates it and writes every `cwp_1946_*` template, every history file and the 1946 names loc. It checks the ruler/IG-leader rules per government type, one leader per IG, the ideology leader triggers, and that every key exists.

- `python3 tools/character_roster/gen.py` validates only.
- `--rules` validates and exits 1 on any error. `.claude/tools/check_mod.py` runs it whenever its targets include country, character or government history, character templates, laws, the starting law packages or the roster tool (or the whole mod), so a law change that moves a country to another government type flags its scripted ruler at once (round-2 start audit: the laws-as-practised merge made BOL, ECU, GUA, VNZ presidential elective and PRG dictatorial without the roster following). The same run checks every starting country's start laws against each law's `disallowing_laws` (`tags.py` `law_conflicts`), which the engine rejects at setup with "not permitted to retain". It also checks the `common/history/governments` blocks (`tags.py` `gov_blocks`, `party_available`): every country with a voting franchise has a next election date, and each ruling party can hold the head of government's IG (for parliamentary types the first-listed ruling IG), and for parliamentary types that the first-listed ruling IG is the strongest on the build's setup clout (`tools/character_roster/setup_clout.json`, made by `setup_clout.py` from a probe's first save) and has a roster leader; near ties under 3 points are warnings. check_mod fails if `gen.py --rules` exits without its summary line (a crash).
- `--check` also compares the generated text with the committed files, byte for byte.
- `--write` regenerates them.

Never edit the generated files by hand; edit the row and regenerate.

**Order:** run `tools/character_roster/gen.py --write` first, then `tools/figure_pool/build.py`. The roster generator ignores the pool's loc file, and the pool build skips keys the roster defines, so in this order neither file defines a key the other already has.

## Ruler and IG-leader rules (engine, checked against vanilla and the error log)

The engine checks every scripted `ruler = yes` against the government type's `transfer_of_power`. A government type comes from the laws (see `common/government_types`):

| transfer_of_power | Rule for the scripted ruler | Error when broken |
|---|---|---|
| `hereditary`, `dictatorial` | must **not** be an IG leader | "...leads the interest group of X that they belong to, which is not allowed under Dictatorial/Hereditary" |
| `presidential_elective` | **must** lead their own IG (`ruler = yes` plus `ig_leader = yes`) | "...does not lead the interest group of X that they belong to, which is required under Presidential Elective" |
| `parliamentary_elective` | must be the leader of the strongest IG in government | "...is scripted to be A but should actually be B from the X interest group under Parliamentary Elective" |

Under parliamentary elective, which IG is strongest is decided at start from pop clout, and the ruler cannot be scripted. So **parliamentary republics have no scripted ruler**. The real head of government is scripted as `ig_leader` of their IG, and the other main parties' leaders lead theirs. The engine then makes the leader of the strongest governing IG the ruler, and that is a historical figure whenever the IG has one. This applies to AUS, AZR, FIN, FRA, ICL, IDS, IRE, KUR, LEB, SWI, TUR and XIN. The seat is decided on 1 January by the setup clout of the build, not by the order of the history list, and is not redone until a government change (election or reform). Setup clout moves between builds (the round-3 probe flipped the strongest ruling IG in eight countries), so it is read from a probe snapshot (`setup_clout.json`) and the head of government is placed in the IG that is strongest there (leader placement rule below; [start-governments.md](start-governments.md), round 3b).

Other conventions:

- Only one `ig_leader` per IG per country.
- An IG leader's ideology must pass that ideology's `interest_group_leader_trigger` (the `ideology_*_valid_trigger` scripted triggers). Most also appear in the IG's `character_ideologies` list. Some vanilla ideologies are used where no CWP ideology fits (`authoritarian`, `ethno_nationalist`, `integralist`, `corporatist_leader`, `theocrat`, `fascist`, `pacifist`, `land_reformer`). They pass the trigger but are not in the IG list. Vanilla history does the same (for example royalist armed-forces leaders).
- Monarchies where the monarch governs (autocracies, executive monarchies such as Egypt, Iraq, Transjordan): the monarch is the ruler, never an IG leader. The heir has `heir = yes`, and the prime minister and party leaders are IG leaders.
- **Parliamentary crowns** (Jack, 2026-11-20; [constitutional-monarchy.md](constitutional-monarchy.md)): the Prime Minister is the ruler (`parliamentary_elective`) and leads the strongest IG of the 1946 ruling coalition, so that IG set is chosen to seat the real PM. The monarch, heir to the throne and regent are background characters: roster codes `M`, `MH`, `RG` (template `role = character_role_cwp_*`, country variable set in `on_created`), never `R`/`H`/`L`. Tags: `CROWN` in `tools/character_roster/tags.py`.
- **Dominions** (CAN, AST, NZL, SAF, MTB; `DOMINION` in tags.py) use `gov_cwp_dominion`: the PM rules and the governor-general is a background character (code `GG`, 5-7 year term, then a successor is appointed). HND (`gov_cwp_dominion_governor_general`) and MYM, SRI, NAM, NEW (`gov_cwp_crown_colony_governor`) keep a ruling governor: `dictatorial`, scripted ruler, never an IG leader. Both types are in `common/government_types/cwp_0000_dominion_governors.txt`, which sorts before every other type file, because the first valid type wins.
- Colonies (`law_colonial_administration`) and military occupations are dictatorial. Their ruler is the governor or military governor, with vanilla's `special_character_colonial_*` trait matching the colony's law package, as vanilla's colonial governors have. Local leaders appear as IG leaders or agitators. Exception: occupied JAP, ROM and BUL are parliamentary crowns (`gov_cwp_occupied_constitutional_monarchy`). When direct rule ends, a governor of another culture hands over to a local ruler from the IG that holds power ([handover.md](handover.md)).
- `ideology_moderate` is kept where it is the honest answer: colonial civil servants, constitutional monarchs and apolitical officers. It is not used as a placeholder.
- Traits follow vanilla: one or two personality or skill traits for most people, commander skills for generals and admirals. A character with no traits gets random ones from the default template.
- **Condition traits for documented illness (start-audit AAR 8, 12 Dec 2026), every country:** a 1946 character with a chronic illness or lasting injury that was documented by 1946 gets the vanilla condition trait that matches it (`sickly` for chronic heart, circulatory, metabolic or bowel disease and asthma, `tuberculosis`, `cancer`, `alcoholic`, `syphilis`, `wounded`, `psychological_affliction`), as vanilla does for its 1836 roster. The row's note names the condition. Illness that began after 1946 gets nothing (Beneš, Patel, Choibalsan, George VI): the game adds condition traits by age. Death stays vanilla's random roll: `NCharacters` life expectancy has a median of 75 at health 1.0 with σ 5, and each point of health below 1.0 takes off about 30 years, randomised (`CHARACTER_LIFE_EXPECTANCY_DELTA_YEARS_BELOW_BASELINE`). A condition lowers health, so it shortens the expected life without fixing a date. Engine fact from the AAR 8 run: characters in an exile pool carry the `immortal` flag and do not die (Dimitrov reached 102 there).
- **Old age (23 Dec 2026), every historical figure over 63:** the engine rolls the age at death around 75 without asking how old the character already is, so a figure who enters at 75 has about even odds of being dead within half a year. In two test runs, 16 and 23 of the 55 figures aged 70 or more were gone by 1 July 1946 (the defines' formula gives 27; Churchill died in March 1946 in a third run). `cwp_give_survivor_health` (`common/scripted_effects/cwp_character_effects.txt`) gives each one health by age, 0.04 a year past 63 and at most 1, fitted to the 1950 life table for US men (SSA Actuarial Study 120). It runs once for the 1946 roster (`common/on_actions/cwp_characters_on_actions.txt`) and from `on_character_creation_effects` for anyone created later with `historical = yes`, so new templates need nothing.

  | Age at entry | Dead in half a year: before / now / real | Dead in 5 years | Dead in 10 years |
  |---|---|---|---|
  | 67 | 6 / 2 / 2% | 26 / 14 / 21% | 65 / 46 / 45% |
  | 71 | 23 / 5 / 3% | 58 / 23 / 28% | 89 / 58 / 56% |
  | 75 | 54 / 10 / 4% | 84 / 33 / 37% | 98 / 69 / 68% |
  | 80 | 87 / 20 / 5% | 98 / 48 / 49% | 100 / 79 / 81% |

  The first half-year stays too deadly past 75, because the engine's spread is narrow; more health would make them live too long. Expected deaths aged 70 or more by July 1946: about 6 of 55 (real rate: about 2). Condition traits still count against the bonus. **Stalin** (67, `sickly`: a stroke and a heart attack in 1945, hypertension) is dead by March 1953 in about 53% of runs, by 1956 in 74% and by 1960 in 93%, against 32% by March 1953 for an average man of his age; without the rule it was 84%, but 39% within the first half-year. Better health also lengthens careers. No save up to 25 Dec 2026 has the modifier (Churchill has health 1 at 71, where the rule gives 1.32): the pass ran in global history, where leaders are known not to be final, and `multiplier` was given the script value directly, which may read the root instead of the character. Since then it runs at `on_game_started` and saves the value with `save_scope_value_as` first; check in a new 1946 save that `cwp_survivor_health` appears. All calculated from the defines, not measured: it assumes the engine recomputes the age at death when health changes after creation, which an observer run to July 1946 shows. Temporary immortality was not used: it only postpones the death, and immortal characters cannot be exiled or removed.
- **Home state = birthplace (23 Dec 2026), every 1946 figure:** without `home_region` the engine picks a random state of the figure's country, colonies included (de Gaulle in the French West Indies). `tools/character_roster/homes.tsv` lists the state region of the birthplace by template key, with the place and its Wikidata item, and `gen.py` writes it. Vanilla does the same and also uses regions outside the character's country (Metternich in the Rhineland), so colonial officials and exiles keep theirs. Left random: 23 figures without a recorded birthplace, mostly colonial governors, and Abdullah of Transjordan, a magnate born in Mecca, because a magnate's holding is in the home state. Near borders the region is a judgement. Later figures have their own list, `tools/figure_pool/homes.tsv`.
- Names: `first_name` is the given name and `last_name` the family name, East Asians included, as vanilla does (`Zedong` / `Mao`). Mononyms use `first_name = "Blank_Name"`.
- Birth dates ending `.1.1` are year-only (the exact day was not found).
- Each country's template file header records the government type it starts with. When country history changes the governance or distribution-of-power law, run `gen.py --rules` (check_mod does) and fix the ruler line against the table above.

## Party to IG and ideology mapping (for Jack / politics review)

Best judgement for 1946. One IG can have only one leader, so where two parties would share an IG, one of them moves to its next-closest IG. The country notes in the template files say which party each leader stands for.

| Party family | IG | Character ideology |
|---|---|---|
| Soviet-line communist parties | Organized Labor (`ig_trade_unions`); Educated Professionals where Labor already has a leader (KPD in the British zone, KSČ's partners, JCP is Labor, KPÖ, PCB, Communists of Belgium/Denmark/Luxembourg) | `cwp_marxist_leninist` |
| Chinese communists | Labor / Educated Professionals / Defense (Zhu De, PLA generals); Mao in Agrarian Communities | `cwp_maoist` |
| Social democrats, labour parties | Labor (SPD, SAP, DNA, Labour's union wing, ALP, NZLP, CCF); Educated Professionals where communists hold Labor (SFIO, PSIUP, Czech and Hungarian social democrats, SPD in the Soviet zone) | `cwp_democratic_socialist` |
| Christian democrats, Catholic parties | Religious Groups (`ig_devout`): MRP, DC, CDU/CSU, CVP, KVP, CSV, Swiss Catholic Conservatives, Czech People's Party; Agrarian Communities for peasant parties (PSL, Smallholders) | `cwp_christian_democrat` |
| New Deal, social and radical liberals | Educated Professionals (US Democrats, Canadian Liberals, Latin American Radicals and Auténticos) or Petty Bourgeoisie (French Radicals, FDP-type parties); UK Liberals lead Business Interests, whose party is the Liberal Party at the start, with `market_liberal` instead | `cwp_social_liberal` |
| Classical and business liberals, business conservatives | Business Interests (`ig_industrialists`): US Republicans (Taft), PLI, VVD's forerunner, French moderates, Turkish Democrats | `market_liberal` |
| Conservatives | Petty Bourgeoisie (British Conservatives: Churchill, since landowners have almost no clout there), Rural Landowners (Fine Gael) or Business Interests (Canadian PCs, Australian Liberals, Scandinavian Right) | `cwp_paternal_conservative` |
| Agrarian parties | Agrarian Communities: Venstre, Finnish Agrarian League, Swedish Farmers' League, Country Party, BGB, BANU, Ploughmen's Front | `moderate` (the mod has no 1946 agrarian-democrat ideology; `cwp_agrarian_reformer` starts 1951) |
| Gaullists | Defense Establishment, Educated Professionals (de Gaulle himself leads Rural Folk as a reformer at start, leader placement rule) | `cwp_gaullist` |
| Kemalists (CHP) | Educated Professionals, Defense (İnönü leads Rural Folk at start, start-governments round 3) | `cwp_kemalist` |
| Southern Democrats, traditional conservatives | Rural Landowners | `traditionalist` |
| Latin American military rulers, KMT | Defense Establishment | `authoritarian` |
| Perón, Vargas (labour corporatism) | Organized Labor | `corporatist_leader` |
| Anti-colonial nationalists | Educated Professionals, Defense for armed movements | `ethno_nationalist` (Sukarno, Jinnah, Aung San, Bourguiba, Kenyatta, Barzani...) |
| Salazar, Spanish Catholic monarchists | Religious Groups / Defense | `integralist`; Franco keeps `fascist` |
| Islamic movements (Muslim Brotherhood, Yemen's imamate) | Religious Groups | `theocrat` |
| Baathists (Aflaq) | Educated Professionals | `cwp_baathist` (random availability starts 1947; history assignments are explicit) |
| Revolutionary socialists and Trotskyists outside the Soviet line (LSSP, Bolivian miners, Sartre) | Organized Labor / Educated Professionals | `radical` |
| Feminist campaigners (Ichikawa, de Beauvoir) | Educated Professionals | `feminist` |

Points for review:

- Where communists and social democrats both exist, communists get Labor and social democrats get Educated Professionals. Both splits are defensible.
- **Gap:** agrarian parties have no fitting 1946 ideology.
- **Gap:** there is no Peronist or national-populist ideology. `docs/ideologies/character_research.md` describes `national_populist` and `national_developmentalist`, but neither is defined in `common/ideologies`.

## What is still missing

- **Exact days** for about 30 year-only birth dates (see the `.1.1` dates), and some colonial governors on 1 January 1946 that could not be confirmed. The template notes mark doubtful ones.
- **No home regions**, and generals have no `hq` (they default to the capital).
- **Minor countries** mostly have only their ruler.
- **Young future leaders** were left out on purpose: Jimmy Carter and George H. W. Bush, who were in the old file with no data. They belong in the pool below.

## Vanilla template references

`common/character_templates` is replaced, so vanilla's templates do not exist. Live vanilla script creates 140 templates by key (`create_character = { template = X }`) and checks many more with `has_template`. A failed `has_template` simply returns false. The `template =` calls were traced through their callers. All but one are unreachable: their effect is a `REPLACE:` stub, an `always = no` branch, a stubbed JE or event, or they are gated on Victorian templates or tags that do not exist. The one live call is `GBR_david_copperfield` from `events/decree_events.txt` `decree_events.3`. It is now defined in `cwp_vanilla_script_templates.txt` as a generated English intelligentsia politician, the same character the event makes for other countries. If a vanilla update or a re-enabled system makes another call reachable, define that key there, never as a Victorian figure.

## Historical-figure pool (date-gated arrivals)

The 1946 roster covers the start state. Later figures come from a pool, and the simulation decides whether they lead.

- **Data:** `tools/figure_pool/figures.tsv` has one line per figure. Columns: tag, fallback tags, given and family name, birth and death dates, culture, religion, role, IG, ideology, traits, eligible window (`from`, `to`) and a note. Roles: `P` (politician, a plain IG member), `X` (agitator), `G1`-`G5` (general), `A1`-`A5` (admiral), plus `F` for women. Fallback tags cover successor states and occupation zones, for example GER then BOZ, AOZ, FOZ.
- **Build:** `python3 tools/figure_pool/build.py` validates every tag, culture, religion, IG, ideology, trait, date and key against the mod (and vanilla where it is installed), then regenerates three files:
  - `common/character_templates/cwp_figure_pool.txt` (template keys `cwp_fig_<TAG>_<given>_<family>`);
  - `common/scripted_effects/cwp_figure_pool_effects.txt` (`cwp_figure_pool_yearly_effect`);
  - `localization/english/cwp/characters/cwp_figure_pool_names_l_english.yml` (only name keys that no other loc file defines).

  `--check` validates without writing. Adding a figure is one TSV line and a rebuild. Never edit the generated files by hand.
- **Pulse:** `common/on_actions/cwp_figure_pool_on_actions.txt` chains `cwp_figure_pool_yearly` into `on_yearly_pulse`, the global yearly on_action with no root, so no shared file changes. Once a year, a figure spawns if all of these hold:
  - global variable `cwp_fig_<key>` is not set and `is_template_used` is false, so each figure spawns once and never again after dying;
  - `from <= game_date < min(to, death)`; the real death date only closes the window and never kills anyone;
  - one of its tags exists.

  The figure joins the first existing tag with `create_character = { template = ... }`. Nothing sets a leader or a ruler: politicians compete for IG leadership as any member does, agitators and commanders take their roles, and vanilla mortality applies.
- **Tests:** `tools/scripted_tests/cwp_figure_pool.txt` has three tests: Nasser spawns inside his window, King does not spawn before 1955, and Brandt spawns through a fallback tag. The tests have not been run yet.
- **Figures:** 1609 in total, in five batches:
  - **1950s seed, 94 figures:** the majors.
  - **1960s-70s, 174 figures:** Africa and North Africa 73, Asia and the Middle East 56, West, Eastern bloc and Americas 45. Windows open mostly 1958-1980. Ten key figures who were missing open earlier: Nyerere, Ben Bella, Mujibur Rahman, Lee Kuan Yew, Ceaușescu, Mandela, Tambo, Marcos, Kim Young-sam and Kasa-Vubu.
  - **1980s-90s, 381 figures:** windows open 1979-1999.
    - Soviet successor states use their own tags with a fallback: KAZ, UKR, LIT, BYE, UZB, GEO, SLV, SER, BOS, CRO, SLO and KOS fall back to RUS, CZH or YUG.
    - Russians after 1991 use RSF with a fallback to RUS; Soviet-era figures use RUS with a fallback to RSF.
    - A second window for someone already in the pool (Havel as president, Bouteflika's return, Rabin as Prime Minister) would need a change to the existing row, because each figure has one window.

  - **Later leaders, 365 and 595 figures (two batches):** heads of state and government, party leaders and rebel leaders of 1946-2026 whom the first three batches left out (among them Arafat, Mugabe, Nakasone, Waldheim and George H. W. Bush). It includes people still active, whose window ends at 2026.1.1.
    - A former colony's figure falls back to another tag only where they could have had a career there. A spawn in a fallback tag is permanent, so metropole fallbacks are left out for CVD, SAO, SUR, EQG, FJI, OVM, MKU and GNB, and WSH falls back to MOR only. BRD falls back to RWD, because one tag can hold both at the start.
    - Figures without a fallback whose tag holds no land in 1946 (JAM, TTG, GRD, GUY, CAM, LAO, CVD, SAO and others) wait for it to exist and may never appear.
    - Coup rulers (Saleh, Eyadéma, Bouterse) stay generals until they fall, an exception to the rule below.

  Count with `grep -vc "^#" tools/figure_pool/figures.tsv` (the result includes the blank lines between batches). Windows are judgement calls: from when the person could plausibly enter national politics or top command, to their retirement, fall or death. A general's window ends when they leave military command (Dayan, Rabin). Cultures missing in the mod use stand-ins, noted per row (Kikuyu and Ganda use `hutu`, Xhosa `zulu`, Luo, Kalenjin and Acholi `nilotes`, Tigray `amhara`, Rwandan Tutsi `hutu`).
- **Conventions:**
  - `build.py` stops on an ideology that can never lead the figure's IG (the `CANNOT_LEAD` table). Update the table when an ideology's `interest_group_leader_trigger` changes. Conditions on laws or technology are not checked: `theo` outside Devout needs a theocracy, `ml` and `neocomm` in Bureaucrats need communist-state laws, and `auth` is closed to Trade Unions after `academia` and to Petty Bourgeoisie after `terrestrial_broadcasting`.
  - Vanilla's name keys sometimes carry another language's accents. The `PLAIN` table in `build.py` gives such a name its own `_cwp` key.
  - Pick an IG and ideology that passes the ideology's IG-leader trigger, so the figure is a valid leader if the simulation picks them. Imre Nagy is in Agrarian Communities with `moderate`, because Marxist-Leninist leaders cannot lead that IG.
  - Use a window rather than a forced date.
  - Keep 1946-roster people out of the pool, including people added to the roster on other branches (Lemass and Fidel Velázquez were removed here for that reason).
  - A figure who did not want office (dissidents, clergy) is an agitator, not a politician.
- **Next:**
  - Add more countries and decades from Wikidata (heads of government, party leaders, union leaders and generals by country and decade, with birth dates and party), mapped with the table above and checked by hand.
  - Consider vanilla's `interest_group_leader_usage` blocks on the same templates if the engine should draw them directly when it needs a new leader.
- **Caution:** regenerate in order: `tools/character_roster/gen.py --write`, then `tools/figure_pool/build.py`. Never put the same person in both the 1946 roster and the pool.

**Home states of the pool (2026-12-23).** `tools/figure_pool/homes.tsv` gives each pool figure the state region of their birthplace, in the same format as the 1946 roster's `homes.tsv`; `build.py` writes it as `home_region`. Without a row the engine picks a random state of the country, colonies included. Birthplaces come from Wikidata (about 30 marked `memory` in the source column were filled in by hand and not looked up), matched by coordinates to `provinces.png` (the same method reproduces 95% of the roster's regions; the rest are border cases), then corrected by hand near borders. Places abroad stay as they are (Arafat in Cairo). Left random: Mohamed Hamdan Dagalo, whose birthplace is disputed. When you add a figure to `figures.tsv`, add a row here too.

## Faces (2026-12-23, the photo-based set of 2026-12-29 seen in game on 2026-12-31; the greying as a portrait modifier not yet)

`tools/portraits/faces.tsv` gives a character template a face: either a DNA entry the game already ships (Gandhi, Nehru, Jinnah, Ambedkar, Azad, Naidu, Hirohito, Mannerheim, Vargas, Du Bois), or a list of slider values. Order of work after a change: `python3 tools/portraits/faces.py`, then `tools/character_roster/gen.py --write`, then `tools/figure_pool/build.py` (pass `--vanilla <game folder>`: without it 53 name keys silently lose their `_cwp` suffix). `cwp_crown_claimants.txt` has no generator, so its `dna = ...` lines are written by hand. Deleting `faces.tsv` and rerunning the generators takes the faces out.

- **How the values are made.** Landmarks are measured on a freely available portrait of the person, the average face, head turn and smile are taken out, and the sliders are solved so that the game's own head model shows the same proportions. Hair, beard, moustache, glasses, skin and hair colour are picked by looking at the picture and mapped to pieces the game has. Only slider numbers are in the repo: no pictures, and no game models. The solver needs the vanilla head models, so it is kept outside the repo.
- **Where the looks come from.** 2,260 of 2,548 solved faces take their shape from a photo, and hair, beard, glasses, build and skin tone were noted from the same photo. When the photo shows the person 12 or more years away from the height of their career, hair, beard and glasses follow general knowledge instead. The other 288 have no usable photo: the shape comes from the game's own range for the culture's ethnicity plus a fixed variation per person, and the rest from general knowledge (not checked) or plain defaults. Skin tones without a color photo follow a table per culture where the game's ethnicity range is far off for the political leaders (Latin America, Eastern Europe, Bengal, Nepal); Bengalis and Nepalis use the Indian face range, although the mod's `bengali` culture is set to `asian`. To correct someone, edit their row in `faces.tsv`; a later run of the outside solver rewrites the file, so tell its owner too.
- **Beards.** The smallest full beards of the game are still bushy, so a short dark beard is heavy stubble (`stubble_full` 235). Short grey beards use a real piece, because painted stubble shows dark in the preview, and come out fuller than in life. Women who end up grey or white with short hair wear the parted bun: the texture of the short cuts is yellow.
- **DNA values.** 0 to 255 per gene, 127 neutral for shape genes. Hair, beards, moustaches and glasses choose a piece by its share of the template's weights, so a value always names one piece. Decal genes (stubble, frown, crow's feet) are off at 0. The three colour genes are x, y positions in the palettes under `gfx/portraits`.
- **Hair color and greying (2026-12-31, untested in game).** The DNA holds the color a person had before going grey, because most of these leaders are young in 1946 and the photos are late. Greying is a gene of our own, `cwp_greying` in `common/genes/cwp_genes_greying.txt`: template `cwp_grey_mid_by_60` greys from 40 to 60, and light, mid, strong or full says how much light it adds (salt and pepper or grey blond, grey, light grey, white). `faces.py` writes who gets which template to `gfx/portraits/portrait_modifiers/cwp_greying.txt`; historical characters in no list get `cwp_grey_mid_by_70`. **A gene of our own must sit under `special_genes`, which are not part of a character's DNA.** As an ordinary gene in the DNA it logged "Persistent portrait info missing gene" for all 643 stored DNA files, and it changes the set of genes that saved characters were stored with. When the photo shows grey hair, the greying is complete at the round age nearest the photo; dark hair in a photo before 62 turns grey about 20 years later; dark hair at 62 or more stays. The own color of about 200 well-known people was set from general knowledge, the rest get a likely color for their culture. The faces use `gene_age = no_aging`, because vanilla's `old_1` turns all hair white from about 50; wrinkles have their own genes.
- **Known limits.** The ten people on vanilla DNA still go white with age. The game has no thick-framed modern spectacles and few short modern haircuts. No woman gets `hair_portuguese_01` (tall skulls show through and look bald) or `female_hair_european_03` (bare forehead).
- **Skin and hair look lighter in the game than in the palette.** Skin is roughly the square root of it, so dark skin needs a `skin_color` y of 190 or more. Hair at y 76 shows as white, at 128 to 140 as light grey, and brown at 209 as light brown; even the blackest hair keeps a grey sheen.
- **Size.** About 7 KB of text per face, 18 MB for all 2,558 characters (1.5 MB compressed), so the generated files are split by the first letter of the tag.
- **The hairstyle fallback.** `cwp_hairstyles.txt` used to overwrite the hair of every historical character, because its fallback was a `replace` entry. It is now an `add` entry like vanilla's. Historical characters without a row in `faces.tsv` get the hair of their ethnicity, which can look Victorian, so that change should land together with faces for everyone.
- **Names.** Han, Min, Cantonese, Yi, Manchu, Korean, Japanese and Vietnamese cultures have `name_format = last_first`, as in vanilla: write given name and family name in their own columns. Someone known by a fixed order (Bao Dai, Alberto Fujimori, Martin Lee) has `Blank_Name` as given name and the whole name in the family column.
- `dna_juan_iii_de_borbon` in vanilla is the 19th century Carlist claimant, not the Count of Barcelona.

## Source check (2026-11-17)

Research agents checked everything against Wikipedia and Wikidata. The bulk APIs were often rate-limited, and nobody worked around the limit, so some rows were checked from biography knowledge only.

- **Pool, 1950s seed (94):** two independent checks. Corrected: Khomeini's birth (1900.5.17, from his birth certificate), Naguib's birth, Chen Cheng's birth, Amer's death; Indira Gandhi's culture (`kashmiri`); Bhutto's religion (`shiite`); end dates for Kim Dae-jung, Le Pen, Goulart, Kishi, Tanaka and Meir; Dayan and Rabin end as generals when they left the Chief of Staff post; Hua Guofeng's window opens 1969 and Jiang Qing's 1964.
- **Pool, 1960s-70s (174):** dates checked against Wikidata when the rows were written. Six are approximate and their notes say so (Balewa, Odinga, Wang Hongwen, Idi Amin, Kasa-Vubu, Salah Jadid).
- **1946 roster extension (373 rows):**
  - Birth dates: about 30 corrected, mostly Old Style dates or off by a few days, and Razmara's and Kashani's year-only dates filled in.
  - Religion and culture: Byrnes, Dehler and Coposu's religions corrected; Kaganovich is now `ashkenazi`.
  - 1946 posts: Jovanović was Yugoslav Chief of Staff, so he now leads the armed forces instead of Popović. Baumgartner was CSU in 1946, Oud was PvdA, and Shimomura was a former Army Minister. Covelli, Spaatz, Sturdee, Spoor, Khuang and Chin Peng took their posts later in 1946-47; their notes say so.
- **Pool, 1980s-90s (381):** dates are from Wikidata, with Wikipedia used where they conflict. Wikidata lists a number of deaths in 2025-26 (for example Khamenei, Jospin, Mladić, Zhu Rongji and Cuauhtémoc Cárdenas). Only six were spot-checked against the news, and the others (Süssmuth, Balladur, Bossi, Jesse Jackson, Zeroual, Cheney, Kim Yong-nam, Murayama) were not. A death date only closes a window, so an error there changes little. Rows marked unverified or approximate: al-Douri's death and Chen Shui-bian's birth are unverified; Kony, Ochoa and Mullah Omar have year-only births and Liu Huaqing a month-only one; the births of Khaleda Zia, Öcalan, Noriega and Hau Pei-tsun are disputed.
- **1946 roster, batch 5 (92 rows):** dates are checked against Wikidata and Wikipedia. Seven births are year-only (Omurtak, Ülgen, Koraltan, Saka, Sertel, Mohuczy, Than Tun) and six have conflicting sources (Lemonnier, Palacios, Körner, Numan, Shah Mahmud Khan, Regalado). Each such row's note says so.
- **Pool, later leaders, first batch (365, checked 2026-12-23):** each person's Wikipedia page was read for birth, death, offices and party. Notes say where dates differ between sources or only a year is known. Existing rows changed: Kishi, Sato, Ikeda, Takeshita, Thaksin, Lebed and Ante Marković had ideologies that can never lead their IG.
- **Pool, later leaders, second batch (595, checked 2026-12-23):** each person was matched to their Wikidata entry by name and birth date (or by name where the draft date was wrong), then dates, offices and party were compared. About 70 rows were corrected. Where only the day differs, the row uses one of the two dates and the note says so. End dates for people active in 2026 follow Wikidata and news headlines.
  - Known mismatches, kept: some ideologies carry a `country_trigger` (which only steers new leaders) that the country may not meet at arrival, for example those of Nimeiry, al-Sallal, Abd al-Salam Arif, Mulele, Babu, Pol Pot and Aristides Pereira.
- **Still unverified:**
  - Sforza's and William Green's birth dates (the sources conflict).
  - The 1946 roster's original 461 rows beyond the governor and ruler corrections already applied.
  - About 250 of the 1946 extension rows, which were checked from memory, not by live lookup.
  - Cultures: no Tswana for Kotane, no Urdu-speaking culture for the Nizam, Chin Peng's and Tan Cheng Lock's dialect group, and Solon Low (the mod has no Mormon religion).
  - Notes: Messali Hadj's and Ferhat Abbas's release dates, and Ben Youssef's Neo Destour post.

## Requests for other threads

- **History (done, start-legitimacy audit):** the 1946 ruling IGs are set per country and the head of government leads the strongest of them; see [start-governments.md](start-governments.md) for the rule and the per-country sets.
- **Leader placement rule (Jack, 6 Dec 2026), every country:** where the real head of government's own IG lacks the clout to rule under the start laws, he is put in the IG that does hold power (parliamentary types: the strongest IG of the ruling set, which the engine seats; presidential: an IG of a ruling set holding at least half the clout), with an ideology that stands for what he historically represented. The ideology must pass the ideology's `interest_group_leader_trigger` for that IG (`gen.py` errors otherwise); it need not be in the IG's `character_ideologies`, which is the pool for generated leaders (`gen.py` only warns). Vanilla does the same: about 200 of its 474 scripted IG leaders carry an ideology outside their IG's list, and the round-2 probe kept such leaders' ideologies with no error logged (Sudirman, ethno-nationalist, Armed Forces). So Sukarno (ethno-nationalist, Devout), de Valera (sovereignist, Trade Unions), İnönü (authoritarian, Rural Folk) and Qazi Muhammad (ethno-nationalist, Petty Bourgeoisie) keep the ideology of the group they stood for. İnönü cannot be Petty Bourgeoisie + Kemalist: Petty Bourgeoisie hold 10% of start clout, so he could not lead the strongest ruling IG. The politics are not bent to seat his historical IG. The IG's previous roster leader stays as a character without the `L` role. Moves made: IDS Sukarno `ig_devout` (ethno-nationalist; Natsir no longer leader; round 3 had him in Landowners), IRE de Valera `ig_trade_unions` (sovereignist), SWI Kobelt `ig_petty_bourgeoisie` (social liberal) and DEN Kristensen `ig_petty_bourgeoisie` (moderate), both back in their round-2 IG since round 3b, FIN Paasikivi `ig_trade_unions` (moderate), AUS Figl `ig_trade_unions` (Christian democrat; Renner no longer leader), CAN Mackenzie King `ig_trade_unions` (reformer), NZL Fraser `ig_petty_bourgeoisie` (social liberal), PER Hakimi `ig_devout` (round 3b; Kashani no longer leader), SAF Smuts `ig_devout` (moderate), MTB Huggins `ig_rural_folk` (moderate), TUR İnönü `ig_rural_folk` (authoritarian; Kemalist is not valid for Rural Folk), KUR Qazi Muhammad `ig_petty_bourgeoisie`, XIN Elihan Töre `ig_bureaucrats` (ethno-nationalist; round 3b), FRA de Gaulle `ig_rural_folk` (reformer; Coty no longer leader), GRE Sofoulis `ig_devout` (moderate), LUX Dupong `ig_trade_unions` (moderate; Rasquin no longer leader), PEU Bustamante `ig_devout` (Christian democrat). Displaced IG leaders: Natsir, Norton, Coldwell, Pekkala, Kashani, Coty, Rasquin, Renner.
- **History:** EWE (French Togo) has no country history, so it starts with no laws.
- **Turkey and Liberia:** Turkey (parliamentary republic, oligarchy, professional army) and Liberia (presidential republic, oligarchy, professional army) become `gov_junta`, which is dictatorial, if Defense is the strongest IG in government. Liberia's scripted ruler Tubman is an IG leader and would then log the dictatorial error.
- **Politics:** the ideology gaps above.
