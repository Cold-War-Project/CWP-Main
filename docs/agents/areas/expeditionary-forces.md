# Expeditionary forces and limited wars (`cwp_exp_*`)

Built 2026-12-24. **Nothing here has been launched.** A country can fight in somebody else's war without making it its own: Korea, Suez, Cuba in Angola, the Soviet Union in Afghanistan, Desert Storm. Rules only, no tags and no dates. Works without the proxy war branch (`proxy-wars.md`, not landed) and leaves money, arms and patrons to it.

## What the engine allows, and the shape chosen

| Option | Evidence | Verdict |
|---|---|---|
| `join_war = { target side }` on a running war | Vanilla's Enforce Military Access joins an ally to every war of another country, civil wars included; NATO's Article 5 button and the Israel content here use it | **Used.** The joiner is an ordinary ally: it holds no war goal and none is aimed at it, so a defeat takes nothing from its homeland |
| `leave_plays_supporting = <country>` | Vanilla's Congress Poland entry. Documented: leaves every play and war where we support that country, unless we are a primary participant | **Used** to go home. The client must lead its side, so that we do support it |
| `remove_initiator_backers` / `remove_target_backers` | Vanilla's Ezo event calls them on the play of a running war | **Used** as a second way out, two days later, if we are still in (`cwp_exp.90`) |
| `add_war_goal` for the sender | Exists on the play, but every vanilla use is before the war or at its start | Not used. Aims are declared in script and steer modifiers, conditions and the price of leaving |
| `resolve_play_for`, `end_play` | End the whole war | Not used: they decide the client's war by script |
| Giving formations to another country, or capping how many armies go | No effect does either | Not possible. A player may send one army or all of them; so may the AI |
| `create_military_formation` for the client | Works, but raises the client's own units with barracks that stay after the war | Not used for volunteers |
| `teleport_to_front` | Needs a province with a front | Not used. Armies travel by themselves |
| A diplomatic pact | Would end by itself when the war ends, but gives no room for aims, events and endings | A journal entry does this instead |

Two limits follow. The homeland of a sender that **borders the enemy** can be invaded: script can stop demands, not fronts. That is what volunteers are for. And a sender cannot make peace: only the leaders of a war can.

## The two diplomatic actions (`cwp_exp_actions.txt`)

Both need the client's consent, cordial relations or the same camp, 10 battalions, and a war the client leads in which none of our allies, subjects or bloc partners is the enemy (`cwp_exp_war_open`). One commitment at a time, and 24 months between two expeditions (12 after recalled volunteers).

- **Send an Expeditionary Force**: we join that one war. Also needs an interest in the client. Relations -50 with the enemy leader.
- **Send Volunteers**: only for a country that borders the client or an enemy of it. We stay out of the war. The client's army gets offense +10%, defense +15%, morale recovery +15%, times 0.5 to 2 by the size of our army next to its own. Price: 2% of revenue, renewed monthly, and military goods +10%. Nothing happens if the client has no army.

A rebel country can be the target too, if the engine offers diplomacy with it. The AI rates that at 0.3.

## Limited War (`je_cwp_expeditionary_force`)

No bar. The pattern is a mission with a confirming button, next to a set of endings.

- **Aims** (`cwp_exp.1`). *Restore the front*: army offense -10%, war support lost to casualties -25%. *Defeat the enemy*: offense +5%, casualties +25%, and leaving early costs double.
- **Home with honor** (button): the enemy has occupied at most 2% of the client for six months, and the client's army is at least as large as the enemy's. Prestige +5% for three years, but only if the client had lost ground during the expedition.
- **Widen the aims** (button, once): only while the front holds. A friend of the enemy is asked again.
- **Discuss withdrawal** (button, `cwp_exp.3`): leave now; hand the war over within a year; or stay.
- **The bill** (`cwp_exp.2`): when our dead pass 0.005% and 0.05% of the population (at least 1,000), and after 24 and 60 months; six months apart. Reinforce, hold, or hand over. The lines lie between those of the draft (`cwp_draft.1`, [irregular-war-and-draft.md](irregular-war-and-draft.md)). That event counts an expedition as a war of choice and comes on its own.
- **The client leans on us**: its army offense -10% and war support lost to casualties -25% while we are there. Both sides read this before they agree.
- **The war is won**: prestige +5% for five years, but only after six months of expedition or if the client had lost ground during it.
- **Coming home** ends the reinforcements and the costs of reinforcements and training.
- **Leaving early**: prestige -5% (wide aims -10%) for five years; client war support -15, relations -40, army defense -5% and morale recovery -10% for a year, times 1 to 3 by the length of our stay; for ten years it is loath to accept us (-60 for the AI). After a handover: half the prestige, war support -5, relations -20, and the client keeps offense and defense +10% for two years from its start. The client then decides (`cwp_exp.4`): mobilize and fight on, or look for terms (war support -20). The war itself decides if it collapses.

