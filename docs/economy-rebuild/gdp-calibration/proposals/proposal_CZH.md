# Proposal: 1946 commercial farming to add for CZH (Czechoslovakia)

Status: proposal for the mod team, not applied; written 2026-11-28 from `datapack_CZH.md` and `building_values_cwp2.md`. Nothing in the mod was edited.

Method in one paragraph: CZH's 1946 building history holds no farm, ranch or plantation: all its farming is subsistence output. The country is already close to its GDP target (ratio 0.88), so this round is not sized to the gap. It adds the market-oriented part of 1946 farming, in the states where it was, sized by the share of the 1946 agricultural workforce on commercial holdings. The workforce comes from the official count of persons active in agriculture on 1 September 1946, by the 1948 regions: 2,012,274 for the republic, 1,595,369 in the Czech lands and 416,905 in Slovakia [C2]. The commercial share is a judgement (section 5): about 30% in the Czech lands and 15% in Slovakia. The Czech lands were one of Europe's most market-integrated farm regions, with sugar beet, malting barley, hops, wheat, milk and pigs sold to the sugar factories, breweries, distilleries and towns. Slovakia was a peasant country (56.8% of its people in agriculture in 1930 against 34.6% for the republic [C3]) with a commercial grain and wine belt in the south. Three limits of the mod shape the result. Moravia has no spare workforce at all, so its farming (the Haná and the south Moravian beet and wine country) cannot be placed. Slovakia's spare workforce allows only about 51,000 added jobs. Bohemia has no wheat, sugar beet or hops building among its `arable_resources`, so its arable sector is carried by `building_rye_farm`.

## 1. Summary

- Not sized to the GDP gap (addendum). The datapack's gap is 7,206,110 a year; this proposal adds **797,591** net (11% of it, for information; the scaling of 1946 levels afterwards keeps the country on target).
- **Levels added: 92; jobs added: 346,000**, all taken out of subsistence.
- Agricultural workforce: the model's CZH subsistence workforce is about 2,306,000 (spare workforce of Bohemia 2,232,744 and Slovakia 73,309; Moravia's building jobs already exceed its workforce). After the additions **15.0%** of it is in commercial buildings (346,000 of 2,306,000); measured against the 1946 count of 2,012,274 persons active in agriculture [C2], 17.2%.
- Commercial share by state, against the 1946 count for that land: Bohemia 300,000 jobs of about 1,024,000 (29%, the 30% aimed at); Slovakia 46,000 of 416,905 (11%, held below the 15% aimed at by the 70% workforce rule); Moravia and Silesia 0 of about 571,500 (0%, no spare workforce in `STATE_MORAVIA`).

| building | state | levels | jobs | net gain | share of proposal |
|---|---|---|---|---|---|
| `building_rye_farm` | STATE_BOHEMIA | 60 | 180,000 | 154,860 | 19.4% |
| `building_livestock_ranch` | STATE_BOHEMIA | 20 | 120,000 | 498,460 | 62.5% |
| `building_wheat_farm` | STATE_SLOVAKIA | 10 | 30,000 | 25,810 | 3.2% |
| `building_livestock_ranch` | STATE_SLOVAKIA | 1 | 6,000 | 24,923 | 3.1% |
| `building_vineyard` | STATE_SLOVAKIA | 1 | 10,000 | 93,538 | 11.7% |
| **total** | | **92** | **346,000** | **797,591** | |

Largest sectors: the arable farms of the Elbe lowland (Polabí), the Bohemian beet and barley country and the potato uplands (rye farms standing for all of it); dairy and pig farming across Bohemia; the grain farms of the Danubian lowland in south-west Slovakia (Žitný ostrov, the Nitra and Váh plains); the vineyards of the Little Carpathians (Malé Karpaty) and the Slovak part of Tokaj.

### What cannot be represented, and why

