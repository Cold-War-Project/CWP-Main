---
paths:
  - "common/technology/**"
---

# Technology

`common/technology` is in `replace_paths`: the vanilla tree does not exist in this mod. Any `has_technology_researched`, `unlocking_technologies`, `add_technology_researched` or `unlocked_by_technologies` that names a vanilla tech is a bug.

## Eras (`common/technology/eras`)

```
era_3 = {
	technology_cost = 10000
}
```
The mod defines `era_1` .. `era_12`, one per decade (era_1 = before 1940, era_2 = the 1940s and the 1946 start ... era_12 = the 2040s; costs 5000 to 65000), and technologies exist in era_1 to era_12. The tree is generated: edit `tools/tech_tree/tree.csv` and run `python3 tools/tech_tree/gen.py` (it writes `10_production.txt`, `20_military.txt`, `30_society.txt` and the tech loc), then `python3 tools/tech_tree/check.py` and `python3 tools/tech_tree/start.py`. The mining rework's extraction techs sit outside the generator in `cwp_mining_technologies.txt` (hand-written, era and prerequisites only; cost comes from the era). Design and open items: `docs/agents/areas/tech.md`. Era cost drives research time, tech-progress rewards in events (each era's comment gives the bonus value, about a third of its cost) and AI pacing. The vanilla `.md` mentions `start_date`/`end_date`/`icon`; vanilla's own file only sets `technology_cost`, so check the mod's file before adding other keys.

## Technologies (`common/technology/technologies/*.txt`)

```
cwp_example_tech = {
	era = era_3
	texture = "gfx/interface/icons/invention_icons/x.dds"
	category = production            # production / military / society
	unlocking_technologies = { prerequisite_a prerequisite_b }   # all required
	modifier = { country_weekly_innovation_add = 5 }
	on_researched = { }              # optional effect, country scope
	can_research = no                # optional: cannot be researched, only granted
	should_update_map = yes          # optional
	ai_weight = { value = 1 }
}
```

- A tech only *unlocks* things because other objects point at it with `unlocking_technologies`: buildings, PMs, laws, decrees, mobilization options, combat unit and ship types, ship modifications, diplomatic actions, parties. Treaty articles use `unlocked_by_technologies`; state traits use `disabling_technologies` / `required_techs_for_colonization`. The tech entry itself only carries `modifier` and `on_researched`. When adding a tech, add the pointers; when removing or renaming one, grep the key everywhere (`common/`, `events/`, `localization/`, `gfx/`).
- Prerequisites should be in the same or an earlier era and must not form a cycle. Keep the tree connected: a tech with no `unlocking_technologies` is researchable from the start (10 roots now, e.g. `industrial_revolution`, `radio`, `academia`).
- `technologies/00_engine_compatibility.txt` keeps `nationalism` and `pan-nationalism` as hardcoded engine keys (`can_research = no`, `ai_weight = { value = 0 }`); do not remove or rename them.
- Nobody has those two techs and nothing may grant them: the engine reads them for cultural fervor (`CULTURAL_FERVOR_NATIONALISM_IMPACT` and the pan-nationalism twin in vanilla defines), so granting them would switch that on for every culture. Content that vanilla gates on them counts them as researched everywhere instead: write `always = yes` where vanilla has `has_technology_researched = nationalism` / `pan-nationalism`, and leave them out of `unlocking_technologies` lists. Objects whose live definition is a vanilla file get a `REPLACE:` copy in the folder's `zz_vanilla_*.txt`. Never add a new check on either key. The engine may tie more to `NATIONALISM_TECHNOLOGY_TYPE`; leaving the techs unresearched is deliberate. One deliberate exception: the 1914 Petrograd rename in `on_actions/ip5_on_actions.txt` stays `always = no` (scripted history, not a capability).
- The tech panel layout derives from era + category + prerequisites; there are no manual coordinates.
- Loc: `<key>` and `<key>_desc`. Icons: `gfx/interface/icons/invention_icons/`; every tech has its own icon (`grep -c "texture = .*invention_placeholder" common/technology/technologies/*.txt` counts exceptions). A new tech gets one from an openly licensed photo (record it in `gfx/interface/icons/icon_sources.csv` and `credits.txt`), or `invention_placeholder.dds` until then.
- Loc: `<key>` and `<key>_desc`. Icons: `gfx/interface/icons/invention_icons/`; every tech has its own icon (`grep -c "texture = .*invention_placeholder" common/technology/technologies/*.txt` counts exceptions). A new tech gets one from an openly licensed photo with `tools/icon_art/` (see its README), or `invention_placeholder.dds` until then.
- Starting technology comes from `history/countries`: `effect_starting_production_technologies_tier_N`, `..._society_...`, `..._military_...` (N = 1..5, `common/scripted_effects/00_starting_inventions.txt`), plus `add_technology_researched = x` where needed. Tier 5 is the baseline every country holds and each tier holds the tier below it; keep the lists flat (no nested effect calls). A new era_1/era_2 tech normally needs adding to the matching tier effects. After any change to tiers, grants, start buildings or prerequisites, run `python3 tools/tech_tree/start.py` (it must print 0 problems) and `--close` to write the prerequisite and producer grants it asks for.
- Tech spread and innovation caps are defines (`NTechnology`) plus `country_weekly_innovation_*` and `country_tech_spread_*` modifiers; the base values come from the `base_values` and `country_literacy_rate` static modifiers, which CWP overrides in `common/static_modifiers/zz_vanilla_static_modifiers.txt` (spread 45 base, 55 from literacy).
- AI: `ai_weight` is a script value in country scope: base x `cwp_ai_tech_<profile>` x `cwp_ai_tech_pace_era_N` (columns `ai_weight` and `ai_profile` of `tree.csv`; a hand-written tech carries the lines itself). Keep the base between 1 and 1.3: vanilla's 3 for key techs sends the AI eras ahead in one category here (`docs/agents/areas/ai.md` item 29).
