# Army laws, doctrines and foreign arms suppliers

Built 2026-12-23 for the next patch; launched once in the combined build (1946 to 1960); the fixes of 2026-12-24 are **not launched yet**. Nothing here lands until Jack has seen it. Each part is its own commit and can be left out.

## Army law prices (`common/laws/00_army_model.txt`)

| Law | Added |
|---|---|
| `law_mass_conscription` | `country_war_support_casualties_mult` +0.25 (more war support lost to casualties) |
| `law_professional_army` | the same -0.15, and `country_military_wages_mult` +0.10 |
| `law_national_militia` | `unit_army_offense_mult` -0.15, `unit_army_defense_mult` +0.10 |

The USA and Britain start with a professional army, so they pay the wages from 1946. The +10% is our choice, not vanilla's.

## One doctrine per army (`common/mobilization_options/cwp_doctrine_options.txt`)

The group `cwp_doctrine` holds Deep Operations, Territorial Defense and Clear and Hold. Each `possible` excludes the other two. Switching while mobilized halves organization. SAM Belt is an `air_defense` option at `guided_missiles`.

**AI.** The engine multiplies `ai_weight` by the `ai_value` of the option's unit modifiers and compares that with the price of the upkeep times `MOBILIZATION_OPTION_MONEY_COST_FACTOR` (20). Options already active lower the value, a shortage of the goods sets it to zero, and the war's importance caps the extra expense (`common/defines/00_ai.txt` in vanilla). Options whose modifiers sum to zero or less are never picked at any weight. The first combined run (saves of 1950 and 1958) showed it: no army used a doctrine or the SAM Belt, though the Republic of China and South Korea met the old condition in 1950. Territorial Defense was +15% defense and -25% offense (a negative sum), Clear and Hold only had penalties, and a unit of missiles costs more than +10 defense is worth at weight 1. Since then:

| Option | Unit modifiers | AI weight |
|---|---|---|
| Territorial Defense | +20% defense, -15% offense | 8 on the defending side for a militia country, or for a mass conscription country with an enemy of twice its army (an army that has the doctrine keeps it while an enemy's army is larger at all); not taken up during Partisan War, whose +15% defense it would stack with, but kept; not if an enemy shares its primary culture or it is a colony or backed rebels (this keeps the wars in China, Korea, Indonesia and Indochina as they were tuned) |
| Clear and Hold | +15% defense, -10% offense, -50% devastation | 8 on a front against partisans; against backed rebels and in the colonial wars only for an armored army, so that rebel wars do not end in stalemate ([irregular-war-and-draft.md](irregular-war-and-draft.md)) |
| SAM Belt | +10 defense | 12 at war with a country whose army is 0.5% or more one type of aircraft |
| Deep Operations | terrain modifiers, which have no `ai_value`, and +5% morale damage | 24 on the attacking side, not against guerrillas. Needs 25% armor of one type, which one AI army in 191 had in 1958; the AI builds armor again since the change in [military.md](military.md) |

The sums, with vanilla's `ai_value` (10,000 per 100% of offense or defense, 100 per point, 5,000 per 100% of morale damage) and base prices. "After four" divides by 1 + 4 x 0.25, because an AI army already runs basic and extra supplies, trucks and rail:

| Option | Value | Times weight | After four | Cost x 20 |
|---|---|---|---|---|
| Territorial Defense | 2,000 - 1,500 = 500 | 4,000 | 2,000 | 1 small arms: 1,200 |
| Clear and Hold | 1,500 - 1,000 = 500 | 4,000 | 2,000 | 1,200 |
| SAM Belt | 1,000 | 12,000 | 6,000 | 1 missile: 3,600 |
| Deep Operations | 250 | 6,000 | 3,000 | 1 fuel, 1 ammunition: 2,000 |

Check against the saves of 1970 to 1991: options with value over cost of 1.1 or more before the divisor were on in half to three quarters of the armies (ATGM Deployment 1.11, Napalm 1.38, depleted uranium 2.14), those below 0.95 in a few percent (recoilless rifles, field hospitals, luxurious supplies).

## Foreign suppliers (`cwp_arms_*`)

- **No sale article.** A supplier is the source of a `military_assistance` article, or of a voluntary `goods_transfer` of small arms, artillery, ammunition, missiles, military aircraft or tanks of at least `cwp_arms_min_quantity` (a quarter of the regular battalions, 10 or more). An equal or lower-ranked supplier does not count for a weapon the client makes itself.
- **Pulse:** `cwp_arms_update`, monthly per country, compares this month's treaties with last month's, because a treaty can end without a withdrawal on_action. It keeps the main and a second supplier with their months.
- **Levels:** Foreign Equipment at 12 months, Reliance on Foreign Equipment at 60. Neither has an effect; the description states what losing the supplier costs. Two suppliers from opposite camps hold a country at the first level for +5% military goods cost.
- **Cut:** `cwp_spares_cut`, 36 months, half strength below 60 months, 18 months at half strength with two camps, a quarter off with two kinds of arms plant, halved again after five years of licensed production ([bases-and-licenses.md](bases-and-licenses.md)). None when the client outranks or out-arms the supplier, or has simply outgrown a treaty that still delivers (`cwp_arms_still_delivers`). A second supplier of major power rank takes over at once, unless the two stand in opposite camps, which gives Mixed Inventory instead of the cut. The old supplier ends it at once by signing again; a new one of major power rank or higher turns it into `cwp_arms_conversion` for 18 months.
- **War:** the main supplier gets `cwp_arms.1` once per war of the client: ship, suspend, or suspend to both sides. A suspension is a cut with no end date, held in `cwp_arms_suspended`; it ends with the war, with `cwp_arms.3` after a year, or by a new supplier. Civil wars and co-belligerents are left out.
- **AI:** it also offers military assistance now (`cwp_arms_ai_would_offer`): own camp, friends outside the rival camp, and non-aligned countries whose enemy the rival camp arms; four pacts, a camp leader eight. A client dropped by the rival camp gets +40 acceptance, and the countries the AI would offer to get +30.
- **One spare-parts penalty.** Content in which a backer leaves a client calls `cwp_arms_apply_cut` or `cwp_arms_apply_open_cut`; it never adds a second penalty of its own.

## Test in game

| # | Question | If it fails |
|---|---|---|
| T1 | Do Korea, Indochina, Algeria and China stay inside their target shares with the law prices? | Lower the law values |
| T2 | What do +10% wages do to AI budgets, army sizes and the 1946 force floor? | Drop them |
| T3 | Do the doctrines switch cleanly? Does an invaded militia or conscript country take Territorial Defense, an army facing partisans (or a tank army facing backed rebels) Clear and Hold, and a country bombed by an air force the SAM Belt? Do they stay on, or does a missile shortage switch the belt on and off? | Change the weights; halve the missile upkeep |
| T6 | Is a supplier gone from the pulse the month after its treaty ends? Do `input_quantity` and `is_enforced` read correctly? Does a frozen article still count? | Use a fixed list of article types |
| T7 | How many assistance offers does the AI make from 1946 to 1960, and do they use up its influence? | Remove `offer` |
| T8 | Do both `target_modifier` blocks of military assistance apply (vanilla has two as well)? | Merge them |
| T13 | Screens: the three laws, the mobilization options of an army, the five modifiers, events `cwp_arms.1` to `.3`, the notifications | Shorten the text |
