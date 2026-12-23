# Civil nuclear programs

Branch `econ/civil-nuclear`. Design: the judged spec `reports/econ-audit-2026-12-03/followup/nuclear-je-judged.md` (project files). Jack's goal: a civil program is a necessary step before reactors, because civilian programs can mask or enable a weapons program (Iran). Prefix `cwp_civnuc_`, event namespace `cwp_civnuc`. Untested in game as of 2026-12-03.

## The rule

**A country builds nuclear power plants only once it has an established civil program.** `building_nuclear_power_plant`'s `possible` (state scope, through `owner`) requires `cwp_civnuc_can_build_reactors` (the owner has `cwp_civnuc_established_var`), next to the industry-ban test. The plant shows greyed out with the reason "We have a civil nuclear program". The gate reads the host country, so it covers government, private and foreign construction alike. `unlocking_technologies = { civil_nuclear_power }` still applies. A country with the bomb needs the program too; only the five-year wait is waived.

What happens when a plant fails is in [reactor-accidents.md](reactor-accidents.md); its line in the plant's `possible` bars building on contaminated land and during a moratorium.

The weapons layer is not changed. This content reads `cwp_is_nuclear_power`, `cwp_nuc_has_uranium`, `cwp_nuc_programme_var`, `cwp_nuc_faces_outside_nuclear_power` and `cwp_nuc_has_nuclear_protector`, and sets only its own `cwp_civnuc_*` variables.

## Flow

| Piece | File | What it does |
|---|---|---|
| Decision `cwp_civnuc_establish_commission_decision` | `common/decisions/cwp_civil_nuclear_decisions.txt` | Shown unless established, open, abandoned in the last 5 years, decentralized, revolutionary or under an occupation subject type. Needs the tech or any supplier in the world, a university, peace. Price: `country_bureaucracy_mult -5%` for 24 months (domestic administration). Adds the JE |
| JE `je_cwp_civil_nuclear_programme` | `common/journal_entries/cwp_civil_nuclear.txt` | Pattern 2, competing checklists (vanilla `05_danubian_federation.txt`). Running cost `cwp_cost_s` (2% of weekly revenue, re-sized yearly); benefit `country_weekly_innovation_add = 3`. No bar, no date |
| Outcome A, indigenous | same | `civil_nuclear_power`, university level 2+, uranium (own or a subject's mine, or uranium on sale in our market), JE age 1,825 days or `cwp_is_nuclear_power`. Sets established and indigenous, fires `cwp_civnuc.10` |
| Outcome B, technology transfer | same | The cooperation pact's weekly marker, terms settled, university level 1+. Grants `civil_nuclear_power` (first rung only) if missing; sets established and supplied; runs the dual-use rule |
| Outcome C, abandoned | button `cwp_civnuc_abandon_button` | Usable after 2 years. Free by rule (a withdrawal): the 2% cost ends. 5-year cooldown. A running cooperation pact ends with it (its requirement needs the JE or `cwp_civnuc_supplied_var`) |
| Invalid (hidden) | | Decentralized or an occupation subject type |
| Pact `cwp_nuclear_cooperation` | `common/diplomatic_actions/cwp_civil_nuclear_actions.txt` | Requested by the program country from any `cwp_civnuc_is_supplier` country (indigenous design, a plant, independent or a dominion). Approval required. Recipient pays 25 influence upkeep; recipient plant throughput +10%, supplier prestige +5. Weekly marker `cwp_civnuc_fuel_supplied` (14 days) and `cwp_civnuc_partner` on the recipient. Ends through `requirement_to_maintain` when the events set `cwp_civnuc_terms_refused` or `cwp_civnuc_supply_cut`. 12-month cooldown after a refusal. Lens icon `gfx/interface/icons/lens_toolbar_icons/cwp_nuclear_cooperation.dds` (the engine looks it up by the action key) is a copy of vanilla's `da_knowledge_sharing.dds` |
| Events | `events/cwp_civil_nuclear_events.txt` | `.1` supplier sets terms, `.2` recipient accepts or refuses safeguards, `.10` safeguards after outcome A, `.20` audience reaction, `.21` demand, `.22` embargo, condemn (relations -30) or let rest, `.30` partner starts a weapons program, `.31` fuel cut off, `.40` own design |
| Yearly detector | `common/on_actions/cwp_civil_nuclear_on_actions.txt`, `cwp_civnuc_yearly_detector` | Fuel cut-off (throughput -30% until fuel or an own design), partner's weapons program, diversion count, own fuel cycle after 5 years, own design |

## The reaction rule (dual use)

`cwp_civnuc_check_dual_use`: a program country with `cwp_civnuc_unsafeguarded_var` and no bomb sends `cwp_civnuc.20` once to its audience: countries in a `rivalry` pact with it, adjacent countries at relations poor or worse (both must pass `cwp_rx_can_react` and `cwp_rx_not_recent`), and the other camp's leader (exempt from the recent cap). A safeguarded program draws nothing. Runs after outcome B, `.10b` and a completed national fuel cycle.

## The open questions' defaults (Jack can change them)

1. Technology transfer grants `civil_nuclear_power` only; later rungs are researched.
2. An embargo after rejected safeguards is the pressing country's option (`.22a`, the vanilla `embargo` pact, guarded by `can_create_diplomatic_pact` as in `cwp_afr.22.a`), never automatic.
3. Bomb-holders still need the program; the five-year wait is waived.

## Deviations from the spec

- The cooperation action is also selectable after outcome B by a supplied country without its own design and without fuel (`cwp_civnuc_may_request_cooperation`), so `.31b` "Seek another supplier" works once the JE has closed.
- Outcome B's "terms settled" line also needs no refusal and no cut-off flag, so a refusal cannot complete the route during the marker's last 14 days. `.2b` also clears the marker.
- `.30a`'s cut-off flag lasts 5 years (the spec gave none), so a recipient cut off while its JE is still open is not barred for ever. Because `requirement_to_maintain` also gates proposing, the flag bars the recipient from **every** supplier for those 5 years while the JE is open (the indigenous route stays open); after the JE, `.31b` clears it.
- Interest-group moods reuse `cwp_rx_ig_heeded` / `cwp_rx_ig_overruled` (+-2, five decaying years) through `cwp_rx_ig_mood`.

## Weapons hooks (read by nothing yet)

`cwp_civnuc_has_programme`, `cwp_civnuc_is_safeguarded`, `cwp_civnuc_latent_capability` in `common/scripted_triggers/cwp_civil_nuclear_triggers.txt`; `global_var:cwp_civnuc_diversions`.

## Check on Forge

1. A failing `possible` leaves existing plants standing; the construction AI, private and foreign investors, and company extension buildings (`company_cwp_edf` lists the nuclear plant in `extension_building_types`) respect it.
2. In the pact's `weekly_effect`, `root` is the first country (the recipient). Fallback: set the marker from the supplier side.
3. `requirement_to_maintain` reading the recipient's variables ends the pact within about a week.
4. `market_goods_sell_orders > 0` counts imports. Fallback: `has_potential_supply = yes`.
5. How often the AI evaluates decisions (scale of `cwp_civnuc_ai_interest`). Targets after an observer run: about 5 programs by 1960, 15 by 1975, 25 by 1990.
6. The icon `event_industry.dds` (used by other CWP JEs) and GUI screenshots of the JE panel, the greyed plant and the pact in the diplomacy panel.
