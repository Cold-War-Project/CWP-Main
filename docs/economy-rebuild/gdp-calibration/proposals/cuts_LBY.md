# Cuts: 1946 buildings of LBY (Libya)

Status: proposal for the mod team, not applied; written 2026-11-28 from `cuts_datapack_LBY.md`.

Method: each entry of the data pack was compared with what is known of the Libyan economy in 1946 to 1951, the years of the British Military Administration of Tripolitania and Cyrenaica and the French administration of the Fezzan, up to the UN-supervised independence of December 1951. In this mod `STATE_TRIPOLI` is Tripolitania (Tripoli, Zuara [Zuwara], Garian [Gharyan]), `STATE_LIBYA` is Cyrenaica (Benghazi, Barce [Al Marj], Derna, Tobruk), and `STATE_LIBYAN_DESERT` is, for LBY, the Cyrenaican interior (Kufra, Agedabia [Ajdabiya], Tazerbo [Tazirbu], Marada [Maradah]): the Fezzan's provinces of that state belong to FEZ in the mod's history (`common/history/states/00_states.txt`; review 2026-11-28). The mod's hubs of `STATE_LIBYA` are Misrata (port) and Sirte, so 'Cyrenaica' for it is approximate. An entry for something Libya did not have in 1946 goes to 0; an entry for something it had at a far smaller scale is trimmed to the smallest level the building allows; entries for things it had are kept. The ratios are from `python cuts.py check LBY`. The protected buildings (hospital, school, police, administration, retail, construction) are not touched.

## 1. Summary

- **Ratio before and after:** 6.35 before, **2.70** after (`cuts.py check LBY`: 25 rows, levels 53 -> 3, jobs 521,563 -> 199,230 for a workforce of 385,436). The target of 1.0 to 1.2 is **not reached**; see "The rest of the gap" below.
- **Cut by sector:** 
  - Manufacturing: 24 levels cut, 1 kept (one food level in Tripolitania); 130,000 jobs cut (textiles, pharmaceuticals, arms, glass, furniture, tools, oil refining, shipbuilding, food).
  - Infrastructure and power: 9 levels cut (6 port levels in Tripoli, 2 railway levels in the interior, the interior power station); 75,000 jobs cut.
  - Urban services: 7 levels cut (service sectors, telecommunications and media in the interior, media in Cyrenaica); 66,000 jobs cut.
  - Extraction: 4 fishing levels in Tripolitania; 40,000 jobs cut.
  - Universities and naval administration: 6 levels, 11,000 jobs, no value added (these cuts raise the ratio slightly).
  - Total: 50 levels and 322,333 jobs cut.

**The 1946 economy.** On the eve of independence the United Nations described Libya as perhaps the poorest country in the world (S2, S3). About a million people lived mostly from dry farming (barley, wheat, olives, dates) and nomadic or semi-nomadic herding of sheep, goats and camels (S1, S2). The coastal towns had been fought over between 1940 and 1943: Benghazi and Tobruk were heavily damaged (S4, S9). The Italian colonial economy that had been built in the 1930s survived only in part: in Tripolitania, about 44,000 Italians remained, roughly half in Tripoli and most of the rest on the colonisation farms (S5); most of the Cyrenaican settlers had left. Exports were esparto grass, sponges, tunny (tuna), olive oil, livestock and hides, and scrap metal from the battlefields (S5, S6). Industry was a handful of small works in Tripoli and Benghazi: flour mills, olive-oil presses, the tobacco factory, a few breweries and food workshops, tunny canning, salt pans, and craft weaving and leatherwork (S7, general knowledge). There was no oil (found in 1959, S8), no university (the University of Libya was founded in Benghazi in 1955, S10), no arms, pharmaceutical, glass, machine-tool or shipbuilding industry, no Libyan navy, and the about 400 km of narrow-gauge railway ran only out of Tripoli and Benghazi (S11).

**Kept, and why.** One port level each in Tripoli (the main harbour, busy with British military traffic) and Cyrenaica (Benghazi and Tobruk, damaged but in use); one fishing level in Tripolitania (tunny and sponge fisheries); one food-industry level in Tripolitania; one service level in Tripolitania (Tripoli, the largest town, with the administration, garrison and Italian community); the power station in Cyrenaica; the Tripoli and Benghazi railways; the livestock ranches and the wheat farm; the barracks (the British garrisons and the Cyrenaican Libyan Arab Force); the trade centres. These stay because the history supports them. 

**The rest of the gap.** Libya's target is so low (458,808 a year for 385,000 workers, barely above the 385,000 that subsistence alone yields) that the buildings this proposal may not touch already put the model at about **1.5** on their own: retail (14 levels, 84,000 jobs, 455,000 value added), hospitals, schools and police (about 274,000 together), against the construction sector and the trade centres (about -306,000) and the administration and barracks (14,500 jobs, no value added). The historical buildings kept above add about 1.2 more (the two ports about 0.25 each, Tripoli's service level 0.18, the power station 0.14, the railways 0.14, fishing 0.08, food 0.07, farming 0.12). History runs out before the target: Libya did have ports at Tripoli and Benghazi, railways, fisheries, flocks and a small food industry. The remaining excess sits in the protected urban and public-service buildings, which are sized by other steps; the retail step (14 levels for about a million people, most of them rural and nomadic) is where the next look belongs. If the team wants to go further on judgement rather than evidence, the weakest kept entries are the Cyrenaican port (Benghazi and Tobruk were badly damaged; to 0 would give about 2.45), Tripoli's service level (about 2.5 alone) and the Cyrenaican power station (about 2.55 alone); all three together would give about 2.1.

