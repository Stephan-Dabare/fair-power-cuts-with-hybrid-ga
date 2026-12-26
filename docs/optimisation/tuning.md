# Parameter tuning

The decisions from step 13. The code is in `app/optimisation/tune.py`, and the chosen values are in `app/optimisation/hybrid.py`.

## Method

Random search: 15 settings for each GA, the starting values and 14 random ones. Each setting ran once on each of 4 planning days: 15 August 2023, 29 September 2023, 4 March 2024 and 28 April 2024.

- Every GA got 60 runs, and every run tried about 5,000 plans.
- Each plan was scored on 1,000 new weeks, not the 300 it searched on.
- The final year, June 2024 to June 2025, was not used for tuning.

## Chosen values

| Setting | Plain GA | Hybrid GA with hill climbing | Hybrid GA with tabu search |
|---|---|---|---|
| Population | 10 | 10 | 50 |
| Tournament size | 5 | 5 | 3 |
| Crossover rate | 45% | 65% | 51% |
| Mutation rate | 91% | 44% | 54% |
| Changes that are swaps | 23% | 67% | 56% |
| Search steps per generation | | up to 16 | 4 |

## Results

| Method | Worst setting | Starting values | Best setting |
|---|---|---|---|
| Plain GA | 0.564 | 0.598 | **0.640** |
| Hybrid GA with hill climbing | 0.627 | 0.636 | **0.641** |
| Hybrid GA with tabu search | 0.627 | 0.640 | **0.643** |

- The plain GA gained the most from tuning.
- The hybrid GAs depend less on their settings.
- After tuning, the three GAs are almost equal.

## Weaknesses

- Each setting ran only once per day, so the order of the closest settings is partly luck.
- Two computers can differ by about 0.0001 in a score, probably because of rounding.
