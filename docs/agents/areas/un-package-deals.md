# Package deals on UN admissions, and bloc discipline (`cwp_pkg`)

Built 24 December 2026 on the organization template ([intl-orgs.md](intl-orgs.md)), PROP `un_package`. **Untested in game.** The hook lines below are in place in the shared files.

From 1946 to 1955 the Soviet Union vetoed Western-leaning applicants and the Western majority kept out the Eastern ones. The package of December 1955 admitted sixteen states at once; the Republic of China vetoed Mongolia, and the Soviet Union then kept out Japan.

## Package deal (`je_cwp_un_package`)

| Step | Rule |
|---|---|
| Blocked applicant | Turned down at least once (`cwp_un_rejections`), not a member, not a subject. Its side is Eastern (`cwp_io_in_eastern_camp`) or Western or neutral. Claimants to China's seat are left out: a simple majority without a veto decides on them. |
| Deadlock | Two blocked applicants on each side (`cwp_pkg_deadlock`). The entry appears and names them. |
| Proposal | A permanent member or a blocked applicant, by button: -5% influence for six months. All blocked applicants are on the list. |
| Terms | One to two months. Each permanent member except the sponsor may strike **one** applicant (-15 relations between the two). The permanent member on that applicant's side (its bloc leader, else the one with the best relations) may strike one from the other side in return. A strike in return is not answered in turn. |
| Breakdown | Fewer than two applicants left on a side. |
| Vote | Three months, two thirds, veto. AI permanent members and bloc leaders vote in the first month. |
| Adopted | Every applicant still listed joins the same day through `cwp_un_admit_applicant`; the sponsor gains +10 relations with each. |
| Next one | Two years after a lost vote, one after a breakdown or an adoption. |

**The AI strikes** for a reason the list shows: war, a former province it does not recognize, a claim on its land (85%); it holds China's seat and the applicant is cordial with, or in the bloc of, the other claimant (75%); hostile relations, only if its own side does not gain (50%). If the strike would leave a side with fewer than two applicants, the last two chances fall to 15%. "Gains" means three new members, or as many as the other side. In return it strikes the applicant closest to the first striker, unless that would end the package.

**The AI votes** on one reason (`cwp_pkg_weigh`, shown by `cwp_pkg_vote_reason`): sponsor, dispute with a listed applicant (a permanent member vetoes in 40%), more friends than opponents, its side gains, more opponents (permanent member vetoes in 25%), universal membership.

**The AI proposes** only after a year of deadlock, and more readily each year (`cwp_pkg_propose_chance`). No date plays a part.

## Bloc discipline

A bloc leader in the UN switches a standing call on or off (`cwp_pkg_whip_button`, on `je_cwp_un`): -10% influence while it lasts. It covers applications and packages.

- AI members copy the leader's yes or no. They wait for it: three weeks on an application (seven if the leader is a player), two months on a package. If it abstains they are free.
- The chance to follow is 97%, less 15 or 30 below 50% or 25% cohesion, and less 10 or 40 for relations below cordial or poor (`cwp_pkg_loyalty_chance`). A member that does not follow votes on its own reasons, so it breaks ranks only if those differ.
- Voting the opposite way costs the member 10 relations with the leader, once a year at most and only while they are above poor (-20), and the bloc 2 cohesion, once a month at most for the whole bloc. Abstaining costs nothing. Players are never made to vote.
- An AI leader calls for discipline only at 75% cohesion or more. It ends the call at negative influence, after 12 breaks or below 50% cohesion, and makes no new one for five years. Until 2 January 2027 it never gave up: each member paid every month, with 20 or more applications a year, so the US call of April 1946 (run 936ecc7ab) counted 234 breaks by January 1956, took most members to -100 and the US-led bloc to 4 cohesion. India's call sank its Non-Aligned Movement the same way (run 52f082ad3: 188 breaks by 1962).
- Permanent members are exempt, so a leader cannot borrow a second veto.

## Hooks in shared files

| Where | Line |
|---|---|
| `je_cwp_un`, `on_monthly_pulse`, after `cwp_un_number_permanent_members` | `cwp_pkg_monthly = yes` |
| `je_cwp_un`, buttons | `scripted_button = cwp_pkg_whip_button` |
| `cwp_un_ai_vote`, first line | `cwp_pkg_follow_leader_vote = yes`, then the present body inside `if = { limit = { NOT = { has_variable = cwp_pkg_whipped } } ... }` |
| `cwp_un_member_opposes` | true as well when `cwp_pkg_follows_vote_against = yes`, or `cwp_app_reconsider` takes back a vote that followed the leader |
| `cwp_un_admit_applicant` and `cwp_un_reject_applicant`, first line | `cwp_pkg_check_ranks = yes` (does nothing unless the applicant's ballot is closing) |
| Vote buttons on applications (buttons and `cwp_io_sguis.txt`), in `effect` | `cwp_pkg_whip_warning = yes` (tooltip only) |
| `cwp_io_unanswered_votes` | a branch for `cwp_io_can_vote = { ORG = un PROP = un_package }` |

## Files

`cwp_pkg*.txt` in journal_entries, scripted_buttons, scripted_effects (state layout in the header), scripted_triggers, script_values, static_modifiers, customizable_localization; `events/cwp_intl_orgs/cwp_pkg_events.txt` (players only: `.1` our terms, `.2` answer a strike, `.3` we are listed, `.4` we are struck, `.5` vote, `.6` result, `.7` call for discipline; `.20` hidden, proposes); `localization/english/cwp/diplomacy/cwp_pkg_l_english.yml`.

The texts name six Eastern and twelve other applicants; more are counted, not named. The window's lists hold all.

## Targets (guesses, to tune)

A package adopted by 1965 in 60 to 85% of the runs that reach a deadlock. Endings `un_package`: `adopted`, `vetoed`, `rejected`, `collapsed`. Levers: `cwp_pkg_propose_chance`, `cwp_pkg_strike_chance`, the shares in `cwp_pkg_ai_votes`.

## Check in a launch

- Do two Eastern applicants ever get refused? In 1946 Romania, Hungary, Bulgaria, Albania and Mongolia are occupied or subjects, and subjects cannot apply. Without them there is no deadlock.
- The entry's text height with a full list, and the names after a strike.
- Events 1 and 2: options for real candidates only; the tooltip names who can answer.
- On adoption all join on one day and the entry goes.
- `GetPlayer` texts in observer mode, and `GetCustom` on a country held in a global variable.
- Influence effect and cohesion loss of a call for discipline.
