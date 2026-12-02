# Lobbying Regulation

Jack's design (2026-12-02). In 1946 every democracy votes under a universal franchise, so the mass-support interest groups (Organized Labor, Petty Bourgeoisie, Rural Communities) win most of the clout through votes, while the groups that draw on wealthy minorities (Business Interests, Rural Landowners) start weak. Lobbying is the other road to power: money buys political voice outside the ballot box.

## Mechanics

- **Base:** every state gets +75% Political Strength from Wealth (`state_political_strength_from_wealth_mult`) through `INJECT:base_values` in `common/static_modifiers/cwp_lobbying_modifiers.txt`. Vote-based political strength is untouched, so the base shifts clout from voters toward wealth.
- **Law group** `lawgroup_lobbying` (`common/laws/cwp_lobbying.txt`), institution `institution_lobbying` (Lobbying Oversight):

| Law | Institution | Effect on PS from Wealth (net of the base) | Other |
|---|---|---|---|
| Unregulated Lobbying | none | +75% | radicals and loyalists from SoL change +10% |
| Regulated Lobbying | yes | -5% per level (+50% at level 5) | |
| Banned Lobbying | yes | -35% flat, -7% per level (+5% at level 5) | |
| Corporatized Lobbying | yes | +5% per level (+100% at level 5) | Business Interests pol. strength +15% flat, +5% per level; not with a command economy |

- **1946 starts** (`00_starting_law_packages.txt`): Unregulated everywhere except Banned for the Soviet-style packages (level 3; the Chinese Communist base area level 1) and Corporatized for the fascist-corporatist package (level 3).
- **IG stances:** plutocratic and organized-employers ideologies favour Unregulated/Corporatized; proletarian, liberal, statist, small-proprietor and agrarian ideologies favour Regulated (proletarian and statist also Banned).
- Likely to move into the Institutions law category (Jack, 2026-12-02); relocating is the `law_group_category` line.

## Testing

Branch `feat/lobbying-regulation` stays local, off CWP2 and the staging queue, until Jack has verified IG makeup, pop attraction and pop political strength. Phase probe `probe/lobbying-phases` (TEST-ONLY, never land) switches every country through the laws in two-month phases and stores clout in `cwp_lp_<phase>_<ig>` country variables.