**The other camp answers** (`cwp_exp.5`): two weeks after we arrive, and again when aims widen, one country is asked: a friend of the enemy, neighbors first, then camp leaders. Volunteers (neighbors only), arms (enemy defense +10%, supply use -10%, for two years; costs the sender 2% of revenue) or a protest. A neighbor of the enemy is far more likely to send volunteers once our aims are wide.

**Volunteers Abroad** (`je_cwp_foreign_volunteers`): enter the war openly, or recall them. No prestige is lost either way.

How a war ended is read from four hooks (`on_won_war`, `on_lost_war`, `on_capitulation`, `on_civil_war_won`) that mark a country for 60 days. No pulse runs for countries without one of the two entries.

## The AI, the dial, and the tuned wars

`cwp_exp_ai_dial` (`common/script_values/cwp_exp_values.txt`): 0 = never, 1 = normal, 2 = twice as often and without the limits on tuned wars. It does not bind players.

- **Closed to everybody** (`cwp_exp_war_has_own_content`): the Chinese Civil War, and every war led by a colony fighting its overlord, by a country with `cwp_guerrilla_war`, or by one with its own decolonization entry (`cwp_has_own_decolonization_path`). That covers Indochina, Indonesia and Algeria.
- **Open to the AI only when the client is losing badly** (Jack, 2026-12-31; `cwp_exp_ai_may_enter_war_of`): Katanga and the Arab-Israeli wars, at 15% of the client's land occupied or war support under 20 (5% and 40 elsewhere). Untested. A run must show that outside armies stay the exception and that `katanga` still ends inside its target shares; Arab-Israeli wars have no target shares of their own, so read their endings in the war list. Both numbers are the dial for how often.
- **Closed to the AI below dial 2**: divided nations (Korea, later Vietnam), which have intervention events of their own. A player may send an army there, and an AI may then send arms, but volunteers only at dial 2. For a Korea like 1950 with both armies set the dial to 2 and read `tmpl_divided_nation` in the ledger.
- **Sends** only to its own camp, bloc or pact partner of lower rank that has 5% of its land occupied or war support under 40; at peace itself, 30 battalions and more than the client, debt at most 30% of its limit, positive income, legitimacy 35, and able to reach the client. Not where a nuclear power or a camp leader fights on the other side, unless it borders the client; as a neighbor of the war it prefers volunteers there. At most one new AI commitment in the world every 12 months (`cwp_exp_ai_recent`). That limits the offers only: volunteers sent in answer to an expedition (`cwp_exp.5`) come on top and start the 12 months anew.
- **Leaves**: always when the aims are reached; when war support falls under 25, or under 45 after three years; when debt passes 60% or it defaults. Usually by handover.

## Endings

`expeditionary_force`: `war_won`, `aims_reached`, `negotiated`, `handed_over`, `withdrawn`, `client_lost`, `void`. `foreign_volunteers`: `client_survived`, `client_lost`, `recalled`, `open_war`. Shares per case are in `outcome-targets.tsv`. They are first estimates.

Levers: too many expeditions, dial or `cwp_exp_ai_recent`; `withdrawn` too high, the war support lines in `cwp_exp_withdraw_button`; `aims_reached` too low, `cwp_exp_front_line` and `cwp_exp_front_months`.

## Assumptions and test table

| # | Question | If it fails |
|---|---|---|
| X1 | Does `join_war` work in a civil war? | The entry closes by itself in the first month (`void`) with no charge. Close civil wars in `cwp_exp_war_open` |
| X2 | Do we leave the war within two days, with no truce or demand? | Check `cwp_exp.90`; then use only the backers' effects |
| X3 | Does a country's own capitulation end only its own part in the war? | The entry records `withdrawn` either way |
| X4 | Do the AI's armies go to the client's front? | Lower the AI's interest: dial 0 |
| X5 | Does a war between a client and its enemy end with the right ending? (winner, loser, settlement, civil war lost by the government) | Check the scopes of the four hooks |
| X6 | Is a rebel country offered in the diplomacy panel? | Only `cwp_exp.5` then helps rebels |
| X7 | Do the subjects of a sender follow it into the war? | Accept, or close it for overlords |
| X8 | Does `has_journal_entry = je_cwp_katanga` hold for the countries involved (the entry has no owner)? | No longer matters: `cwp_exp_leader_is_tuned` reads `cwp_katanga_active` and the tags CNG and KTA (2026-12-31) |
| X9 | Screens: both actions in the diplomacy panel, both entries with status line and outcomes, five events | Shorten the text |

When the proxy war branch lands: a sender that leaves could also set `cwp_px_patron_left` on the client (in `cwp_exp_client_is_left`), and `cwp_px.3` then asks the client about a new patron. Not set now, because nothing would read it.
