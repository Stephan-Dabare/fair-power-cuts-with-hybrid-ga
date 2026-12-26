# Hybrid GA

The decisions from step 12. The code is in `app/optimisation/ga.py` and `app/optimisation/hybrid.py`.

The hybrid GA is the plain GA with one extra step. In every generation, the best plan is improved by a local search before the children are made.

| Part | Choice |
|---|---|
| Local search | One small change at a time, 200 tries. A change is kept if the score does not drop |
| Improved plan | Replaces the old one in the population (Lamarckian) |
| Population | 20 plans: the 3 simple rules and 17 random plans |
| Stop | After 23 generations, about 5,000 plans |
| Selection, crossover, mutation | Same as the plain GA |

These are the starting values. The tuned values are in `tuning.md`.

## The rival

The same local search also runs on its own, starting from the smart timetable. It shows how much of the gain comes from the GA part. Every method tries about 5,000 plans, so the comparison is fair.

## Example: 2 May 2024, scored on 1,000 new weeks

| | Smart timetable | Plain GA | Local search | Hybrid GA |
|---|---|---|---|---|
| Not covered | 495 MWh | 482 MWh | 476 MWh | 481 MWh |
| Essential hours | 5.8 | 5.3 | 5.1 | 5.1 |
| Unfairness | 0.66 | 0.65 | 0.59 | 0.59 |
| **Fitness** | **0.634** | **0.642** | **0.651** | **0.650** |

These plans used the starting values. The tuned values give 0.649 for the plain GA, 0.651 for the local search and 0.650 for the hybrid GA.

## Comparison on 6 planning days

The days are from June 2023 to June 2024, with 3 runs of each search on each day. These trials are not in the repository.

| Method | Average fitness |
|---|---|
| Smart timetable | 0.66 |
| Plain GA | 0.70 |
| Local search | 0.71 |
| Hybrid GA | 0.71 |

- The hybrid GA beats the plain GA with the same number of plans.
- It does not depend on the simple rules. From random plans only it still reached 0.71, while the plain GA reached 0.53.
- Improving every child instead of only the best plan scored 0.70.

## Weaknesses

- The hybrid GA does not beat the local search. The average gap was 0.001, and the local search was slightly ahead in 13 of 18 runs. So far, the gain comes from the local search and not from the GA part.
- Both were tuned with the same effort in step 13 and compared again in step 14. The local search stayed slightly ahead. See `results.md`.
