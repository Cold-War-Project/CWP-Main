# Formable nations

Formations live in `common/country_formation/00_major_formables.txt` (major formables with unification and leadership plays) and `00_formable_countries.txt` (minor formables). The major formables' unification plays are in `common/diplomatic_plays/cwp_diplomatic_plays.txt`, except `dp_unify_arabia`, `dp_unify_india`, `dp_unify_indonesia` and `dp_unify_china`, whose live copies are the `REPLACE:` entries in `zz_vanilla_diplomatic_plays.txt`.

## Pan-national unions need a pan-national movement (Dec 2026)

**Update 19 Dec 2026.** PTG, ARA, WAU and EAU no longer use `cwp_pan_national_union_open`: they open only while their movement is awake, with candidacy from the union's journal entry ([major-unions.md](major-unions.md)). The `all_formable_nations` leg of every gate is now `cwp_formable_sandbox`: human players only, so observer runs and AI countries behave as under the plausible rule (Jack, 19 Dec 2026). The text below describes the remaining users of the gate.

**Why.** A 1946-1991 observer run (AAR 1991 run b66e35e3d) had Argentina form Patria Grande in 1964 through `dp_unify_latin_america`, annexing Argentina, Bolivia, Colombia, Ecuador, Peru, Paraguay and Uruguay. The play was gated only by `can_form_nation`, and every formable had `ai_will_do = { always = yes }`, so the AI pursued every union it was culturally eligible for. Real unions of sovereign states with different nations (the United Arab Republic, the Mali Federation, Senegambia) came from a pan-national movement in power on both sides.

**Rule.** A formation that merges several nations (a pan-national union) needs a live pan-national current in the forming country and, for the unification play, in the initiator and in each target. A union for which the mod has no pan-national current is closed (not deleted) unless the game rule `all_formable_nations` is on. Same-nation reunification is not affected.

**Where.** One scripted trigger, `cwp_pan_national_union_open` in `common/scripted_triggers/cwp_formation_triggers.txt`, country scope, with four yes/no parameters (PAN_LATIN since 11 Dec) naming the currents that can back the union:

| Parameter | Passes when |
|---|---|
| `PAN_ARAB` | A powerful governing interest group is led by a Ba'athist (`ideology_cwp_baathist`) or Arab Socialist (`ideology_cwp_arab_socialist`, the Nasserist current) |
| `PAN_AFRICAN` | A powerful governing interest group is led by a Pan-Africanist (`ideology_cwp_pan_africanist`) |
| `PAN_GERMAN` | `movement_german_national` (the vanilla pan-national German movement, still live) has at least 10% support |

The game rule `all_formable_nations` passes it for every union. A union with no current calls `cwp_pan_national_union_closed` instead (tooltip `cwp_pan_national_union_closed_tt`, "Only with the All Formable Nations game rule"). The call goes in the formation's `possible` and `ai_will_do` (replacing `always = yes`, so AI interest follows the same condition) and, for major formables, in the unification play's `possible` for the initiator and inside `scope:target_country`. Tooltips: `cwp_pan_national_union_{arab,african,german,latin}_tt` (what that current needs) or `cwp_all_formable_nations_rule_tt` (the rule), one line each.

Pan-national currents found in the mod (grep of `common/ideologies` and `common/political_movements` for pan-national categories and ideologies): the three above. `movement_yugoslav_national` and `movement_dominican_national` are live pan-national movements but back no pan-national formable (YUG restores a 1946 state; there is no Dominican formable). `movement_india_pan_national` and `movement_italian_national` are disabled. There is no Bolivarian, Central American, Scandinavian, Balkan, Turkestani, Indochinese, Baltic, Caucasian, Iberian or Malay pan-national current, so those unions are closed.

## Classification

**Test.** A formable is a pan-national union if it would join two or more nations, each of which had in 1946 or later gained a sovereign state of its own (measured by its primary cultures, or, for a one-culture formable such as `arab` or `north_andean`, by the separate states that culture lives in), unless it restores a sovereign state of 1946 or reunites one nation divided by partition, occupation or civil war. Colonies and colonial federations (French West Africa, French Indochina, the British West Indies) are not sovereign states for this test.

