# The World Bank

Built 24 December 2026, untested in game. Organization key `wb`, files `cwp_wb*`. Template and window: [intl-orgs.md](intl-orgs.md).

**Idea.** The IMF looks at a country's accounts. The World Bank looks at whether the thing was built. A loan is for one project, its money comes level by level, and any number of loans run at once.

## Rules

| Step | Rule |
|---|---|
| Members | The IMF's members, copied monthly (`cwp_wb_sync_members`). No admission of its own. |
| Who may ask | War damage (average devastation 10% or more in the last five years) or GDP per capita under 50% of the largest shareholder's. Not in default, debt under half its limit, no IMF program, at peace, no other project, last loan's grace period over. The Bank opens on 25 June 1946 (date gate). |
| What for | Only what the economy lacks: power, railways, ports, dams, grain farms (price of the good more than 10% above base, or infrastructure short). Power, railways and ports always count in a war-damaged country. A country on IDA terms is offered a dam instead of power plants if it has a site. |
| IDA | From 24 September 1960, GDP per capita under 10% of the largest shareholder's: no interest, and schools or hospitals too (one level of the institution, because the mod has no school or hospital building). |
| Decision | Three months, each application on its own clock. Refused if credit has slipped. If the largest shareholder objects (other camp, treaty with the rival leader, poor relations), it chooses in `cwp_wb.2`. |
| Size | 4% of GDP, never more than half the cost (2,200 a construction point); 1 to 10 levels. Schools and hospitals 2%. |
| Payment | An equal part for each level finished since the agreement, checked monthly (`cwp_wb_project_monthly`). If the country gains or loses states, counting starts again from the new total. |
| Lapse | Nothing finished for two years: closed, no loan for five years. |
| Repayment | Three years' grace, then 140% over 15 years (IDA 100% over 30). One ledger a country, one modifier `cwp_wb_service_modifier`. When a new loan's grace ends, the whole debt is spread over that loan's term (`cwp_wb_term`). It goes on after a country leaves. |
| Shareholders | The five largest members have +5 prestige and settle once a year: they pay in what the Bank lent beyond its repayments, or share the surplus, by economic weight. The largest has +1% influence for each project, 10% at most. |
| Withdrawal | If a borrower gives the largest shareholder one of the three reasons, it can withdraw the loan (`cwp_wb.3`). The borrower may ask the rival camp's leader, who pays the rest over two years (+10 prestige, +30 relations); the borrower does not repay that part. If nobody pays, the Bank does not lend to it for three years. |

Historical models: France 1947 (reconstruction), Poland and Czechoslovakia (refused), Aswan 1956 (withdrawn, then Soviet money). None is scripted; no country tag appears.

## Arithmetic (2,200 a point; railway level 800 points = 1.76M)

| Borrower's GDP | Loan | Project | Weekly repayment |
|---|---|---|---|
| 3M | 120,000 | 1 railway level (7% of its cost) | 215, IDA 77 |
| 92M (India) | 3.5M | 4 railway levels (half) | 6,300 |
| 500M | 8.8M | 10 railway levels (half) | 15,800 |

Twenty borrowers with an average loan of 1M over three years take about 7M a year from the five shareholders. If the USA (GDP about 650M) supplies two thirds, that is about 0.7% of its GDP before repayments.

## AI

Borrowers ask through the button (`ai_chance`, higher when war-damaged or poor), prefer a project they are already building, and keep one level of it in the government queue (`cwp_wb_ai_build`: power, railways, ports, dams and grain farms). They never ask for schools or hospitals, because no effect makes the AI raise an institution, and skip a project if the Bank would pay less than an eighth of its cost (GDP under about 5.5M for an 800-point level, 2.75M for ports, 1.4M for farms). Shareholder and rival choose in the events.

## Seams

- **IMF:** a stand-by needs debt of half the limit or more (or default, or bankruptcy near); the Bank needs less. No new Bank loan during `je_cwp_imf_programme`; a running project goes on.
- **European Recovery Program** (`je_cwp_eur_erp`): a grant without conditions on buildings. Both can run.
- **Aid treaties** (`cwp_aid_treaty_*`): a military aid treaty with the rival leader is one of the reasons to object. The Bank signs no treaties.
- **Economy branch `2q9vza`:** no shared files. Its development strategies read tariffs and exports, land reform and seed act on farm throughput; the Bank changes neither. Its idle-treasury builder queues construction sectors only.

## Known limits

- A country that takes over another by event keeps its own project and not the other's.
- A rival pays for one dropped project at a time.
- If the engine counts levels under construction as levels, parts are paid at the start of a level.

## Check in a launch

1. 1946.7 as France: the button is open, the event lists power plants, railways and ports; three months later the project entry appears.
2. Finish a level: the part is paid within a month and the status line counts it.
3. After the project: no charge for three years, then the modifier, and its end after 15 years.
4. No error lines from `cwp_wb_monthly`, from `GetPlayer` texts in observer mode, or from the five `ordered_country` calls.
5. Observer run to 1965: 5 to 30 projects at once, at least 60% completed, some refusals, few defaults among borrowers.