## 2. Cuts

| state | building | levels now | levels after | reason | certainty | source |
|---|---|---|---|---|---|---|
| STATE_TRIPOLI | `building_port` | 7 | 1 | Tripoli harbour was the only large port of Tripolitania; seven levels (70,000 jobs, more than any port in the Maghreb outside Algiers and Casablanca) is far beyond a town of about 100,000 to 130,000 with a small hinterland. One level keeps Tripoli harbour | medium | S2, S5, G1 |
| STATE_TRIPOLI | `building_fishing_wharf` | 5 | 1 | Fishing was the tunny fisheries (Italian concerns) and sponge fishing along the coast; small, seasonal industries, not 50,000 jobs. One level keeps them | medium | S5, S6, G1 |
| STATE_TRIPOLI | `building_shipyard` | 2 | 0 | No shipbuilding in Libya in 1946; Tripoli had at most boat repair | medium | S2, G1 |
| STATE_TRIPOLI | `building_food_industry` | 3 | 1 | Flour mills, olive-oil presses, the tobacco factory, breweries and tunny canning in and around Tripoli: real but small. One level keeps them | medium | S5, S7, G1 |
| STATE_TRIPOLI | `building_glassworks` | 1 | 0 | No glassworks known in Libya in 1946 | medium | S2, G1 |
| STATE_TRIPOLI | `building_furniture_manufactories` | 2 | 0 | Woodwork was craft carpentry, not a manufactory; Libya imported its timber and manufactures | medium | S2, G1 |
| STATE_TRIPOLI | `building_university` | 2 | 0 | No university in Libya before the University of Libya (Benghazi, 1955). The entry has no value added and takes 4,000 workers, so this cut raises the ratio slightly | high | S10 |
| STATE_LIBYA | `building_media_industry` | 1 | 0 | Cyrenaica had a few small newspapers in Benghazi, not a media industry of 8,000 jobs | medium | S2, G1 |
| STATE_LIBYA | `building_furniture_manufactories` | 1 | 0 | As in Tripolitania: craft carpentry only | medium | S2, G1 |
| STATE_LIBYA | `building_tool_manufactories` | 1 | 0 | No tool or metal-working manufactory in Cyrenaica | medium | S2, G1 |
| STATE_LIBYA | `building_university` | 1 | 0 | No university before 1955 (see above); raises the ratio slightly | high | S10 |
| STATE_LIBYA | `building_naval_administration` | 1 | 0 | Libya had no navy in 1946 (the Libyan navy was formed after independence); Tobruk was a British base, not a Libyan one. No value added; raises the ratio slightly | medium | G1 |
| STATE_LIBYAN_DESERT | `building_service_sectors` | 3 | 0 | LBY's part of the desert interior had oasis towns of a few thousand people (Kufra, Ajdabiya) under British military rule; no modern service sector | medium | S1, S2, G1 |
| STATE_LIBYAN_DESERT | `building_textile_manufactories` | 3 | 0 | No textile mill in the Fezzan or Kufra; weaving was household craft in Tripolitania | medium | S2, G1 |
| STATE_LIBYAN_DESERT | `building_telecommunications` | 2 | 0 | No telecommunications industry anywhere in Libya in 1946; the interior had military wireless and telegraph posts | medium | S2, G1 |
| STATE_LIBYAN_DESERT | `building_pharmaceutical_industry` | 2 | 0 | No pharmaceutical industry in Libya | medium | S2, G1 |
| STATE_LIBYAN_DESERT | `building_furniture_manufactories` | 3 | 0 | No manufactories in the desert interior | medium | S2, G1 |
| STATE_LIBYAN_DESERT | `building_media_industry` | 1 | 0 | No newspapers or media in the desert interior | medium | S2, G1 |
| STATE_LIBYAN_DESERT | `building_small_arms_manufactories` | 2 | 0 | No arms industry in Libya | medium | S2, G1 |
| STATE_LIBYAN_DESERT | `building_food_industry` | 2 | 0 | Date and grain processing in the oases was by hand, not industry | medium | S1, S2, G1 |
| STATE_LIBYAN_DESERT | `building_combustion_plant` | 1 | 0 | No power station in the desert interior | medium | S2, G1 |
| STATE_LIBYAN_DESERT | `building_railway` | 2 | 0 | No railway in the interior: the Italian lines ran only from Tripoli (to Zuara, Garian, Tagiura [Tajura]) and from Benghazi (to Barce and Soluch [Suluq]) | high | S11 |
| STATE_LIBYAN_DESERT | `building_oil_refineries` | 2 | 0 | No oil in Libya until the finds of 1959; no refinery in 1946 | high | S8 |
| STATE_LIBYAN_DESERT | `building_tool_manufactories` | 1 | 0 | No tool manufactory in the desert interior | medium | S2, G1 |
| STATE_LIBYAN_DESERT | `building_university` | 2 | 0 | No university before 1955; raises the ratio slightly | high | S10 |

