# Plain GA

The decisions from step 11. The code is in `app/optimisation/ga.py`.

| Part | Choice |
|---|---|
| First population | 10 plans: 1 from the greedy method and 9 random plans |
| Selection | Tournament of 5 |
| Crossover | Order crossover in every evening, for 45% of children |
| Mutation | Swap two items or move one item in one evening, for 91% of children |
| Survivors | The best 2 plans are kept, 8 are new |
| Stop | After about 5,000 plans (624 generations) |

These are the tuned values from `tuning.md`. Order crossover and these mutations keep every area exactly once per evening, so no plan needs repair.

The GA searches on 300 possible weeks to stay fast. The result is then scored on 1,000 new weeks.

## Example: 2 May 2024, scored on 1,000 new weeks

| | Greedy method | Plain GA |
|---|---|---|
| Not covered | 495 MWh | 482 MWh |
| Essential hours | 5.8 | 4.7 |
| Unfairness | 0.66 | 0.61 |
| **Fitness** | **0.500** | **0.522** |

## Weaknesses

- The plain GA needs the greedy plan as a start. In an early trial that started only from random plans, it did not reach the greedy method.
- The plans become alike quickly, so crossover then has little to combine.
