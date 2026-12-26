# Final results

The results from step 14. The code is in `app/optimisation/final_test.py`.

The final year, June 2024 to June 2025, was not used for any tuning. The rules for the test were pushed before it ran, and nothing was tuned afterwards.

## SR and MBF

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

## What we can say

- The hybrid GA makes much better plans than the simple rules on possible weeks.
- It is better than the plain GA.
- It is not the best method overall. The local search is slightly better.

## Weaknesses

- The test uses possible weeks only, so it does not show how well a plan works in a real week.
- The areas are simulated, so the results show how the method works, not what a real city would get.
