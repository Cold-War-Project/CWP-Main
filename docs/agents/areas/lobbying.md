# Lobbying Regulation

Jack's design (2026-12-02). In 1946 every democracy votes under a universal franchise, so the mass-support interest groups (Organized Labor, Petty Bourgeoisie, Rural Communities) win most of the clout through votes, while the groups that draw on wealthy minorities (Business Interests, Rural Landowners) start weak. Lobbying is the other road to power: money buys political voice outside the ballot box.

## Mechanics

- **Base:** every country gets +150% political strength for Business Interests and +50% for Rural Landowners (`interest_group_ig_industrialists_pol_str_mult`, `interest_group_ig_landowners_pol_str_mult`; cut to Business +50% only on 2026-12-18, restored by Jack on 2026-12-20) written into the `modifier` of every lobbying law (2026-12-21). Until then it sat in `INJECT:base_values` in `common/static_modifiers/zzz_cwp_lobbying_modifiers.txt`; vanilla never puts IG modifiers in base_values and nothing showed that route working, the 2026-12-02 check only proved that INJECT reached a state modifier, and Jack found Business clout still very low, so the bonus moved onto the laws, where vanilla applies IG political strength modifiers and the law tooltip shows them. A country with no lobbying law gets no base.
- **Why not Political Strength from Wealth** (Jack's first idea): `state_political_strength_from_wealth_mult` multiplies every pop's political strength alike, and in 1946 votes add almost nothing, so clout shares did not move at all from +0% to +150% (historical probe, 2026-12-02; probe run 20261202-1159-...-b99287374). Pop-type multipliers on capitalists and aristocrats barely help either, since they are a small part of Business Interests' base. IG-level multipliers act directly on clout.
- **Law group** `lawgroup_lobbying` (`common/laws/cwp_lobbying.txt`), institution `institution_lobbying` (Lobbying Oversight). Net Business / Landowners multiplier:

| Law | Institution | Business | Landowners | Other |
|---|---|---|---|---|
| Unregulated Lobbying | none | +150% | +50% | radicals and loyalists from SoL change +10% |
| Regulated Lobbying | -10% / -5% per level | +100% at level 5 | +25% | |
| Banned Lobbying | -95% / -25% flat (law modifier: base less this), -10% / -4% per level | +5% at level 5 | +5% | |
| Corporatized Lobbying | +10% / +5% per level, Business +15% flat (on top of the base in the law modifier) | +215% at level 5 | +75% | not with a command economy |

- **Wealth curve restored (2026-12-18, Jack).** `common/buy_packages` had a flattened wealth-to-political-strength curve since April 2023 (linear, 150 at wealth 99; a wealth-40 pop had about 18 times a wealth-12 worker's strength). It now carries vanilla 1.15.3's values (wealth 12 = 1.4, wealth 40 = 130, wealth 99 = 1500, so a wealth-40 pop has about 93 times a wealth-12 worker's strength), so Business Interests and Landowners gain clout as their pops get richer. The lobbying base was cut to fit on 2026-12-18, then restored to Business +150% / Landowners +50% on 2026-12-20 (Jack) with the vanilla curve kept; the full comparison with vanilla is in the project files at politics-strength/catalog-cwp2-vs-vanilla.md (not in the repo). Clout readings below predate this change.
- **1946 starts** (`00_starting_law_packages.txt`): Unregulated everywhere except Banned for the Soviet-style packages (level 3; the Chinese Communist base area level 1) and Corporatized for the fascist-corporatist package (level 3).
- **IG stances:** plutocratic and organized-employers ideologies favour Unregulated/Corporatized; proletarian, liberal, statist, small-proprietor and agrarian ideologies favour Regulated (proletarian and statist also Banned).
- Likely to move into the Institutions law category (Jack, 2026-12-02); relocating is the `law_group_category` line.

## Testing

Branch `feat/lobbying-regulation` stays local, off CWP2 and the staging queue, until Jack has verified IG makeup, pop attraction and pop political strength. Phase probe `probe/lobbying-phases` (TEST-ONLY, never land) switches every country through the laws in two-month phases and stores clout in `cwp_lp_<phase>_<ig>` country variables.

- Base raised from +75% to +100% (2026-12-02, Jack's "maybe more"): offline what-if from the probe saves gave USA Business 14% at +75%, 16% at +100%.
- 2026-12-02 retune to +150% / +50%: an independent check showed the pop-based reconstruction is off by up to 20 points for ITA/JAP/RUS, so tables are now the game's own clout readings (probe phase 4) scaled by the IG multiplier; the scaling model matched the in-game Corporatized phase (Business x1.4) within about 1 point in 14 countries. Landowners kept lower because they already lead in India and Nationalist China.
