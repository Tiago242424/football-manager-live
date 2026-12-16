# Economy constants and safety levels (from SAFE_T = 17 Dec 2026 00:00 UTC)

Everything here is replayed from the event log by `econ()` in index.html. The browser and the server (engine/econ.js, fml-econ) run the same code, so no manager can change any of it. Events before SAFE_T replay exactly as before; production parity is unchanged (tests/econ_parity_test.py).

## Base income (ECO, daily, human clubs)
| Constant | Value | Meaning |
|---|---|---|
| base | median wage bill of the league × (ECO.k 1.02 + ECO.repK 0.08 × reputation) + ECO.flat €5,000 | Replaces the fixed €100k + €200k × rep (private) and €85k + €40k × rep (public). Your own wages can't raise it. |
| multipliers | unchanged: +5% per management level, +3% per infrastructure level, trait bonuses | |
| ECO.aiInc | €3,000 a day | Computer-run clubs get a small income, so money circulates. |
| ECO.upk | 0.25 | Facility upkeep per level × (1 + 0.25 × level), so big facilities cost more to run. |

## Safety levels (SAFE)
| Lever | Value |
|---|---|
| Income cap | 3× the previous day's median income |
| Cash ceiling | €250m. Income above it is taxed 90%. |
| Inflation tax | Taxes income above the median. It rises 1% per week while world cash grows more than 8% a week, falls 1% otherwise, and is capped at 10%. Alerts fire for inflation or for one club holding more than 25% of the money. |
| Cash floor | −€2m. The board sells the most valuable player to the richest computer-run club at 70% of his market fee. |
| Computer-run clubs | A reserve grant tops them up to at least €0. Below 16 players they sign the best free agents for free. |
| Squad size | 16–30 (was 12–25) for deals, auctions and season trims. |
| Fees | 0.5×–4× market fee (existing band), and a hard cap of 10× the world's median player value. |
| Two human clubs | At most €20m in fees between them per season, both directions. No buy-back within 7 days. At most 2 deals per 14 days (existing). |
| Wages | Renewal at most 3× the fair wage. The wage bill must stay within 70% of daily income (private worlds) or 120% (public worlds). |
| Loans | At most 2, none while in debt, and total debt ≤ 50% of the club's facilities and stadium value. The limit has a floor of €500k (starter allowance), so a club with no built facilities can borrow up to €500k in total. |
| Pro mode | Investment at most €1m a week, and never more than the salary earned. |
| Training | Gains per player of at most 0.12 a day and 1.5 a season (scheduled and campus training sessions share one cap). |
| Commissioner | A `void` event from the league creator returns the player and the fee. |

## Stress test (tests/integrity_engine.mjs, 8 clubs, 2 managers, 28 days)
| League | World cash after 28 days (from €4.0m) | Weekly growth |
|---|---|---|
| Honest, before | €13.1m | about 32%, 25%, 18% |
| Greedy, before | €12.0m | 32%, 25%, 18% |
| Honest, after | €5.0m | 6.1%, 5.8%, 5.4% |
| Greedy, after | €5.0m | 6.1%, 5.8%, 5.4% (greedy renewals and loans are refused) |

The greedy managers renew three players a day at €999,999, take academy and facility loans daily, and bid above their cash.

## ECO2 (from 21 Dec 2026 18:00 UTC)
The balance pass adds a luxury tax, stadium upkeep, a 12% levy, agent fees, a wage cap with amortised fees, 25 registered seniors, release clauses, minimum fees, sealed-bid wage windows (12:00 and 19:00 Lisbon), more free agents, narrower prizes and capped computer-run cash. See docs/research/economy-balance.md and tools/econ_stress.mjs.
