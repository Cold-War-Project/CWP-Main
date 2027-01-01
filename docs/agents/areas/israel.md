# Area notes: Israel (`cwp_isr_`)

Built 18 Dec 2026 from the judged build spec (plan B base with plan A's `on_become_independent` hook, Uganda site, Birobidzhan as a co-equal Soviet choice and Arab war-leader list). Background: eight long runs (AARs 10-15 and earlier) in which Israel never formed; Britain released Palestine whole or made it English-primary, and in AAR 14 Jewish characters ruled an Arab Palestine through the figure pool's PAL fallback.

## The rule this area breaks, on purpose

**Israel is a recorded exception to the no-scripted-history rule** (Jack, 18 Dec 2026: "let's record this as an exception to the scripted history rule, because otherwise it's just not going to work"). The Palestine Question entry may railroad: it creates the Jewish state by script, at the latest when a backstop date runs out. Also recorded in [instruction-changes.md](../instruction-changes.md). Every other project rule applies: JE costs (influence for diplomacy, authority/bureaucracy for administration, money as a timed share of weekly revenue through `cwp_cost_s/m/l`), loc style, war support only through `war_support_from_journal_entries`, no DLC.

Defaults taken for Jack's three open questions: no Arab population transfer or refugee flight is scripted (the engine's war devastation and migration decide; Jewish immigration waves are scripted since the nation-building build, below); Israel gets a claim on `STATE_PALESTINE` when it is founded (Jerusalem's ~110,000 Jews stay in the Arab rump by the map rule); the Suriname state is named "Freeland".

## Cultures

`israelite` is gone. Palestine's Jews are vanilla `ashkenazi` and `sephardic`: coast 430,000 / 107,792, Jerusalem hills 72,000 / 38,258 (estimate: about 78/22 on the coast from the 1948 census share of Sephardi and Mizrahi Jews, 65/35 in Jerusalem for the Old Yishuv; totals unchanged). `STATE_COASTAL_PLAIN` is an ashkenazi and sephardic homeland (and Arab); `STATE_PALESTINE` is Arab only. Ashkenazi and sephardic fervor 15 (Yishuv). ISR's cultures are `{ ashkenazi sephardic }`. The figure pool's ISR rows no longer fall back to PAL, so no Israeli figure spawns in Arab Palestine. `STATE_PALESTINE_jewish` ("Judea and Samaria") reads the owner's primary culture. Ashkenazi pops exist across Europe, the USSR and the USA; without a homeland there and under 10% everywhere, no movement should form outside Palestine (check in the first AAR).

## The economy (24 Dec 2026, not run in game)

**What was wrong** (computer-only run of the test build 5a096d598, saves of 1950.1.1 and 1958.2.1). Israel: GDP 0.83M and 0.91M, 43% and 59% of its workforce unemployed, no university, no construction sector, hardly any industry beyond that of 1946. The two saves show two states: a revolution took over the tag in March 1957.

- **Leaving Britain's market.** In July 1946 Palestine is in the British market; in 1950 Israel is alone in its own. Steelworks, cement, paper, chemicals, refinery and hydro power, which sold about 13.4k a week in 1946, stand almost without workers in 1950 (sales about 50). Whether inputs or buyers are missing is not established. **Not fixed here**: it is a matter of trade for every new country (economy branch).
- **Default laws.** `create_country` gave it theocracy, traditionalism, a state religion and consumption taxes alone: no income tax. It took in 3.8k a week in 1950, where Palestine took in 10.8k in July 1946.
- **Debt of the first two years.** A deficit of 2.2k and then 13.3k a week (yearly averages) left a debt of 0.42 of the credit limit in 1950, with `construction_paused` set. What was bought with it is not traced; not a war, for that ended within days ("The war that lasted days" below). The vanilla AI pauses public construction at 0.40 and resumes at 0.20 (vanilla defines `CONSTRUCTION_DEBT_PAUSE`, `CONSTRUCTION_DEBT_RESUME`).
- **Twice the immigration.** 1.81M people of Jewish religion in January 1950, against a target of about 0.99M (`cwp_isr_jewish_target`). Nearly every Western country counted as one that drives its Jews out ("Sources" below), and so did Romania, Poland and Hungary, at the 0.9 share.
- **After the revolution.** The 1958 state has an income tax but pays old-age pensions: 12.9k of the 16.1k it spends a week, against an income of 8.4k.
- **1946.** Both offices stood in Jerusalem, and Palestine had no university. All of Palestine made 1.7M to 1.9M in 1946 (0.90 to 1.03 a head).

**What changed.** `cwp_isr_founding_laws`, for a newly created Israel only (`cwp_isr_proclaim`, `cwp_isr_found_alt`); the narrower `cwp_isr_exclusionary`; no new wave asked for above 115% of the target, except of countries that push their Jews out (the selective immigration of 1951-53); and in `common/history/buildings/08_middle_east.txt`:

| | before | now | source |
|---|---|---|---|
| University, Haifa | 0 | 1 | Technion, 680 students in 1948 (Wikipedia, "History of the Technion") |
| University, Jerusalem | 0 | 1 | Hebrew University, about 1,000 students in 1947/48 (Encyclopaedia Judaica). Stays with the Arab rump by the map rule |
| Offices | Jerusalem 2 | Jerusalem 1, coast 1 | same total; each half of the partition starts with one |
| Food industry | 1 | 3 | see below |
| Tool workshops | 1 | 2 | see below |

A university level is the scale of Syria and Greece (1 each).

| Law at the founding | source |
|---|---|
| `law_universal_suffrage` | every adult voted for the Constituent Assembly, January 1949 |
| `law_freedom_of_conscience` | Declaration of Independence, 14 May 1948 |
| `law_interventionism` | government "managed but not planned" the economy; public sector and Histadrut about a fifth of the domestic product each (NBER, chapter c4556) |
| `law_graduated_taxation` | progressive income tax of the State Council, 18 Sept 1948 (JTA, 19 Sept 1948) |
| `law_public_schools` | the Vaad Leumi's schools; Compulsory Education Law of 1949 |
| `law_right_to_associate` | the Histadrut, 1920 |

**Target for 1946.** Maddison gives Israel 2,817 and the West Bank and Gaza 949 dollars of 1990 a head in 1950. Weighted by the 1946 history (648,000 Jews, 1.28M others) that is about 1,580 a head, or 3.3M after the start rule's / 0.92. The added industry closes only a small part of the gap (estimate: 0.2M). Its scale is a judgment: UNSCOP's index of industrial employment stood at 221 in 1945 (1939 = 100), JTA counted 42,000 industrial workers in 1942, and food and metal goods are branches that a Palcor report of February 1945 names as growing and that sell at 0.7 to 0.8 of base price in the 1946 saves. Services, citrus and electricity sell at a quarter to a half of base price there, so more of them would add little.

**Left alone, on purpose.** No construction sector: the start rule gives none under 4M of GDP. No women's suffrage law, though women voted in January 1949: it adds 20 points to the workforce ratio of a country short of jobs ([workforce.md](workforce.md)). No social security: paid to 825,000 unemployed, it cost 12.9k of 16.1k a week in 1958. Import controls stay `law_mercantilism`. The capital that built the real Israel (an import surplus of about 43% of GNP in 1950-51, NBER) has no counterpart in the game.

**To check in a run.** January 1950: about 1M to 1.2M people of Jewish religion, income tax above 0, a university on the coast. By about 1952 `construction_paused` gone. 1958: GDP well above the 0.9M of this run; how far is unknown. Israel still has no construction sector and only about 5 points of construction a week, and Lebanon, unpaused and with as little, went only from 0.98M to 1.33M between 1950 and 1958. If Israel stays near that, the next lever is trade and construction for small new countries in general, not Israel.

### The first years in two runs (24 Dec 2026; the fixes were not run in game)

Runs 5a096d598 and 60269e37e, read from the saves:

- **Founded in month 11 and month 12**, about 18 months early. The AI holder pressed "Refer the Mandate to the UN" at once (`ai_chance` 20 a month, 80 from 1947), the committee reports after 5 to 7 months and the countdown is 6. Now the AI decides by a monthly roll in the entry's pulse (`cwp_isr_ai_refer_monthly`, `cwp_isr_ai_refer_chance`), because `ai_chance` is read at an uneven pace (`ai.md`): nothing for 9 months, 5% a month to month 12, 20% from month 13, 40% from month 24. Computed, not run: referral in the middle case in month 16, founding 11 to 13 months later, so about month 28. A release of Palestine without a referral founds Israel from month 17 on (was 12); Britain referred in February 1947 and Israel was founded in May 1948. The player's timing is unchanged.
- **No brigades from 1950 to 1952.** Seven at the founding, one in September 1948, none in January 1950. The AI's peacetime target is one barracks level per 1.5M of GDP; the floor of one brigade (proxy wars branch) starts at 0.8M, and Israel had 0.68M to 0.83M. `cwp_isr_army_floor_monthly` now sets `cwp_army_floor` (see `military.md`) to `cwp_isr_standing_brigades`: 1, 2 from 1.5M of GDP, 1 more at border tension 60 or higher, while an Arab neighbor is less than cordial. Kept small because a brigade costs roughly 400 to 1,000 a week of an income of about 4,700.
- **Plants idle in 1950.** (a) One steelworks level made about 125 steel for a market that buys about 15, so it sold at a quarter of the base price and closed. It came from the start audit's steel recipe carry, and the country had no such mill: the first blast furnaces, near Acre, were lit in December 1956 (JTA). Removed from the 1946 history. (b) First deliveries (economy branch 2q9vza) brought one lot of a missing input, 10 iron, far under half of the orders, where the shortage penalty still applies. Fix as a patch for that branch (60% of the orders).
- **Also seen:** the AI built a naval fortification in April 1947 for about 900 a week, a fifth of the state's income. Not changed.

**To check in a run.** Founding between late 1947 and mid-1948; at least one Israeli barracks in January 1950 and 1952; no steelworks in Israel before the 1950s; the tool, chemical and paper plants staffed in January 1950; the shipyard gets steel, which Israel now has to import; a lost barracks is rebuilt (the AI may have paused construction, and the floor is off in default).

## Chapters (24 Dec 2026)

Israel's stories run on the shared chapter tools ([chapter-tools.md](chapter-tools.md)); the logic is in `cwp_isr_chapter_effects.txt` and `cwp_isr_chapter_triggers.txt`. Four entries became three, and a button is visible only in the chapter where it can be used.

| Entry, `SIT` | Chapter | Moves on when |
|---|---|---|
| The Palestine Question, `isr_pq` | `revolt` | referred to the UN: `committee`; end of the Mandate announced: `withdrawal` |
| | `committee` | the committee has reported: `revolt` or `withdrawal` |
| | `withdrawal` | the Jewish state is proclaimed (ending) |
| Ingathering of the Exiles, `isr_in` | `gates` | a transit camp stands: `camps`; doubled and settled for 12 months: ending `gathered` |
| | `camps` | camps gone and newcomers at work for 3 months: `gates` |
| Border Security, `isr_bs` | `lines` | a war: `war`; every neighboring Arab state cordial: `talks` |
| | `war` | the armistice (three calm months): `lines` or `talks` |
| | `talks` | a neighbor no longer cordial: `lines`; ten years after the last war: ending `peace` |

Border Security now opens only for an Israel in Palestine, needs at least one Arab neighbor for its ending (without one the old test passed at once), and opens again at the next war after a peace. The pointers follow the globals and variables below; nothing else reads them.

To check in game: the chapter changes in each status line; the entry's height with only the usable buttons; that the entry opens again after its ending.

## `je_cwp_isr_mandate` "The Palestine Question"

Files: `common/journal_entries/cwp_isr.txt`, `scripted_buttons/cwp_isr_buttons.txt`, `scripted_effects/cwp_isr_effects.txt` (variable contract in its header), `scripted_triggers/cwp_isr_triggers.txt`, `static_modifiers/cwp_isr_modifiers.txt`, `script_values/cwp_isr_values.txt`, `on_actions/cwp_isr_on_actions.txt`, `events/cwp_mena/cwp_isr_events.txt` (namespace `cwp_isr`), `localization/english/cwp/mena/cwp_isr_l_english.yml`. Group `je_group_cwp_decolonization`. Pattern: pressure with a cost (9) plus buttons (3) and map colouring (8); no bar.

- **Seed and holder.** The seed is the `STATE_COASTAL_PLAIN` state not owned by a Jewish state (ashkenazi or sephardic primary), largest population; the holder is its owner's top overlord, or the owner. Kept in globals (`cwp_isr_seed`, `cwp_isr_seed_owner`, `cwp_isr_holder`) by the global monthly pulse. Nothing reads PAL's tag or primary culture.
- **Opens** at game start and on any later month: no Jewish state on the coast, not founded or closed, Jews 15% or more of the seed, the holder lacks the entry. Sets `cwp_isr_case` on the seed owner (permanent; read by the partition tracker and decolonization), the backstop if unset, and fires `cwp_isr.1` a week later.
- **Months, not dates.** `global_var:cwp_isr_month` counts months from 1946.1. The backstop is month 36 (1949.1.1); the garrison button, `cwp_isr.3` c and `cwp_isr.8` b each push it 12 months, all capped at month 53 (1950.6.1). The tooltip shows months left (`cwp_isr_backstop_months_left`), not a date (deviation from the spec's "By [date]": a date cannot be stored in a variable).
- **Pressure.** While the holder rules the seed and has not announced the end of the Mandate: `cwp_isr_security_cost` at `cwp_cost_s`, `cwp_cost_m` once the entry has been open 24 months.
- **Buttons** (holder): Refer the Mandate to the UN (UN member, the seed is a dependency, once; influence -10% 12 m; +10 relations USA and RUS; `cwp_isr.3` in 150, 180 or 210 days); Enforce the White Paper (a standing stance, toggle button, `cwp_stance_isr_white_paper`: `cwp_cost_s` renewed monthly while in force; the seed owner carries `cwp_isr_white_paper` (migration pull and mass-migration attraction -50%) with no duration; the first adoption gives +15 relations with every independent Arab state and Jewish fervor target x2 for a year; it ends with the Mandate, default or the player; the AI drops it once the UN committee has reported; `cwp_isr.1` b applies the same modifier for 12 months and the stance replaces it, so ending the stance early also removes what is left of the event's year; the White Paper now lasts to the end of the Mandate, as the 1939 policy did); Admit the Displaced Persons (once; authority -5% 12 m; +20 relations USA; 100,000 ashkenazi pops on the seed, one lump); Reinforce the Garrison (twice, `cwp-grind-ok`: a capped one-shot; `cwp_cost_m` 12 m; unit defense +10% 12 m; backstop +12 m, capped). No button ends the Mandate (no-duplicate-button rule, 18 Dec): the vanilla way is releasing the subject, read by hook D below; the events `.3` a/b and `.8` a (event choices) start the countdown. AI: the holder ends it by release or by `.3`/`.8`; the backstop still guarantees a proclamation. The JE description says "Releasing [dependency] ends the Mandate".
- **Events:** `.1` the question (a negotiate: influence -5% 6 m; b White Paper free for a year); `.3` the committee reports (a lay down: countdown 6; b partition plan: countdown 6 and +30 relations with Israel at the proclamation; c remain: backstop +12); `.8` untenable (backstop reached, no countdown: a countdown 3; b stay: backstop +12 once, then the proclamation comes at the new backstop whatever happens); `.9` hidden wrapper of `cwp_isr_proclaim` (debug).
- **Railroad.** A countdown proclaims at 0 (recognized). Otherwise month 53 proclaims whatever the holder does, and so does the backstop after `.8` b (unrecognized, sovereign = the seed's former owner, through `cwp_recognition_mark_unrecognized`, which gives it claims). A seed owner at war waits up to 24 months past the backstop. A failed creation waits a month (`cwp_isr_retry`).
- **Holder hand-over (review fixes).** When the entry moves to a new holder (tick hand-over, invalid outcome, re-open) `cwp_isr_reset_holder_state` clears `cwp_isr_withdrawn`, `_countdown`, `_consent`, `_referred`, `_reported` and `_untenable_sent`. A new independent owner proclaims only if `cwp_isr_may_proclaim` and no `cwp_isr_retry` (case H: otherwise it waits, up to 24 months past the backstop). Consent (recognition) is set by `cwp_isr_start_countdown` only when the seed owner is the holder's subject; `cwp_isr.8` a requires `cwp_isr_seed_is_dependency`. The war leader is the independent rump only if the seed owner was independent when `cwp_isr_proclaim` began (global `cwp_isr_from_was_independent`, cleared after the pick), so a normal-path PAL, made independent by the proclamation, does not lead. `cwp_isr_founded` is set as soon as Israel holds the seed. `cwp_isr_east_africa_host` needs an imperialist-leaning host or no war between it and the Rift Valley's owner (no colonial-war trigger exists in the repo).
- **Release = laying down the Mandate.** `on_become_independent` (`cwp_isr_on_become_independent`) and its monthly twin (the hand-over branch of `cwp_isr_tick`, which reads the permanent `cwp_isr_case` flag on the old seed owner): when the holder's subject that owns the seed becomes independent while the entry runs AND (`cwp_isr_reported` or the entry is 17+ months old, `cwp_isr_release_ends_mandate`), set `cwp_isr_consent` and proclaim now: recognized, the independent PAL is the rump and leads the war (no negotiated-independence step).
- **Hook D (plan A), otherwise.** `on_become_independent`: a newly independent owner of the seed, not Jewish, from 1947.6.1: proclaim now, unrecognized against it (it leads the war). Before 1947.6.1, or when the coast passes to anyone else (G), the holder's entry ends (hidden invalid) and the monthly pulse reopens it for the new holder (no UN button for a non-dependency, so the backstop rules). The monthly pulse treats an independent non-Jewish conqueror of the seed the same way.
- **E** (Palestine made English-primary) has no effect: nothing reads PAL's culture. **F** (a Jewish state already holds the coast): success, no creation, the owner gets the Ingathering entry. **I** (Jews under 10% of the seed, no Israel): `cwp_isr_closed`.

### The proclamation (`cwp_isr_proclaim`)

Creates ISR on the seed (`create_country` with origin = the seed owner) or gives the seed to an existing ISR, and reads the seed's owner back. Then: independent, ashkenazi + sephardic primary, `cwp_new_state_constitution` with the holder as metropole, recognized or unrecognized as above, `cwp_former_colony`, `cwp_new_nation` (10 y decaying), `cwp_isr_haganah` (unit defense +20%, 36 m), a claim on `STATE_PALESTINE`. Every ashkenazi or sephardic character of the former owner except its ruler moves to Israel (`transfer_character`); Ben-Gurion (`PAL_david_ben_gurion`) becomes ruler, else the most popular Trade Unions politician (deviation: the spec said the oldest; `order_by = popularity` is the form used in the repo). After a withdrawal the rest of the Mandate, if still the holder's subject, gets `cwp_decolonization_negotiated_independence`. Globals `cwp_isr_founded`, `cwp_isr_site_palestine`; the holder's entry ends gold; `cwp_isr.4` to Israel, the holder and the Arab neighbours; `cwp_isr.5` to the war leader in 3 days and the other Arab neighbours in 7; Israel gets `je_cwp_isr_ingathering`. Every step writes to debug.log (`cwp_isr:`).

### The first Arab-Israeli war

`cwp_isr.5` goes to every independent Arab-primary neighbour of Israel or the rump (and the rump itself). Leader: the rump if it is an independent Arab state (D), else the first existing of EGY, EOT, SYR, IRQ, else the largest army (`army_power_projection`). a "Send the army": a claim on the coastal plain and `cwp_isr_intervener`; the first to accept that has troops (`army_power_projection` 1 or more; a player always) opens `dp_return_state` against Israel's coastal-plain state (`war = yes`; `dp_conquer_state` until 24 Dec 2026, see below), later accepters join that war on the monthly pulse (`join_war`, the NATO pattern). If nobody has opened the war, or the opener's play left no war, play or truce, the strongest waiting state opens it on the monthly pulse (`cwp_isr_retry_war`); a failed opener does not open again. AI 80, -40 imperialist-leaning or allied with the holder (a treaty with an alliance article), -30 at war. b "Stay out": -10 relations with the leader. War support (`cwp_isr_war_support`, one `add` in `war_support_from_journal_entries`): Israel +3 while it holds its capital; an intervener six months on that does not hold Israel's capital -2. `cwp_isr.7` (Israel, three months after any war with Arab states ends; repeatable, see Border Security): a sign (+10 relations with each state that fought that war) or b refuse (`cwp_isr_mobilized` unit offense +5%, `cwp_cost_s` 24 m). Peace is the engine's. A state that waited six months to join a war that never came stops waiting. War support: Israel's +3 line counts in any war with a `cwp_isr_is_arab_state` (since the nation-building build), still one `add`.

**The war that lasted days (24 Dec 2026).** The base game's `conquer_state` war goal is valid only where the attacker has no claim, and `cwp_isr_intervene` gives one just before. In the save of January 1950 (run 5a096d598) Palestine had opened the war, but a truce with Israel until 17 January 1952 dates its end to 17 January 1947, about two weeks after the founding. The monthly check never saw the war, and Lebanon and Yemen were still waiting to join it in 1958. Two faults fit that, and the save does not show which one ended it: an invalid goal, and an opener without an army (Palestine had one formation without men and no barracks in July 1946). `return_state` is the base game's goal for a claimed state, and an AI state without troops no longer opens the war. **Open:** Israel has no formation and no barracks in January 1950 either, though the founding creates seven brigades; whether they never appeared or were disbanded is unknown. **To check in a run:** the war lasts past the first month, debug.log has "a war between Israel and an Arab state begins", the late states join, Israel has seven brigades right after the founding and still has an army a year later, and Israel survives. If no state with troops accepts, there is no war. "the war play came to nothing" in debug.log means an opener failed.

## Nation-building (build spec of 18 Dec 2026: `nation-building-judged.md` in the project files)

Three entries on Israel: Ingathering (aliyah), Immigrant Absorption, Border Security. Founding (`cwp_isr_proclaim`, `cwp_isr_found_existing`, `cwp_isr_found_alt`) calls `cwp_isr_start_nation_building` (Jewish count, Ingathering, Border Security, `cwp_isr_founded_month`). Only the Palestine founding schedules the one-off arrivals `.30` (a month later) and `.31` (six months later): displaced persons and Yemenite Jews make no sense for Crimea or Surinam.

### Aliyah

- **Who counts as a Jew:** pops of Jewish religion, any culture (`cwp_isr_jewish_pop`, the `has_pop_religion = jewish` form of `cwp_mena_confessional_effects.txt`), so yemenite, hungarian and amhara Jewish pops are caught. No pops are created for Ethiopia.
- **Move effect** `cwp_isr_move_jews = { SHARE = x }` (source scope, `scope:cwp_isr_dest` saved): `move_partial_pop` with `population_ratio = SHARE` on every Jewish pop; SHARE is always a literal (tier if-chains `cwp_isr_move_tier_full` / `_half`). Moved pops keep their culture and arrive unemployed. Logs before/after counts of source and Israel (`cwp_isr move before/after`). Fallback (a) (`random_scope_pop` + `move_pop` in a `while` until the share is reached) sits commented in the effect, ready to swap; fallback (b) is described there. Destination: `cwp_isr_save_dest` (Israel's most populous state with `decree_greener_grass_campaign`, else the capital, else the largest state a reactor accident has not closed), which gets `cwp_isr_arrivals` (24 months).
- **The destination is checked again when people move** (`cwp_isr_check_dest`, 25 Dec 2026). A popup saves the state when it opens and can be answered days later. In the run of that day Israel's civil war ended in between (September 1953), the state was gone, and four Jewish pops moved into it. The log then repeats "Event target link 'state' returned an invalid object", and the game crashed in July 1961, most likely when a new state took the old one's number. The check looks for the saved state among Israel's own (`any_scope_state`), because `exists = scope:x` may stay true for a state that is gone. If it isn't there, `cwp_isr_save_dest` chooses again; the button that admits displaced persons creates nobody. Untested in game. Pops already lost in older saves stay lost: a monthly once-only repair that looped over the pops of twelve cultures did not help on the 1955 save of that run (no crash, the log lines went on), so it was taken out.
- **Scheduler** `cwp_isr_aliyah_monthly` (on `c:ISR` from `cwp_isr_after_founding` while it is a Jewish state; runs after the Ingathering entry ends): Israel's count monthly; sources (`cwp_isr_wave_category`) recounted every 9-15 months (`cwp_isr_count_fresh`, random duration so countries do not recount on one tick; pop iteration is the cost). Then one source a month: a country with `cwp_isr_gates_due` first, else the largest `cwp_isr_wave_source` without `cwp_isr_wave_cd`; it gets the cooldown (60 months) and `.40`. Nothing is asked while Israel holds `cwp_isr_wave_from` (a `.45` decision pending, 60 days at most).
- **Sources:** not Israel or a Jewish state, a capital, 20,000+ Jewish pops, and communist, capital in `geographic_region_middle_east` or `_africa`, an intervener, an ethnostate (`law_ethnostate`), or gates opened by `.36`. National supremacy and cultural exclusion counted too until 24 Dec 2026; those are the ordinary 1946 laws of Britain, France, Canada and Argentina, so they were asked, at the 0.9 share. France, the Benelux, the USA and Britain are none of these.
- **Tiers** (`cwp_isr_set_tier` at `.40` a; `cwp_isr_pending_tier` on the source): 4 high 0.9 (under 60k, or intervener / at war with Israel / exclusionary), 3 pent-up 0.6 (2+ refusals or gates opened), 1 low 0.15 (communist with 500k+), else 2 mid 0.3. Israel above 1.15 x `cwp_isr_jewish_target` drops one tier; below 0.85 x, a source under `cwp_isr_visa_boost` rises one. Target: piecewise linear on `cwp_isr_month` (650k to 28, 1.40M at 72, 1.91M at 168, 2.58M at 288, 3.28M at 408, 3.95M at 528, then +6,000 a month; CBS series, rounded, to be checked).
- **Events:** `.40` Emigration to Israel (source; a permits: tier, `cwp_isr_wave_open` 24 m, +15 ISR, +10 USA, `.45`; a also clears `cwp_isr_refusals` and `cwp_isr_gates_opened`, so the pent-up tier is used once; b close: `cwp_isr_refusals` +1, `.46`; AI a 50, +40 push, +30 non-communist, factor 0.3 communist 500k+, +40 that and cordial with the USA while Israel runs the Soviet Jewry campaign, factor 0.5 closed borders, factor 0.5 at war with Israel (factors, so the weight never goes negative), +50 exit visas paid, +200 late fallback: a communist 500k+ state from month 516 if none has let a wave go). `.45` Aliyah from [source] (a all now, `cwp_cost_s` 12 m; b in stages: half the share now, `.47` moves the same ratio of those left a year later, about 70% instead of 90% for the high tier; both add Immigrant Absorption). `.46` [source] Closes Its Borders (a UN: influence -5% 6 m, source -10, USA +5; b wait). `.47` hidden second stage (also the displaced persons' second half). `.30` The Displaced Persons Camps (150,000 Ashkenazi `create_pop`, 60,000 after the Mandate's Admit the Displaced Persons; a now `cwp_cost_s` 12 m; b half now, half in a year, free). `.31` The Jews of Yemen (move 0.9 / 0.45 from Yemen, or from a STATE_YEMEN owner, with 20,000+ Jewish pops; else create 45,000 / 20,000 sephardic, the move branch only when Yemen has no `cwp_isr_wave_open` / `cwp_isr_pending_tier`; `cwp_isr_proclaim` gives Yemen `cwp_isr_wave_cd` for 7 months so the scheduler does not ask it before `.31`; a `cwp_cost_s` 12 m). `.36` The Gates Open (a watched country, communist or closed borders with 200,000+ Jews, is neither any more: `cwp_isr_gates_opened`, cooldown cleared, asked next month at pent-up; a absorption basket `cwp_cost_l` 24 m and SoL +1 on the arrivals state; b loan guarantees: influence -10% 24 m, savings `cwp_cost_s` 24 m).

- **Reactor accidents** ([reactor-accidents.md](reactor-accidents.md)): while no Israeli state is clean (`cwp_isr_has_clean_land`), no wave is asked, the airlift, visa and Soviet Jewry buttons are closed, the gates stay unannounced, `.47` waits another year and `.48` half a year, and `.30` and `.31` come later (`cwp_isr_founding_arrivals`). Without the reactor content, set the one line in `cwp_isr_land_is_clean` to `always = yes`.

### `je_cwp_isr_ingathering` "Ingathering of the Exiles" (Israel)

Native bar (pattern 11) on `var:cwp_isr_jewish_now` (`root.var:` form), goal twice the Jewish population at activation (`goal_add_value = cwp_isr_jewish_pop`); no timeout. Two chapters, see [Chapters](#chapters-24-dec-2026); ends once doubled and settled for 12 months (legitimacy +5 for 60 m, the first time only); hidden invalid if Israel stops being a Jewish state. Buttons: Law of Return (stage, unchanged); Airlift a Jewish Community (`cwp_cost_m` 24 m; once per source country, `cwp_isr_airlifted`, marked `cwp-grind-ok`; the first operation gives +10 relations USA (`cwp_isr_airlift_us_credited`); target the largest source not yet airlifted with `cwp_isr_wave_open`, refreshed monthly; `cwp_isr_airlift_source` and its USSR pick are gone); Pay for Exit Visas (target `cwp_isr_visa_from`, the largest source with a refusal; `cwp_cost_m` 12 m; +10 relations with it; `.40` again now with +50 AI and one tier up below target; once per government, `cwp_isr_visas_asked` on it, marked `cwp-grind-ok`; AI 30 x money); Campaign for Soviet Jewry (a communist state with 500k+ Jewish pops, at peace; influence -10% 24 m via `cwp_isr_soviet_campaign`; +10 USA; once per entry, `cwp_isr_soviet_campaigned` on the JE).

### The camps (a chapter of `je_cwp_isr_ingathering`; until 24 Dec 2026 the entry Immigrant Absorption)

Pattern 9 (pressure with a cost) plus 1 and 3. A later wave that fills transit camps opens the entry again (`cwp_isr_late_wave`). Monthly (`cwp_isr_absorption_monthly`): an Israeli state with `cwp_isr_arrivals` and 10%+ unemployment and no relief decree (`decree_emergency_relief`, `decree_cwp_public_housing`) gets `cwp_isr_maabarot` (SoL -2, mortality +5%), or `cwp_isr_maabarot_housing` (SoL -1) while `cwp_isr_amidar` runs; removed when unemployment is under 10% or a relief decree is in force. First camps: `.50` The Transit Camps (a free; b permanent housing, `cwp_cost_m` 12 m, `cwp_isr_amidar` 12 m). Status: camps in N states / none. Map: camps red, other arrival states orange.

| Button | Possible (+cd) | Price | Benefit | JE line |
|---|---|---|---|---|
| Transit Camps Closed (stage) | camps have opened, none remain | | legitimacy +5 24 m | |
| Austerity Ended (stage) | austerity introduced, not in force | | Trade Unions approval +2 24 m | |
| Introduce Austerity | camps, deficit or `scaled_debt` 0.25+; once per entry (`cwp_isr_tzena_used` on the JE) | `cwp_isr_tzena` bureaucracy -10%, SoL -1, 24 m | savings `cwp_cost_m` 24 m | Rations food and housing |
| Accept German Reparations | `c:GER` exists and is the FRG or not a subject, no war, relations neutral+; once, a refusal closes it (`cwp_isr_reparations_refused`) | legitimacy -5 24 m (`cwp_isr_herut_protest`) | `.51` to Germany: a sign (payer `cwp_cost_s` 60 m, +20 Israel and USA; Israel saves `cwp_cost_m` 60 m), b decline (-10); AI 60 (+20 cordial with the USA) / 40 | The German government is offered an agreement |
| Build the National Water Carrier | holds the coastal plain, at peace, 1.5M+ people; once | `cwp_cost_m` 48 m | agriculture throughput +0.15, 240 m | Our neighbors will object (global `cwp_isr_water_dispute` 36 m) |

Exit: no camps, no arrival state at 10%+ unemployment, `average_sol >= 10`, no austerity, three months in a row: back to the gates, the first time with `cwp_isr.55` (legitimacy +5 60 m). Five years in the chapter: the newcomers march (`cwp_isr.54`, once).

**Folded vanilla actions (no JE button; 18 Dec rule).** Yearly (`cwp_isr_national_values`, from `cwp_isr_after_founding`, `cwp_isr_values_cd` 9-15 m staggered): in each Israeli state with `decree_promote_national_values`, 10% of Jewish pops of other cultures take Ashkenazi (European heritage group) or Sephardi culture (`change_pop_culture`, tooltip "Promoting national values teaches newcomers Hebrew"). Arrivals go to `cwp_isr_save_dest`: the most populous Israeli state with `decree_greener_grass_campaign`, else the capital, else the largest state a reactor accident has not closed (tooltip "Newcomers settle where we run a migration campaign"); transit camps are still cleared by `decree_emergency_relief` / `decree_cwp_public_housing`.

### `je_cwp_isr_security` "Border Security" (Israel)

From the founding. Israel declares no war: the AI thread owns Arab war weights and reads the contract below. Stage: Defence Service Law (mass conscription; Armed Forces approval +2 24 m). Reserves are not a button: while any military formation is mobilized (`is_mobilized`, the game's own mobilization), `cwp_isr_reserves_monthly` (from `cwp_isr_after_founding`) keeps `cwp_isr_reserves` on Israel (unit defense +15%, mobilization speed +50%, throughput -0.05; all Arab tension -20) and removes it when none is; the JE says "Mobilizing the army calls up the reserves". Button: Found Border Settlements (an Israeli state bordering an Arab-owned state, without settlements; once per state, marked `cwp-grind-ok`; `cwp_cost_s` 24 m; there: agriculture throughput +0.05, conscription +10%, no duration; the Arab owners across get `cwp_isr_nahal`, -5 tension, 24 m). Monthly (`cwp_isr_security_monthly`): tension 60+ and at peace, at most every 36 months: `.61` The Waiting Period (a prepare to mobilize: `cwp_isr_mobilization_plans`, mobilization speed +50% 6 m, `cwp_cost_s` 6 m, via `cwp_isr_mobilization_cost`; b guarantee: influence -10% 12 m, +15 with the most prestigious cordial great power, global `cwp_isr_guarantee` 24 m; c strike first: a claim on a border state of the leader, unit offense +15% 3 m, infamy +5, USA -30, no war; AI 50/40/10). Else tension 30+, not at war with an Arab state and no `cwp_isr_raid_cd` (12 m, set when `.60` fires): 10% a month `.60` Infiltration across the Armistice Lines (source the tension leader; a reprisal: authority -5% and offense +5% 12 m, infamy +3, -20 relations, source `cwp_isr_reprisal_target` 12 m; b do not retaliate: +10 USA, SoL -1 12 m in border states facing it; no tension added). Status: at war / armies massing (60+) / raids (30+) / quiet. Map: states of countries at 60+ red, 30+ orange. Gold "peace with our neighbors" (Palestine founding only: `cwp_isr_site_palestine`; alternative sites keep the entry open): every adjacent Arab state cordial, ten years since the founding and since the last war; legitimacy +5 60 m.

**Repeated wars** (`cwp_isr_war_tracker`, global monthly): when Israel is at war with any `cwp_isr_is_arab_state` and `cwp_isr_war_active` is unset, it is set, `cwp_isr_arab_wars` +1, `cwp_isr_armistice_sent` and the last war's `cwp_isr_last_belligerent` marks are cleared. Every month at war: calm months 0, `cwp_isr_last_war_month` = now, new belligerents get `cwp_isr_in_war`, `cwp_isr_intervener`, `cwp_isr_intervener_fresh` (6 m). Three calm months: `.7` (repeatable), belligerents become `cwp_isr_last_belligerent` with `cwp_isr_after_war` (120 m), `war_active` cleared; from the second war also `.63` After the War (a withdraw for guarantees: the last belligerents -15 tension 24 m, +20 USA; b keep the buffer: unit defense +10% 24 m, USA -10).

### Variable contract for the AI thread (Arab war weights)

Read these; do not recompute. Full list in the header of `cwp_isr_effects.txt` (marked [AI]).

| Name | Kind | Meaning |
|---|---|---|
| `cwp_isr_is_arab_state`, `cwp_isr_is_jewish_state` | scripted triggers (country) | unchanged names |
| `var:cwp_isr_tension_v` | country var on each Arab state, 0-100, monthly | script value `cwp_isr_tension`: intervener +30, adjacent to Israel +15, relations under poor +20, `cwp_isr_reprisal_target` +15, `cwp_isr_after_war` +10, water dispute and adjacent +10, Israel's reserves called up -20, truce with Israel -30, relations cordial+ -40, `cwp_isr_nahal` -5, `cwp_isr_withdrawal_calm` -15, a great-power guarantee (`cwp_isr_guarantee`) -10; clamped |
| `global_var:cwp_isr_border_tension` | value | highest tension; 30 = raids, 60 = crisis |
| `global_var:cwp_isr_tension_leader` | country | the state with that tension |
| `global_var:cwp_isr_arab_wars` | value | war counter (+1 at each war's start) |
| `cwp_isr_war_active` | global flag | Israel at war with an Arab state now |
| `global_var:cwp_isr_last_war_month` | value | last month at war, on the `cwp_isr_month` count |
| `cwp_isr_intervener`, `cwp_isr_after_war` | country vars | fought Israel in any war; a war with Israel ended under 10 years ago |
| `cwp_isr_water_dispute`, `cwp_isr_guarantee` | timed global flags | water carrier built (36 m); a great power guarantees Israel (24 m) |

## Alternative sites (section 3)

The path closes (`cwp_isr_closed`) when Israel was founded and no longer exists before 1965, or in case I. Then the yearly pulse (`cwp_isr_offer_sites`) offers each eligible host its event, at most every 36 months per host, until one accepts (`cwp_isr_alt_done`) or any Jewish state exists. The new state is ISR (cultures ashkenazi/sephardic, ISR flag), recognized, a subject of the host, with an ashkenazi and sephardic homeland on its state and the Ingathering entry. Names: `dynamic_country_name` blocks under ISR in `cwp_country_names.txt` keyed on the capital's state region.

| Event | Host | Conditions | Options (AI) | Result |
|---|---|---|---|---|
| `.20` A Jewish Republic | owner of `STATE_CRIMEA` and/or `STATE_AMUR` | communist (`cwp_cw_is_communist_state`), 500k+ ashkenazi pops, at peace, no ethnostate/national supremacy, before 1965 | a In Crimea (20) / b In Birobidzhan (30) / c Refuse (50) | puppet; mass migration of ashkenazi Jews from the host; "Jewish Soviet Socialist Republic" / "Jewish Autonomous Republic" |
| `.21` The Freeland League Plan | owner of `STATE_GUAYANA` `region_state:NET` | established democracy, at peace, before 1960 | a Grant a charter (25, +10 UN member) / b Refuse (75) | protectorate; 30,000 ashkenazi pops; "Freeland" |
| `.22` The East Africa Offer | top overlord of a subject owning `STATE_RIFT_VALLEY` | at peace, before 1960 | a Offer the highlands (10) / b Refuse (90) | protectorate; 30,000 ashkenazi pops; "Jewish Colony of East Africa"; local unrest left to the engine |

The spec's "imperialist-leaning or no colonial war" condition for `.22` is checked in `cwp_isr_east_africa_host`; the host must also be at peace.

## Popup dry runs

- A popup option's effects (hidden_effect included) are evaluated for its tooltip, where a variable the option just set cannot be read back and ISR may not exist. So `cwp_isr.40` a (set_tier read its own tier back: ~2,900 errors) works through hidden `.48`; `.3` c / `.8` b (backstop push) through `.49`; the alternative-site foundings `.20` a/b, `.21` a, `.22` a through `.52` (option leaves `cwp_isr_alt_pick`). `.45` saves `cwp_isr_dest` in its immediate. Other options only set variables or read ones that exist when the popup opens.

## Hand-offs

- **Communal partition tracker** ([communal-partition.md](communal-partition.md)): skips and invalidates on `cwp_isr_case`; its israelite/ISR successor branch is gone.
- **Decolonization:** `cwp_has_own_decolonization_path` holds for a `cwp_isr_case` country while `cwp_isr_case_active` is set, so Transfer Power cannot release Palestine whole while the question runs. ISR's releasable keeps `ai_will_do = no`.

## Debug and hand checks

Console: `event cwp_isr.99 GBR` first (logs every `cwp_isr_` global, sets `cwp_isr_debug`, and, called as the overlord of the Rift Valley's owner, offers East Africa). Then: `.90` open now; `.91` referral done, report in 30 days; `.92` end of Mandate with a one-month countdown; `.93` proclaim now; `.94` the holder releases the seed owner (case D); `.95` the seed owner takes the holder's primary culture (case E); `.96` Israel annexed by its former owner (the path closes next month); `.97` offer Crimea/Birobidzhan; `.98` offer Suriname.

Staging hand checks: (0) mobilize ISR's army -> `cwp_isr_reserves` appears (gone after demobilizing); release PAL as GBR after `.91` -> recognized Israel. (1) 1946 start: no `je_cwp_partition` on PAL; `je_cwp_isr_mandate` on GBR; ashkenazi about 34% of the coast. (2) `.92` then wait: ISR from PAL on the coast, independent, recognized, Ben-Gurion transferred and ruling, ashkenazi + sephardic primary, PAL independent. (3) `.5` and the war start; war-support tooltip lines show. (4) Fresh game, `.94`: unrecognized ISR, PAL leads the war. (5) `.96` then `.97`/`.98`: alternative ISR appears with the right name. (6) No Israeli figure spawns in PAL. (7) `grep -rn israelite common events localization tools` shows only comments. Then one observer run to 1960 (Israel expected 1948-50).

Nation-building debug (gated by `.99`): `.80` clear wave cooldowns and counts, run the scheduler; `.81 <TAG>` `.40` to it now; `.82` `.30` to Israel; `.83 <TAG>` move probe: 10% of its Jewish pops to Israel's capital, logged before and after for both; `.84` `.51` to Germany; `.85 <TAG>` tension 80 on it, then `.61`; `.86 <TAG>` `.60` with it as the source; `.87` log Israel's count and goal, the target, each source's count, last tier and refusals, each Arab state's tension, the war counter; `.88 <TAG>` drops closed borders (tests `.36` next month).

Nation-building hand checks: (1) `.93` then `.83 IRQ`: Iraq's Jewish pops fall about 10%, Israel's rise by the same, the pops land unemployed in the capital (debug.log `cwp_isr move before/after`). If this fails, swap to fallback (a) in `cwp_isr_move_jews` before anything else. (2) `.82`: 150,000 Ashkenazi on the coast; Immigrant Absorption opens. (3) `.81 ROM`: the wave chain; the tier is logged; both `.45` options work. (4) 10% unemployment gives the camp modifier; emergency relief removes it. (5) The Ingathering bar shows the Jewish population. (6) `.85`: map colours, status line, `.61` options. (7) Observer run to 1960: Jewish population within 15% of target (1.4M 1952, 1.9M 1960); wave sizes logged; no source asked twice within five years; `cwp_isr_arab_wars` counts.

## Unverified until launch

- `add_journal_entry` and `trigger_event` (7 days) from `on_game_started` (no root; inside `global_var:` scopes).
- `create_country` with origin = a subject: whether ISR comes out as a subject (handled with `make_independent`) and which laws it inherits; `create_country` with a saved state scope.
- `transfer_character` of IG leaders, and `set_character_as_ruler` right after; `has_template` on a transferred character; `is_ruler_of_own_country` as the ruler filter.
- `create_diplomatic_play` with `type = dp_return_state`, `war = yes`, `target_state = s:STATE_COASTAL_PLAIN.region_state:ISR` from an event option (the play's `possible` may block it: `aggressive_diplomatic_plays_permitted`, relations blockers); whether the play starts as a war at once; `join_war` of late accepters.
- The string-function values `"culture_percent_state(cu:ashkenazi)"` / `"culture_percent_country(cu:ashkenazi)"` with a literal culture (vanilla uses the state form; the country form only with `scope:`).
- `global_var:x >= global_var:y` and `global_var:x >= { value = global_var:y add = 24 }` comparisons; `set_global_variable` with `days`.
- `goal_add_value = { value = total_population }` (should be evaluated once at activation, so the goal is twice the founding population).
- `create_mass_migration` from an event option and from a button (eligibility checked first); `create_pop` without `pop_type`/`religion` in an effect.
- `create_diplomatic_pact` `type = puppet` / `protectorate` right after `create_country` and `make_independent`.
- `[GetPlayer.MakeScope.Var('cwp_isr_airlift_from').GetCountry.GetName]` and `[GetPlayer.MakeScope.ScriptValue('cwp_isr_backstop_months_left')|0]` in button and outcome tooltips.
- `any_war_participant` on `scope:war` in the war-support value; `any_scope_treaty = { binds = ... any_scope_article = { has_type = alliance } }` in an AI weight.
- The `.f` quotation from the White Paper of 1939 and the opening line of the Declaration of Establishment: checked from memory, not against a source text.
- No Ashkenazi movement forms outside Palestine (no homeland elsewhere, under 10% of every country).
- Nation-building: `move_partial_pop` with `population_ratio` (engine docs only, no use in the repo; hand check 1, fallback (a) written and commented in `cwp_isr_move_jews`).
- A country entry opened again after it has concluded (Ingathering, Border Security): the coup entry does this in every run, a contextless entry cannot (probe P1).
- `current_value = { value = root.var:cwp_isr_jewish_now }` with `goal_add_value = { value = cwp_isr_jewish_pop }` (a script value evaluated once at activation); a JE `immediate` setting the variable before the bar is first read.
- Data functions in `debug_log` strings (`[THIS.GetCountry.MakeScope.Var('...').GetValue|0]`, `GetGlobalVariable`).
- `has_discrimination_trait_group = heritage_group_european` on a pop's culture (the Ulpan split; form from `00_political_movement_pop_support.txt`).
- `"relations(c:ISR)"` comparisons from an Arab state's scope inside a script value and an event `ordered_country`; `order_by = prestige`.
- `military_formation_mobilization_speed_mult` and `building_throughput_add` in a country static modifier (no mod use of the first).
- `set_variable` on a state (`cwp_isr_arrivals`) on a state variable.
- `[ROOT.GetCountry.MakeScope.Var('cwp_isr_camp_count').GetValue|0]` in a button tooltip and a status line.
- Pop cost: Jewish pops of every source country are counted by iterating pops, once a year per source plus Israel monthly. Check the monthly tick in the observer run.

## Not built or changed from the spec

Nation-building (build spec of 18 Dec 2026):
- `.45` a uses `cwp_isr_wave_cost`, not the airlift button's `cwp_isr_airlift_cost`, so a wave does not block the airlift button for a year. Two waves within 12 months refresh one cost modifier instead of stacking it.
- `.30` and `.31` are scheduled only for the Palestine founding, not for alternative sites.
- `.36` b's savings need `cwp_save_s_24m_tt`, a second new key in `cwp_event_choices_l_english.yml` beside `cwp_save_m_60m_tt`.
- The reparations button's JE line names "the German government", not the country (no variable holds it). The Israeli savings line (`cwp_save_m_60m_tt`) is shown on the button, where the viewer is Israel, so the amount is Israel's.
- Border Security's `_reason` does not mention armistice lines, which do not exist until the first war ends. Status lines still use "armistice lines" as the spec does; they read wrong before the first war.
- The security gold outcome counts ten years from the founding as well as from the last war (`cwp_isr_founded_month`), so it cannot complete before any war has been fought.
- The tension leader for `.60` and `.61` is the global `cwp_isr_tension_leader`. `.61` b picks the most prestigious great power that is cordial with Israel; if none exists, the option is hidden.
- Sources are recounted every 9-15 months (`cwp_isr_count_fresh`), not monthly, to save pop iteration; the spec allowed monthly.
- Loc for the new content has had no fresh Sonnet review yet.

- No independent review subagent was run on this build (the session that built it had no subagent tool); the staging review should cover it.
- `cwp_isr.4.a` reads "A new state in the Middle East." instead of "So it begins." (loc-style lists "So it begins" as a stock phrase to cut).
- `cwp_isr.21.d` does not state the July 1947 approval as fact (post-1946 events are not facts in text that can fire before or without them); it has the League ask for that approval.
- The holder's `_reason` speaks as the Mandate power ("Since 1922 we have governed Palestine"); after the entry moves to a non-British holder that sentence is inaccurate.
- The ruler of the seed's owner is not transferred even if Jewish (a country is never left without a ruler).
- The spec's `cwp_isr_site = palestine` is a set of flags (`cwp_isr_site_palestine`, `_crimea`, `_amur`, `_suriname`, `_east_africa`): variables cannot hold strings.
- Fresh loc review (Haiku/Sonnet per tiers) still to do before landing.

## No root in the pulses (2026-12-21)

`cwp_isr_offer_sites` and the monthly state machine run from on_actions with no root. The triggers that compare a country with the scoped one (`cwp_isr_rules_seed`, `cwp_isr_seed_is_dependency`, `cwp_isr_freeland_host`, `cwp_isr_east_africa_host`) save it as `scope:cwp_isr_self`; before this, `cwp_isr.21` and `.22` never fired.