- **Moravia.** `STATE_MORAVIA` has 3,859,500 building jobs on a workforce of about 2,024,000 (spare 0), so rule 5 forbids any addition. Historically Moravia and Silesia had about 571,500 persons active in agriculture in 1946 [C2] and some of the most commercial farming in the country: sugar beet around Prostějov, Kroměříž and Kojetín [C5], wheat and barley in the Haná, and the south Moravian vineyards. At 30% that would be about 171,000 jobs. They are left out. Option for the user: place them in Bohemia (wrong state, but the model's farm workforce is there), or leave them out until the scaling step frees Moravian workers. Not in the table.
- **Sugar beet.** It was the main commercial crop (1946 campaign: about 152,000 ha, 38 million quintals of beet, 5.27 million quintals of sugar [C4]). No CZH state lists `building_sugar_plantation` in `arable_resources`, and in the mod that building is cane. Beet land is carried by the rye farms in Bohemia; the sugar factories are already in the history's `food_industry` levels.
- **Hops.** Žatec (Saaz) and Úštěk hops were a world-known export (general knowledge, GK). No pristine building grows hops; carried by the rye farms in Bohemia.
- **Wheat and barley in Bohemia.** `STATE_BOHEMIA` lists `building_rye_farm` but not `building_wheat_farm`, so the Polabí wheat and malting-barley farms are rye farms here. Both make grain in the model, so the economics are the same.
- **Bohemian wine.** The Mělník and Roudnice vineyards were small (GK). One `building_vineyard` level is 10,000 jobs, far more than they employed, so none is added in Bohemia.
- **Forestry.** Not part of this round (farms, ranches and plantations only). Both states list `building_logging_camp`; the confiscated German forests (995,379 ha in 1945 [C1]) were state-administered. A possible later addition.

## 2. Additions

No CZH state has a farm, ranch or plantation in the pristine history (`common/history/buildings/00_west_europe.txt` for Bohemia and Moravia, `02_east_europe.txt` for Slovakia; CZH is the only owner of all three states), so every row is a new building, not a merge. PMs are the 1946 norm from `building_values_cwp2.md` (no technology needed).

| state | building | levels to add | PMs | owner | net gain | historical basis | certainty | source |
|---|---|---|---|---|---|---|---|---|
| STATE_BOHEMIA | `building_rye_farm` | 60 | pm_simple_farming_building_rye_farm pm_manual_harvesting pm_no_secondary pm_manual_transportation_agro | manor house | 154,860 | Market arable farming of Bohemia: wheat, malting barley and sugar beet in the Elbe lowland (Polabí) and around Prague, Hradec Králové and Pardubice; hops around Žatec; rye and potatoes in the south Bohemian and Bohemian-Moravian uplands. Larger peasant farms, residual estates (zbytkové statky) of the first land reform, church estates until 1947-1948 and the confiscated German farms of the borderlands. Sized as 60% of 300,000 commercial jobs (30% of about 1,024,000 persons active in agriculture in the Bohemian regions, 1946) | medium (workforce), low (commercial share) | C1, C2, C5, GK |
| STATE_BOHEMIA | `building_livestock_ranch` | 20 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 498,460 | Dairy cattle and pig fattening selling milk, butter and meat to Prague, Plzeň and the industrial north; 40% of the Bohemian commercial jobs | low | C2, GK |
| STATE_SLOVAKIA | `building_wheat_farm` | 10 | pm_simple_farming_building_wheat_farm pm_manual_harvesting pm_no_secondary pm_manual_transportation_agro | manor house | 25,810 | Commercial wheat, barley and maize of the Danubian lowland (Žitný ostrov, the lower Váh and Nitra), where the large Hungarian-owned estates were confiscated in 1945-1946 (SNR decree 104/1945, extended by 64/1946) | medium (region), low (size) | C2, C3, C6, GK |
| STATE_SLOVAKIA | `building_livestock_ranch` | 1 | pm_butchering_tools pm_simple_ranch_no pm_standard_fences pm_unrefrigerated | manor house | 24,923 | Cattle and pigs of the southern lowland farms for Bratislava and the Czech market | low | C2, GK |
| STATE_SLOVAKIA | `building_vineyard` | 1 | pm_traditional_growing_vineyard pm_manual_harvesting_plantation pm_no_transport_plantation | manor house | 93,538 | Vineyards of the Little Carpathians (Malé Karpaty: Pezinok, Modra, Rača), the south (Nitra region) and the Slovak part of Tokaj | medium (regions), low (size) | GK |
| **total** | | **92** | | | **797,591** | | | |

## 4. Checks

### Workforce per state (limit: 70% of spare workforce)

Spare workforce computed from `model_final.json` (state pops × work ratio 0.55 − building jobs), as the datapack does.

| state | spare workforce | 70% limit | jobs added | share of spare used | ok |
|---|---|---|---|---|---|
| STATE_BOHEMIA | 2,232,744 | 1,562,921 | 300,000 | 13.4% | yes |
| STATE_SLOVAKIA | 73,309 | 51,316 | 46,000 | 62.7% | yes |
| STATE_MORAVIA | 0 | 0 | 0 | – | yes (nothing added) |

Jobs per level from `building_values_cwp2.md`: rye and wheat farm 3,000; livestock ranch 6,000; vineyard 10,000.

### Arable land (farms, ranches and vineyards take arable land; every type checked against `arable_resources`)

Pristine `map_data/state_regions`: STATE_BOHEMIA in `00_west_europe.txt` (arable_resources rye farm, livestock ranch, vineyard, logging camp), STATE_SLOVAKIA in `02_east_europe.txt` (wheat farm, livestock ranch, vineyard, logging camp).

| state | arable_land | types added (all listed) | farm/ranch/plantation/logging levels already there (all owners) | adding | after | ok |
|---|---|---|---|---|---|---|
| STATE_BOHEMIA | 192 | rye farm, livestock ranch | 0 | 80 | 80 | yes |
| STATE_SLOVAKIA | 129 | wheat farm, livestock ranch, vineyard | 0 | 12 | 12 | yes |
| STATE_MORAVIA | 81 | none | 0 | 0 | 0 | yes |

### Capped resources

None of the added buildings uses `capped_resources`.

## 5. Unverified facts and assumptions

**The commercial share (the main judgement).** No source read in this session gives the share of 1946 Czechoslovak farm output or workforce on market-oriented holdings. The 1930 agricultural census has tables of land by size group, but only their tables of contents were found. The 30% (Czech lands) and 15% (Slovakia) are judgements, low certainty. They rest on:
- the Czech lands' farming being strongly market-oriented (beet, barley, hops, milk), with large peasant farms, about 1,871 residual estates (181,409 ha by 1929 [C7]) and church estates still in place in 1946;
- the 1945 confiscation in the Czech lands of 2,400,449 ha, 1,405,070 ha of it agricultural [C1]. That is about 30% of the 4,751,676 ha of agricultural land counted in 1946 [C2]. This is context, not the basis: most of it was German peasant land being re-allotted to settlers in small holdings;
- Slovakia's peasant structure (56.8% of the population in agriculture in 1930 [C3]), with commercial farming mostly on the southern lowland estates.
Halving or doubling the share is equally defensible. The table scales linearly: each Bohemian 10% is 20 rye farm and about 7 ranch levels.

**The 1946 land reform: who farmed commercially in 1946.**
- Czech lands: presidential decree 12/1945 (21 June 1945) confiscated, without compensation, the farm property of Germans, Hungarians, traitors and collaborators; decree 28/1945 settled it with Czech, Slovak and other Slavic farmers [C1, C6]. In 1946 the borderland farms were held by the National Land Fund or newly allotted (allotments up to about 8-13 ha of arable land, GK; a 1946 amendment proposal speaks of up to 20 ha [C8]). The revision of the first land reform (Act 142/1947) and the new land reform (Act 46/1948, 50 ha ceiling, 432,905 ha) came after 1946 [C1].
- Slovakia: SNR decree 104/1945 confiscated the farm property of Germans, Hungarians and traitors, and decree 64/1946 extended it to all Hungarian-owned land [C6]. The southern estates were therefore mostly under national administration or being re-allotted in 1946.
- So commercial farming in 1946 was overwhelmingly **private peasant farming** (middle and large peasants), plus the remaining residual and church estates and land under state administration (National Land Fund, national administrators). Cooperatives were marketing, credit and processing cooperatives. Production cooperatives (JZD, Act 69/1949) and state farms (státní statky) came from 1949 [C1]. The `manor house` owner follows brief rule 7. Historically the farms were mostly peasant-owned, which the mod has no owner type for; the farm organization methods come from the 1946 land law separately.

**Workforce figures.** [C2] is an OCR page of a 1948 parliamentary print; its region rows add up to the totals given. The Bohemia / Moravia split uses the 1948 regions: Prague, České Budějovice, Plzeň, Karlovy Vary, Ústí nad Labem, Liberec, Hradec Králové, Pardubice and Jihlava taken as Bohemia (1,023,853), Brno, Olomouc, Gottwaldov (Zlín) and Ostrava as Moravia and Silesia (571,516). The Jihlava region straddled the historical border. The Slovak figure (416,905) looks low against Slovakia's peasant population. It may count only those "active" in a narrow sense, or come from Slovakia's separate count of October 1946; not resolved.

**General knowledge (GK), not checked against a source in this session:** the crop regions (Polabí beet and wheat, Žatec hops, the potato uplands, the Haná, Žitný ostrov, the Little Carpathian and Tokaj vineyards, the small Mělník vineyards); the livestock share (about 40% of the commercial jobs in Bohemia, a judgement); settler allotment sizes; the vineyard level in Slovakia (one level is 10,000 jobs, likely more than Slovak wine employed commercially).

**Mapping and method assumptions:**
- Bohemia's grain, beet, hops and potato farms all as `building_rye_farm` (the only farm type Bohemia's state region allows). `pmg_secondary_building_rye_farm` offers `pm_potatoes`, which would suit the uplands but changes the value per level. It was not checked for a technology and is not used.
- First (1946 norm) methods everywhere, though Czech farming was among the more mechanized in the region and CZH has `agricultural_mechanization`. More advanced methods would change the net gain; they are left to the mod's own method assignment.
- The datapack's Moravia figures (more building jobs than workforce) are taken as given; they are a property of the existing history, not of this proposal.