## 3. Unverified facts and assumptions

- The mapping of the mod's three states to Tripolitania, Cyrenaica and the desert interior is read from the hub names in the mod's localization (Zuwara and Az-Zawiyah for `STATE_TRIPOLI`; Kufra, Tazirbu, Ajdabiya for `STATE_LIBYAN_DESERT`; the vanilla name Cyrenaica for `STATE_LIBYA`), not from the province map.
- The size of Tripoli (about 100,000 to 130,000) and of Benghazi, the damage to Benghazi and Tobruk, and the list of small Tripoli and Benghazi industries (tobacco factory, flour mills, breweries, tunny canning, salt pans) are general knowledge (G1), not checked against a 1946 source. The Higgins report (S2) has the figures and should be read for them.
- That Cyrenaica's Italian settlers had largely left by 1946 is general knowledge (G1).
- The kept levels (one port level in Tripoli, one fishing level, one food level, one service level, the Cyrenaican power station) are judgements of "real but small"; no source gives 1946 employment by sector. The mod's buildings employ thousands per level, so even one level may be larger than the real works.
- The `building_trade_center` entries (Tripoli 2, desert 4) were left: the caravan trade of the Fezzan and Kufra had declined but not gone, and the entries lower modelled GDP (negative value added), so cutting them would move the ratio the wrong way. Whether four levels in the interior is historical was not checked.
- The barracks were kept on general knowledge (British garrisons; the Libyan Arab Force raised in Cyrenaica during the war), not checked.
- The universities and the naval administration were cut on history although they have no value added; the cuts raise the ratio a little.
- STATE_LIBYA's `building_port` (Benghazi, Tobruk) and the Tripoli and Cyrenaica railways were kept without a source for 1946 traffic.
- No figure for 1946 exports, output or employment was found in the sources read; none is given in this file.

## Sources

- S1: Wikipedia, "Economy of Libya": GDP per capita of about $40 in the early 1920s; read 2026-11-28. https://en.wikipedia.org/wiki/Economy_of_Libya
- S2: Benjamin Higgins, *The Economic and Social Development of Libya* (UN Technical Assistance Administration, ST/TAA/K/Libya/3, 1953). Cited from its catalogue record and secondary descriptions only (the obstacles to development; poorest country); the text itself was not read. https://catalogue.bnf.fr/ark:/12148/cb33922858r
- S3: Library of Congress Country Study "Libya", Economy chapter (mirror): "In 1951 ... characterized by the United Nations (UN) as perhaps the world's poorest country", as summarised by a web search; the page was not reachable when fetched.
- S4: Wikipedia, "British Military Administration (Libya)": the British administration of Tripolitania and Cyrenaica from 1943; the Emirate of Cyrenaica in 1949. https://en.wikipedia.org/wiki/British_Military_Administration_(Libya)
- S5: British Middle East (Official) Committee papers, India Office Records, Qatar Digital Library: Italian population about 44,000, half in Tripoli, the rest mostly on colonisation settlements; economy rests on agricultural and pastoral industries; Italian tunny fishing concerns. Seen through a web-search summary. https://www.qdl.qa/en/archive/81055/vdc_100043583873.0x0000ab
- S6: *Gisborne Herald*, 17 May 1949 (Papers Past): Tripolitania's exports include esparto, sponges and tunny fish. Seen through a web-search summary. https://paperspast.natlib.govt.nz/newspapers/GISH19490517.2.26
- S7: Secondary histories of independent Libya (seen through a web-search summary): esparto and battlefield scrap metal as the two largest exports; farming limited to olives and wheat by irregular rainfall. No single page identified.
- S8: Wikipedia, "History of Libya under Muammar Gaddafi": "discovery of significant oil reserves in 1959" moved Libya "from one of the world's poorest nations to a wealthy state". https://en.wikipedia.org/wiki/History_of_Libya_under_Muammar_Gaddafi
- S9: Fanack, "Libya: World War II" (the North African campaign across Cyrenaica). Seen through a web-search summary. https://fanack.com/libya/history-of-libya/libya-world-war-ii/
- S10: Wikipedia, "University of Libya": founded by royal decree on 15 December 1955, first faculty in Benghazi. https://en.wikipedia.org/wiki/University_of_Libya
- S11: Wikipedia, "Rail transport in Libya": about 400 km of 950 mm railway, Tripoli to Zuwara, Gharyan and Tajura, Benghazi to Marj with a branch to Suluq; last line closed 1965. https://en.wikipedia.org/wiki/Rail_transport_in_Libya
- G1: general knowledge of the author, **not checked against a source**.

Certainty (review 2026-11-28: "high" lowered to "medium" where the only sources are general knowledge or a work not read): 11 rows.
