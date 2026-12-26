# Plain GA

The decisions from step 11. The code is in `app/optimisation/ga.py`.

| Part | Choice |
|---|---|
| First population | 50 plans: the 3 simple rules and 47 random plans |
| Selection | Tournament of 3 |
| Crossover | Order crossover in every evening, for 80% of children |
| Mutation | Swap two items or move one item in one evening, for 50% of children |
| Survivors | The best 2 plans are kept, 48 are new |
| Stop | After 100 generations, about 5,000 plans |

Order crossover and these mutations keep every area exactly once per evening, so no plan needs repair. These are the starting values. The tuned values are in `tuning.md`.

The GA searches on 300 possible weeks to stay fast. The result is then scored on 1,000 new weeks.

## Example: 2 May 2024, scored on new weeks

| | Smart timetable | Plain GA |
|---|---|---|
| Not covered | 495 MWh | 482 MWh |
| Essential hours | 5.8 | 5.3 |
| Unfairness | 0.66 | 0.65 |
| **Fitness** | **0.634** | **0.642** |

## Comparison on 6 planning days

The days are from June 2023 to June 2024. Each search was run twice a day and tried about 5,000 plans. These trials are not in the repository.

| Method | Average fitness |
|---|---|
| Plain GA from random plans only | 0.53 |
| Smart timetable | 0.66 |
| Plain GA | 0.70 |
| Plain GA without crossover | 0.70 |
| Changing one thing at a time, starting from the smart timetable | 0.71 |

## Weaknesses

- The GA needs the simple rules as a start. From random plans it does not reach the smart timetable.
- The plans become alike quickly. On 2 May 2024, the average plan matched the best one in 93% of its places by generation 10. Crossover then has little to combine.
- Changing one thing at a time beats the plain GA. The hybrid GA in step 12 has to beat this search too.
