# Final results

The results from step 14. The code is in `app/optimisation/`: `final_test.py`, `real_weeks.py`, `assumptions.py` and `tiny.py`.

The final year, June 2024 to June 2025, was not used for any tuning. The rules for each test were pushed before it ran, and nothing was tuned afterwards.

## Main test: SR and MBF

10 planning days, 20 runs of each method on each day. Every run tried about 5,000 plans, and its best plan was scored on 1,000 new weeks.

- **MBF** (mean best fitness): the average fitness of the best plan from every run. Higher is better.
- **SR** (success rate): successful runs / all runs. A run is a success if its cost is at least 10% below the cost of the smart timetable, where cost = 1 / fitness - 1.

| Method | MBF | SR | Average cost cut |
|---|---|---|---|
| Smart timetable | 0.693 | | |
| Plain GA | 0.755 | 69.5% (139 of 200) | 26% |
| Hybrid GA | 0.758 | 70% (140 of 200) | 27% |
| Local search | **0.760** | 70% (140 of 200) | 27% |

- The hybrid GA beats the smart timetable (paired t-test on the 10 days, p = 0.005) and the plain GA (p < 0.001).
- The local search is slightly better than the hybrid GA on all 10 days. The gap is only 0.001, but it is steady (p = 0.001).
- Success depends on the day, not on luck. The SR was 0% on 3 days and 95% to 100% on the other 7.

## Check 1: real weeks

Each plan was made from possible weeks only, then used on what really happened. This covers 189 planning days in the final year. The cost is compared with the simple timetable (1.00), and lower is better.

| Method | Cost | Not covered | Essential hours | Unfairness |
|---|---|---|---|---|
| Simple timetable | 1.00 | 95 MWh | 9.2 | 0.58 |
| Hybrid GA | 0.74 | 98 MWh | 1.0 | 0.55 |
| Local search | 0.63 | 78 MWh | 1.0 | 0.55 |
| Smart timetable | **0.56** | **63 MWh** | 1.0 | 0.56 |

- The hybrid GA beats the simple timetable on 93% of the days, but the smart timetable is the best method on average.
- Against the smart timetable, the hybrid GA is better on 42% of the days, equal on 20% and worse on 38%.
- Three days in June 2024 (22, 24 and 25) hurt the hybrid GA most. On 24 June, the real shortage was larger than in all 300 possible weeks.
- Without those 3 days the order stays the same: smart timetable 0.56, local search 0.58, hybrid GA 0.61. The days were picked after seeing the results, so the table above is the main result.

## Check 2: other weights and areas

The same 10 days with 3 runs each, on possible weeks. The numbers show how far the cost is below the smart timetable.

| Case | Hybrid GA | Local search |
|---|---|---|
| Agreed choices (50/30/20, 9 essential areas) | 27.0% | 27.6% |
| Equal weights | 20.5% | 21.3% |
| Grid safety first (70/20/10) | 34.1% | 34.5% |
| Essential first (30/50/20) | 22.9% | 23.7% |
| Fairness first (30/20/50) | 18.2% | 19.0% |
| 6 essential areas | 27.8% | 28.4% |
| 12 essential areas | 25.5% | 25.9% |
| Other area sizes | 31.3% | 31.8% |

The hybrid GA beats the smart timetable in every case, so this does not depend on our exact choices. The local search is slightly ahead every time.

## Check 3: tiny problems

With 7 areas and one evening of 3 hours there are only 181,440 different plans, so the true best is known. The table shows how often each method found it, over 10 problems with 100 runs each.

| Tries per run | Plain GA | Hybrid GA | Local search |
|---|---|---|---|
| 500 | 20.0% | **26.0%** | 15.5% |
| 2,000 | **36.6%** | 30.5% | 20.9% |

- On average, both GAs find the true best more often than the local search. A group of plans probably helps to avoid getting stuck.
- With more tries, the plain GA is better than the hybrid GA.
- The local search was the best method on 1 of the 10 problems.

## What we can say

- The hybrid GA makes much better plans than the simple rules on possible weeks, with any of the weights and areas we tried.
- It is better than the plain GA on the full problem.
- It is not the best method overall. The local search is slightly better on the full problem.

## Weaknesses

- On real weeks, the smart timetable is better on average. One reason is that the possible weeks do not include shortages as large as the worst real ones, but this does not explain the whole gap.
- A possible fix is to make the shortage 50% larger in 1 of every 10 possible weeks. In a small trial on the settings year, which is not in the repository, this left 1.5% less uncovered in extreme weeks and raised the normal cost from 0.409 to 0.416. The fix is not in the code, because the final results had already been seen.
- The areas are simulated, so the results show how the method works, not what a real city would get.
- The settings were tuned for the full problem, not for the tiny ones.
