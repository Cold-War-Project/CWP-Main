# 1946 start laws: as practised, not as written

Jack (2026-12-05, Indonesia playtest): "represent nations' laws not as they aspired to be, but as they were practiced in reality." A 1946 start law describes what the state actually did in 1946, not its constitution's promise. One rule per law group, applied to every country. Packages live in `common/scripted_effects/00_starting_law_packages.txt`; per-country exceptions are `activate_law` lines right after the package line in `common/history/countries/<TAG>.txt`, each with a `# 1946 as practised:` (or `# 1946 sources:`) comment giving the source. A package is changed only when the rule changes the law for every country using it; otherwise the country file overrides.

## The rules

Reference period: practice during 1946, the start year (elections held in 1945-46 count; NRK's November 1946 and TUR's July 1946 votes do).

| Law group | Rule (state of practice in 1946) |
|---|---|
| Distribution of power | The franchise used in the regime's most recent national election, if the regime in force holds elections. Universal suffrage: direct elections with no property or literacy bar for men (results managed or rigged still count, the fraud is modelled by other laws). Census voting: literacy/property bars or indirect two-stage elections. Single-party state: single-list elections. Oligarchy: no popular election of the government (appointed councils, protectorates, revolutionary committees, colonial rule; an election of a constitutional convention that governs nothing, as Newfoundland's 1946 National Convention, does not count). Autocracy: personal rule by decree, with elections at most single-candidate ratifications of the dictator; single-party state needs a ruling party apparatus running list elections. |
| Rights of women | Women's suffrage only where women actually voted in a national election by the end of 1946. Otherwise women in the workplace where civil law gave women legal capacity to work, women own property where religious or customary personal-status law governed women's legal capacity. Limited franchises count: qualified women voting (India 1937, white women in South Africa) give women's suffrage. |
| Citizenship | Multicultural only where minorities had equal civic status in practice (no case in 1946 among the start countries). Racial segregation where a statutory colour bar existed. Cultural exclusion where a broad heritage group were citizens and others excluded. National supremacy for one dominant nation. Subjecthood for colonies, protectorates and traditional monarchies (vanilla's convention). |
| Church and state | Total separation: no established or state-paid church and no religious role in law. Freedom of conscience: an established, state-paid or state-supported church with legal toleration of others. State religion: an official religion with real legal disadvantages for others (proselytism bans, banned worship). State atheism: active suppression. |
| Free speech | Protected speech: free press under legal protection, no censorship. Right of assembly: no state censorship apparatus, or a press limited by licensing or party monopolies (also vanilla's no-apparatus default for traditional states). Censorship: an operating censorship or press-control apparatus. Outlawed dissent: opposition banned and persecuted. |
| Judiciary | Independent judiciary only where courts were institutionally independent and checked the executive in 1946. Judicial interference where ordinary justice was under executive or party control: courts under a ministry (Japan before May 1947), party-nominated lay judges in political courts (CZH, HUN people's courts), courts-martial trying civilians (Greece), revolutionary-war courts (IDS, GUA, VNZ juntas). Collaboration trials before professional special courts in western democracies do not count. |
| Labour associations | Right to associate where unions were legal and operating (independent states; colonial union ordinances are left to the decolonization packages). |

Out of scope here: governance principles (constitutional-monarchy area), economic and institution-level groups (institutions area, `fix/start-institutions`), police and internal security (institutions), lobbying (lobbying area).

## Exceptions kept on purpose

- **Occupation zones and the Soviet-zone DDR** keep their occupation packages' distribution of power (germany area); only church and state changed (church tax and Reichskonkordat continued).
- **RUS, YUG, MGL** keep autocracy although RUS (February 1946) and YUG (November 1945) held single-list elections: `law_single_party_state`'s `on_activate` removes every ruling IG without a party, and at setup no party exists; that is the party-state area's call. NRK has single-party state (with `set_ruling_interest_groups` after it).
- **DAI** keeps oligarchy: the January 1946 election had reserved seats for the nationalist parties and a Viet Minh front list; women's suffrage was given (women voted).
- **EGY** keeps census voting: whether the 1945 election was direct under the restored 1923 law is not settled in the sources checked.
- **DCR** keeps autocracy: Trujillo's single-candidate elections are personal ratifications (rule above), not party-list rule.
- **The rules apply both ways** (Jack's consistency rule): free speech and judiciary were also raised where practice went beyond the package (protected speech for USA, AST, NZL, NEW, FRA, ICL, LUX, PHI and eight Latin American republics; independent judiciary for CHL, URU, COS and the settler-state courts). Kept on right of assembly with a cited limit: CAN (Quebec Padlock Law), ITA (police seizure powers of the 1931 public-security code), IRE (Censorship of Publications Act), FIN (Soviet-led Allied Control Commission), ARG and MEX (state newsprint control), GRE (civil war), and countries without a clear source.
- **PRC** (Chinese Civil War area) and colonial labour and citizenship laws (decolonization area) were not changed.
- **BUL, ROM, POL** keep universal suffrage: mass multi-party elections with fraud (1945-47).

The full per-country inventory and every change with its source are in the commit comments; the audit report is outside the repo.
