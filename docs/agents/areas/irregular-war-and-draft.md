# Irregular war and the draft

Built 2026-12-23 for the next patch; launched once in the combined build (1946 to 1960); the fixes of 2026-12-24 are **not launched yet**. Nothing here lands until Jack has seen it. Each part is its own commit and can be left out. The guerrilla part needs the doctrine commit ([arms-and-doctrine.md](arms-and-doctrine.md)) for Clear and Hold.

## Irregular war (`cwp_irr_*`)

- **Guerrilla Warfare** (`cwp_irregular_war`): a revolutionary or secessionist country at war with its origin country, with a foreign backer and an army below 80% of the government's (`army_size_including_raised_conscripts`). Army defense +15%, supply consumption -25%, morale recovery +25%. It ends three months after the backing stops, or at once when the rebel army is as large as the government's.
- **A backer** is a camp leader by the tests of `cwp_client_triggers.txt` (play side, war, arming mission, fraternal support), or anyone whose arming decision still holds `cwp_proxy_rebel_aid_east/_west` on the government. The proxy war content writes the same two variables, so it needs no hook. The variables sit on the government, so a second rising against it within the two years counts as backed too.
- **Road-bound Army** (`cwp_war_road_bound`): armor is a quarter or more of our battalions on the fronts of wars against an irregular enemy. War support lost to casualties +20%, in all our wars, because the modifier type is per country. Armies elsewhere do not count. Armies under Clear and Hold count, but not as armor.
- **"Irregular"** is the trigger `cwp_irr_is_irregular`: `cwp_guerrilla_war` (colonies fighting their overlord, [decolonization.md](decolonization.md)) or `cwp_irregular_war`. Keep them apart: the decolonization pulse removes `cwp_guerrilla_war` every month from everyone who is not fighting an overlord. The smaller one gives way to the larger at the country's next pulse.
- **Not covered:** the PRC in the Chinese Civil War and a North Vietnam, neither of which is a revolutionary or secessionist country. Combat width and occupation are left alone, because the China tests found the fronts nearly static already.
- **AI:** nothing to decide, except that an armored army with at least half infantry takes Clear and Hold once it stands on a front against guerrillas. Armies elsewhere do not.

## The draft (`cwp_draft_*`, event `cwp_draft.1`)

- **Who:** an independent country that sends conscripts (`cwp_draft_sends_conscripts`: `law_mass_conscription`, or `law_professional_army` with conscripts called up) in a war it started or joined. The defending war leader and a government fighting its own rebels are left out: they did not choose the war. An attacked country that is not the war leader is not caught by this, so the text makes no claim about who chose.
- **When:** its own dead in that war pass 0.002%, 0.02% and 0.2% of its population, never below 500, at least six months apart. For 141 million people that is 2,820, 28,200 and 282,000 dead. Lines passed during the six months are taken together. One war is watched at a time, the costliest when the watch begins, so a long small war can hide a later large one.
- **Options:** Student deferments (war support -3, Organized Labor approval -2 for 24 months); another class (war support -6, conscription rate +1% for 24 months); a promise of an all-volunteer force (only under mass conscription, once per war, war support +3).
- **The promise** adds 0.15 to the success chance while Professional Army is being enacted, with the law panel's own button. It is an enactment modifier, once per enactment. The promise ends when mass conscription is no longer in force, whatever replaces it. If it still is 36 months after the war and Professional Army is not being enacted, legitimacy falls by 10 for 24 months. The modifier `cwp_draft_promise_made` keeps it in view.
- **AI:** deferments. Below 40 war support a government promises if its strategy has a `max_regressiveness` of 50 or more, because professional army is 50 points more regressive than mass conscription and the others could never enact it. After the war `cwp_je_ai_wants_law` weighs the law.
- War support moves only as a one-off event effect, never from the pulse.

## What the first combined run showed (saves of January 1950 and February 1958)

None of this appeared, and the saves show why:

- **Guerrilla Warfare:** the only backed rising in 1958 was in Liberia (Soviet arms). Neither side had a single battalion, so the army test (0 below 80% of 0) failed. The same is true of Laos. Such wars stand still for years, whatever this modifier does. The larger `cwp_guerrilla_war` was there in 1950, on Indonesia.
- **Road-bound Army:** no AI army had 25% armor in 1950, and one of 191 (of four battalions or more) in 1958. The AI armies of the USA and the USSR were 3% to 11% armor overall. In practice this is a price for players who send tanks.
- **The draft:** only nine countries in 1950 and ten in 1958 had mass conscription, mostly in the Eastern bloc, and none was in a war of its own choosing in either save. The United States starts with a professional army but has 312 conscript battalions to call up, so conscripts beside a professional army now count. That alone would not have fired it in this run: in January 1950 the United States was at war in Korea, but had raised none of them and had no dead.

## Test in game

| # | Question | If it fails |
|---|---|---|
| G1 | Do rebel civil wars still end, and do Korea, Indochina, Indonesia, Algeria and China stay inside their target shares? | Halve the defense bonus |
| G2 | Do the counts read correctly? Put tank armies on a front against guerrillas, then move them away: Road-bound Army comes and goes within two months | Use `country_army_unit_type_fraction` for the whole army |
| G3 | Does the modifier disappear three months after the arming decision runs out, and at once at equal army size? | Check the scopes `cwp_cl_rebels` and `cwp_cl_gov` |
| G4 | Does the monthly count cost time in a late world war? | Pulse it quarterly |
| G5 | Does the draft event come at the right number of dead, once per line, with the right enemy and number? Does it leave a defender alone? | Check `num_country_dead` and `defender_warleader` |
| G6 | Does the promise end when the law passes, does the AI keep it, and does it break 36 months after the war? | Check `cwp_draft_clock` |
| G7 | Screens: both modifiers in the country panel, the three notifications, the event `cwp_draft.1` with its three options | Shorten the text |
