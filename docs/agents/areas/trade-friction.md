# Trade quarrel (`cwp_tq_`)

Untested in game. An export power sells into the market of the ally that defends it; each good is its own round.

**Opens** (yearly, `cwp_tq_yearly`): an independent country at peace, owner of its own market, holds 15% of world exports of one of eight goods; the largest economy bound to it by a defensive pact or alliance, or leading its bloc, is not communist (the texts speak of mill owners and legislators), has a market of its own, twice its GDP, at least 10% of world imports of that good, imports worth 10% of its own output, and an industry of its own (building level 3). The exporter has one too. The exporter does not own 5 levels of that industry over there yet: such a good is never disputed. Two yearly checks running. AI cap 4; two exporters per patron.

**State** sits on the exporter (`cwp_tq_patron`, `_good`, `_rung`, `_rounds`, `_plants`, `_ver`, `_breach`, `_ease`, `_dealt`...); the patron only has `cwp_tq_e1`, `cwp_tq_e2`. `cwp_tq_refresh` reads both economies once a month into flags `cwp_tq_f_*`; tooltips, buttons and events read only those. Anything about both countries goes there, because it needs `scope:cwp_tq_x` and `scope:cwp_tq_p`.

**Chapters** (`SIT = tq`): complaint, talks, restraint, duties, accord, quiet.

**Knobs** (top of `cwp_tq_values.txt`): export share 0.15, import share 0.10, penetration 0.10, deep 0.25, GDP ratio 2, loudness for a demand 2 (`k_loud`), for the neglect penalty 3 (`k_neglect`); the texts read both, and the shares, live. AI: lobbying from loudness 3 and stage 2, weight 10, so that lobbying alone never keeps a demand away; adjustment aid from 3; duties +20 from 4. Literal in script because texts repeat them: 5 plant levels, 6/12/60 months in complaint (6 and 60 count with decay), 24 months of duties, 36 of accord and quiet, GDP 80%.

**Words.** `loudness` in script is "Pressure" on screen, `flood` is "heavy exports", `rung` is "stage". The good "ships" is `clippers`, what `building_shipyard` makes; `merchant_marine` is the shipping service of ports and is not disputed. Five of the ten pressure lines show only while they count: they start with a line break of their own.

**Endings.** `managed` needs `cwp_tq_dealt`: one round settled by a restraint kept for four years, a plant, structural talks or an accord. Without it (complaints that dried up or stayed low, duties that worked) the quiet entry ends as `faded`, which gives nothing. Structural talks are offered once, at stage 5, and never to a country with free trade (`cwp_tq_wants_laws`); after that the demand is a restraint again. No answer to the currency proposal is a small rise, never the accord.

**Restraint** is the exporter's own export tariff (`high_tariffs`). Where the law allows none, or the tariff is not up after the first month, the modifier `cwp_tq_restraint` replaces it. A player is asked about the tariff left over (`cwp_tq.12`) when the four years end or a plant settles the round; if the whole entry ends before he has answered, the tariff is lifted (`cwp_tq_tariff_left`).

**Duties.** The patron's import tariff goes to High. Is it High already, or does his law allow none, the exporter gets `cwp_tq_surcharge`. An AI patron goes back to the level it had (`cwp_tq_duty_tariff` = low or none), a player lowers it himself.

**Seams.** `cwp_tq.8` option a writes `cwp_ab_easy_money` (60 months) for the property boom (own link commit). Not wired: L9 trade rounds: one more line in `cwp_tq_loudness` and in the status tooltip. L11: replace the body of `cwp_tq_cold_war_on`.

**Launch checks.** How often do `clippers` flood (never measured; the run behind the design measured `merchant_marine`); does pressure 2 bring a demand in most runs; how often is each ending reached; do both entries survive the month in which they open; does `market ?= { owner ?= root }` hold for Japan and the USA. Do `mg:` shares and imports read as expected (`event cwp_tq.99 JAP`, debug.log); does `high_tariffs` lower exports within a year (if not, add `cwp_tq_restraint` as well); does an AI keep the level; is a plant counted when its owner is a foreign company or investor; the status tooltip (20 to 28 lines) fits.