## Sources

- [C1] L. Homolac and K. Tomšík, "Historical development of land ownership in the Czech Republic since the foundation of the Czechoslovakia until present", Agricultural Economics (Zemědělská ekonomika) 62 (2016) 11: 528-536 (first land reform: 1,229,688 ha of agricultural land confiscated by 1922, 638,000 new owners; decrees 5, 12 and 28/1945; 2,400,449 ha confiscated, 1,405,070 ha agricultural and 995,379 ha forest; Acts 142/1947 and 46/1948, 432,905 ha; JZD from Act 69/1949, collectivisation and state farms from 1949): https://agricecon.agriculturejournals.cz/pdfs/age/2016/11/04.pdf
- [C2] National Assembly of the Czechoslovak Republic 1948-1954, print 163, "Tab. 3. Zemědělství" (agricultural holdings, agricultural and forest land, persons active in agriculture on 1 September 1946, by region; Czech lands 944,726 holdings, 4,751,676 ha agricultural land, 1,595,369 persons; Slovakia 527,781, 2,769,277 ha, 416,905; ČSR 1,472,507, 7,520,953 ha, 2,012,274), OCR page: https://psp.cz/eknih/1948ns/tisky/t0163_08.htm
- [C3] Lawrence University course page compiling interwar censuses (1930: 34.64% of Czechoslovakia's population in agriculture, fishing or forestry; Slovakia 56.82%; Ruthenia 66.29%), secondary compilation: https://www2.lawrence.edu/fast/blitstep/History%20277/Interwar_Censuses.htm
- [C4] Czechoslovak Constituent National Assembly, stenographic record of 11 July 1947 (1946 campaign: beet on about 152,000 ha, 38 million q of beet, 5,270,000 q of sugar), seen as a search excerpt: https://psp.cz/eknih/1946uns/stenprot/067schuz/s067022.htm
- [C5] Search excerpt on the interwar Czech sugar industry, journal Dějiny a dějepis (beet concentrated in the Bohemian Polabí and around Prostějov, Kroměříž and Kojetín in Moravia), not read in full: https://journals.muni.cz/dejinyadejepis/article/download/36163/30894/58533
- [C6] Search excerpts on the Beneš and SNR decrees (decree 12/1945 of 21 June 1945 valid in the Czech lands; SNR decree 104/1945; extension to all Hungarian-owned land by SNR decree 64/1946; decree 26/1948 returning up to 50 ha), incl. J. Rychlík's chapter on confiscation and restitution (Ludovika) and Wikipedia, "Beneš decrees": https://openaccess.ludovika.hu/nke/catalog/download/75/787/1953?inline=1 and https://en.wikipedia.org/wiki/Bene%C5%A1_decrees
- [C7] Czechoslovak National Assembly 1929, print 80 (residual estates: 1,871 estates, 181,409 ha, average 86.2 ha), seen as a search excerpt: https://psp.cz/eknih/1929ns/ps/tisky/t0080_24.htm
- [C8] Interim National Assembly 1946, print 144 (proposal to amend decree 12/1945, allotments up to 20 ha of agricultural land), seen as a search excerpt: https://psp.cz/eknih/1946uns/tisky/t0144_02.htm
- GK: general historical knowledge, not checked against a source in this session.
