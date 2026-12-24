# Factions of the ruling party (`cwp_pf_`, `je_cwp_pf_factions`)

Untested in game. The sequel of the dominant-party entry: a party that no opposition can beat is beaten from inside. Three named bosses, one leader, and a count of how often each of the others was passed over.

**Opens** by script only (`cwp_pf_yearly`, at once): the country has `cwp_tmpl_dp_entrenched` (the ending `entrenched`, 120 months), a franchise and no one-party law, is no subject, and no group outside the government beats the leading group (see The result of an election). Ten years before it returns, as long as the modifier lasts, or the group that beat the party would inherit the story; at most four AI countries. While it is open, `cwp_tmpl_dp_done` is kept set so that no dominant-party entry opens; at the end it is set to five years. In the measured run Japan was not entrenched by 1991: tune the dominant-party template, not this entry.

**State.** The leading group carries `cwp_pf_lead`. `cwp_pf_a` is always the party's leader, `cwp_pf_b` and `cwp_pf_c` are the two others; the counts `cwp_pf_n_a`, `_b`, `_c` sit on the country and move with the boss. `cwp_pf_sync` runs monthly and follows the engine: a leader it chose itself, bosses who died or left, empty places (filled with the most popular politician, else a created one). Bosses get a career of 12 years from the day they join, because vanilla politicians retire after 5 to 10 and nobody would be passed over twice.

A monarch is never a boss. The country variable `cwp_pf_party_ig` holds the group for the texts. After an event nothing moves the places for four months (`cwp_pf_quiet`), because an open event names people and its options act on places.

**The result of an election** is read three months after `on_election_campaign_end` by `cwp_pf_holds`: the marked group is in the government, and the strongest group there is itself, a member of its party or a partner of the same camp (`cwp_pf_leads`), and no group outside it has 5 points more clout than that strongest group (`cwp_pf_beaten`, knob `cwp_pf_beaten_margin`; the 5 is also written in the loc). The second test is there for a player, or a slow AI, that never reforms the government after a lost vote. `machine` needs `cwp_pf_holds` too.

**The split** needs a boss passed over twice, approval of the leading group under 3, and a scandal of the last 36 months with two or more envelopes; or three times and approval under 0. Then 8% a month. The rebel moves to the strongest group outside the government and leads it (never the army; the trade unions only if there is no other); an election is called in three months. **The Kingmaker** (`cwp_pf.4`) waits a year and until the boss who denied the scandal has lost the post.

**Knobs** are at the top of `common/script_values/cwp_pf_values.txt`. The AI weight of "Reform the electoral law" (10) sits in `cwp_pf.2`. A hand simulation (approval under 3 about half to two thirds of the time, 6% of elections lost) gave split 19 to 25, survived 9 to 12, machine 35 to 44, reformed 12 to 16, voted out 14 to 15. It was made before the clout test, the four-month pause and the trade-union rule: expect more `split` and `voted_out`, fewer `survived_split`; tune with `cwp_pf_beaten_margin`. Measure how often the leading group is under 3 in the first observer run.

**Seams.** A property crash (`cwp_ab_burst`) counts as a big scandal (own link commit). So does a patronage deal that comes out (`cwp_deal_exposed`, link commit).

**Launch checks.** cwp_pf.1 shows three names and counts; the elected boss leads the group (and the government) and the engine does not put the old one back; after the split the rebel leads the other group; the election comes; the entry ends three months after it, also if the government is not reformed; the tooltip names the group and both clouts.

**Console.** `cwp_pf.90` opens, `.91` through the ordinary conditions, `.92` every condition of the split (some days after .90), `.93` a scandal with four envelopes, `.99` writes the numbers to debug.log.