| Class | Formables |
|---|---|
| Pan-national, pan-Arab | ARA, LEV, MAG |
| Pan-national, pan-African | WAU, EAU, MAL, SGA |
| Pan-national, pan-German | SGF (Bavaria and Austria) |
| Pan-national, pan-Latin American (`PAN_LATIN`: `cwp_latam_pan_latin_current`, Latin America area) | PTG |
| Pan-national, closed (no current; `cwp_pan_national_union_closed`) | KUK, TRH, VNM (see below), UCA, GCO, SCA, IBE, PLC, UBD, CAU, ESF, BNL, MPH, PNS, ANT, WIN |
| Exempt: rule-of-cool restoration (Jack, 16 Nov 2026) | TWT |
| Pan-national, already closed by `possible = { has_game_rule = all_formable_nations }` (left as they were) | TGC, ALP, IMP, ZAP, CUM, TAN, ABI, BYZ |
| Not affected: one nation divided by partition, occupation or civil war | CHI, KOR, GER, HND (without Ceylon and Nepal), IDS (without Papua New Guinea), PAK, BGL, PAN, MUG, YEM, IRE, KUR |
| Not affected: restores a 1946 sovereign state | YUG, CZH, PEU, ETH (RUS: own rule, below) |
| Not affected: one nation | GBR, ENG, FRA, SWE, LAO, CLM, BRZ, SPA, MEX, USA, FSA, CAN, AST, POL, ROM, ITA, AUS, BLH, SAF, KAZ, UZB, KYR, AFG, ALD, LBY, MYY |

**VNM (Indochina).** VNM spans Vietnamese, Lao, Khmer, Thai and Burmese cultures, so it is pan-national. A Vietnamese-only state (primary culture `vietnamese` and none of the other eight VNM cultures) is exempt as the core nation, through one scripted trigger, `cwp_vnm_union_open`, used at each call site: it may form VNM and start `dp_unify_indochina`, and a Vietnamese-only target needs nothing, so a unification between Vietnamese states stays open. Any non-Vietnamese target needs the backing, which no current provides.

**HND and IDS (second review).** Same-nation reunification covers only the nation divided: HND no longer lists `nepali` among its cultures or `STATE_CEYLON` among its states, and IDS no longer lists `melanesian` or `STATE_EASTERN_NEW_GUINEA`. Nepal, Ceylon and Papua New Guinea were separate sovereign nations, so taking them in would be a union of several nations.

**PTG.** Its `possible` used to carry `has_game_rule = all_formable_nations`; that line is now the trigger's fallback. Jack (11 Dec 2026): Patria Grande may form, provided the player can see why (a pan-national movement, with toasts or pop-ups). So PTG and `dp_unify_latin_america` use `PAN_LATIN = yes`, which calls `cwp_latam_pan_latin_current`. That trigger lives in `common/scripted_triggers/cwp_latam_pan_latin_hook.txt`, owned by the Latin America area: a powerful governing interest group led by a jingoist or corporatist leader, plus the national-populist movement at 3% or the Trade Unions in government, outside both camp leaders' bloc cores. Its visibility layer (journal entries, notifications to every player) and calibration are in [pan-national.md](pan-national.md). The pan-Arab, pan-African and pan-German branches of `cwp_pan_national_union_open` likewise call the one definition of each current, `cwp_pannat_<current>_in_power`.

**Design rule (Jack, 11 Dec 2026).** Ahistoric outcomes such as a union forming or the USSR thriving after a reform are fine when they are legible: content surfaces the cause (a movement, toasts, pop-ups). Gates here exist to require that cause, not to forbid the outcome.

## Not verified / open

- **RUS (Jack, 10 Dec 2026: "only if it's multicultural").** RUS restores the 1946 Soviet tag, but its cultures span nations that later had their own states (Ukraine, Belarus, Kazakhstan, Uzbekistan, Kyrgyzstan, Tajikistan). The formation, its AI interest and `dp_unify_eurasia` (initiator) need `cwp_multinational_union_open`: multicultural citizenship (`law_multicultural` or a variant), or the all-formable-nations rule. The play already needs the Soviet tag gone (`NOT exists c:RUS`).

- Whether `can_form_nation` evaluates the formation's `possible` is not confirmed; the plays therefore carry the gate themselves.
- Leadership plays (`dp_leadership_*`) are not gated; they only pass candidacy between countries that already meet `can_form_nation`.
- The vanilla plays `dp_unify_scandinavia`, `dp_unify_italy` and `dp_unify_germany` in `00_diplomatic_plays.txt` are no formable's `unification_play` and are not gated.
- Secession tags are chosen by the engine; a movement seceding as LEV (an Arab religious secession in Palestine was seen in a run) creates the tag directly and is assumed not to evaluate LEV's formation `possible`.

## EQA base name

EQA is the 1946 French Equatorial Africa tag. Its dynamic name ("French Equatorial Africa") covers only the subject case; independent, it shows the base name: "Union of Central African Republics" (the union Chad, the Central African Republic and Congo proposed in 1960), adjective "Equatorial African" (CAF already uses "Central African").
