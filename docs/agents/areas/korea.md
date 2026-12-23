# Korea

**Superseded 23 December 2026:** Korea is a situation of its own again, `je_cwp_sit_kr`; read [situations.md](situations.md). The divided-nation template no longer opens for the two Koreas. The rest of this file is history.

## Design of early December 2026: the divided-nation template

Korea has no bespoke journal entry. Jack's rule of 2 December 2026 ("we'd like all outcomes to be decided by the systems within the game, guided or tracked by journal entries... Reject anything that is an attempt to script history") was applied by a fresh reviewer to the old Korea content (`je_cwp_divided_peninsula` and `je_cwp_two_koreas`). Of 112 items:
- 26 were scripted history: tag-hardwired parties; buttons that started wars, freed countries or annexed; `join_war` and `end_play` options; patron-specific army build-up; a staged Security Council boycott.
- 79 were general mechanics behind a tag gate.
- 7 were generic.

Nothing opened from a general rule. Following the Asia and MENA precedent, both journal entries were removed, along with the war play, the war goal, the bars, buttons, events, modifiers and loc.

What replaces them:
- **`je_cwp_tmpl_divided_nation` (`dn`)**, owned by the Asia thread ([cold-war-templates.md](cold-war-templates.md)), opens for both Koreas once both are sovereign (not subjects, at least minor powers) and claim each other's Korean-homeland states. Wars come from the ordinary claim and diplomatic-play system. Reunification is the other half gone or subject with its capital held; two states is years of peace and good relations.
- **Claims**: `common/history/states/00_states.txt` gives each Korea a claim on the states the other holds (Seoul's two parts are claimed by both). Both Korean regimes claimed the whole peninsula.
- **Flavor**: Korean title, reason and opening-event text through the Asia selectors (`cwp_asia_dn_stk_*`, `cwp_asia_dn_nrk_*` in `cwp_asia_tmpl.txt`, switch set in `cwp_asia_tmpl_effects.txt`, text in `localization/english/cwp/asia/cwp_korea_tmpl_l_english.yml`).
- **Template exclusions removed**: `cwp_tmpl_pair_in_bespoke_je` no longer names the Korea JEs, and `cwp_tmpl_dn_candidate` no longer excludes Korean culture or `cwp_korea_participant`.
- **Reaction event**: the Western reaction to a Korean war (`cwp_rx_fire_korean_war`) now fires on `cwp_rx_korean_war_running` (a Korean-culture country with the template's `cwp_tmpl_dn_war`), not the old `cwp_korea_war` flag.

## Open dependency: leaving the occupation

Both Koreas start as `subject_type_military_occupation` subjects of the USA and the USSR. The template opens only for free countries of at least minor-power rank. The general mission JE for leaving an occupation, `je_cwp_ending_the_occupation`, is gated to Japan (`cwp_occ_is_candidate` requires `c:JAP`). Without it the Koreas are freed only by the occupation pact's AI (`common/diplomatic_actions/cwp_subject_type_military_occupation.txt`, `will_break`): when the subject is rebellious, or after 1956-12-01, which is itself a date rule. So Korea would have no war and no divided-nation JE before about 1957. The JE's owner (minor content) has to generalize it; many other countries (Germany, Austria, Eastern Europe, the former Italian colonies) are also occupation subjects with their own JEs, so the scope is their call. This branch should not land before that.

Two template-owner points (Asia thread), unverified in game: a freshly freed Korea may rank below `minor_power` (`cwp_tmpl_free`), and `cwp_tmpl_ai_cap` (N = 4 countries, so two pairs) can be filled by China and Vietnam first.

## Earlier history

Chapter 1 ("The Korean Question", 1946-1953) and chapter 2 ("The Two Koreas") were built and tuned in November 2026 (git history of this file and of `common/journal_entries/cwp_korea_*.txt`). Findings that still hold: the North needs a real army lead by 1950 (KPA about 135,000 men with T-34s against a ROK army of about 98,000 without tanks); the start gives NRK about 4 barracks levels and STK none; the vanilla `annex_country` goal is occupation-timer enforceable (China's `cwp_ccw_annex_country` avoids it).

## Escalation path (December 2026, on feat/tmpl-dn-paths)

The divided-nation template gained an escalation path (cold-war-templates.md, "Divided nation escalation and peaceful union"). Korean halves switch it on through the Asia setter (`cwp_asia_tmpl_effects.txt`, the same block as Vietnam) and get `cwp_tmpl_dn_tension_rate` = 3 a month (marker `cwp_asia_dn_rate_set`). Tension then reaches the crisis (75) about two years after the JE opens, the scale of 1948-50, instead of the default eight-year climb; the 1946-91 run on the old content had its Korean War only in 1963. The revisionist half is the template's default (the communist half facing a non-communist one). Whether war comes, and who wins, stays with the game.

The occupation exit's Treaty of Friendship first made the Soviet zone a puppet, which would have kept the divided-nation template (two sovereign halves) closed for Korea. Jack picked sovereignty plus a 20-year defensive pact instead (fix/occ-friendship-sovereign, 10 December 2026).
