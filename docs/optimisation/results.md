# Final results

The results from step 14. The code is in `app/optimisation/final_test.py`.

## SR and MBF

10 planning days from the final year (June 2024 to June 2025), with 20 runs of each GA on each day. Every run tried about 5,000 plans, and its best plan was scored on 1,000 new weeks.

- **MBF** (mean best fitness): the average fitness of the best plan from every run. Higher is better.
- **SR** (success rate): successful runs / all runs. A run is a success if its cost is at least 10% below the cost of the greedy method, where cost = 1 / fitness - 1.

| Method | SR | MBF | Average cost cut |
|---|---|---|---|
| Hybrid GA with hill climbing | **78%** (156 of 200) | **0.625** | 28.6% |
| Hybrid GA with tabu search | 74% (148 of 200) | 0.623 | 28.1% |
| Plain GA | 73.5% (147 of 200) | 0.622 | 27.9% |
| Greedy method | 0% (the benchmark) | 0.533 | |

Paired t-tests on the 10 daily averages:

| Comparison | Days ahead | p |
|---|---|---|
| Each GA against the greedy method | 10 of 10 | 0.006 |
| Hill climbing against the plain GA | 10 of 10 | 0.014 |
| Hill climbing against tabu search | 10 of 10 | 0.002 |
| Tabu search against the plain GA | 5 of 10 | 0.314 |

Success depends mostly on the day. No GA succeeded on 6 September 2024 or 21 April 2025, and the hill climbing hybrid succeeded in every run on 7 of the other 8 days.

## What we can say

- All three GAs make clearly better plans than the greedy method on possible weeks.
- Hill climbing gave a small gain over the plain GA in this test.
- Tabu search and the plain GA are a tie.

## The final year was used more than once

The methods changed after earlier tests on the same 10 days, so these results are not a completely fresh test. The settings were never tuned on the final year.

| Earlier or extra test | SR | MBF |
|---|---|---|
| Hybrid GA with stochastic hill climbing | 80% | 0.627 |
| Stochastic hill climbing without a GA | 80% | 0.629 |
| A second version of the hill climbing hybrid, with other settings | 74% | 0.624 |
| A second version of the tabu search hybrid, with other settings | 72% | 0.624 |

- The stochastic version tries one random change at a time, so it makes many more steps with the same 5,000 plans. It was replaced because I chose to compare normal hill climbing with tabu search, not because it scored worse.
- In the second version, hill climbing was not clearly better than the plain GA (p = 0.13). Its gain is therefore small and depends on the settings.
- In the first test, a success was measured against the same greedy plan, but the fitness used another baseline. The hybrid GA had an SR of 70%.

## Weaknesses

- The test uses possible weeks only, so it does not show how well a plan works in a real week. In an early check on 189 real weeks, the greedy method had a lower cost than the hybrid GA of that time.
- The areas are simulated, so the results show how the method works, not what a real city would get.
