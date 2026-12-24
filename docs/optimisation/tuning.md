# Parameter tuning

The decisions from step 13. The code is in `scripts/optimisation/tune.py`, and the chosen values are in `scripts/optimisation/hybrid.py`.

## Method

Random search: 15 settings for each method, the starting values and 14 random ones. Each setting ran once on each of 4 planning days: 15 August 2023, 29 September 2023, 4 March 2024 and 28 April 2024.

- Every method got 60 runs, and every run tried about 5,000 plans.
- Each plan was scored on 1,000 new weeks, not the 300 it searched on.
- The final year, June 2024 to June 2025, was not used.

## Chosen values

| Setting | Plain GA | Hybrid GA | Local search |
|---|---|---|---|
| Population | 10 | 20 | |
| Tournament size | 5 | 5 | |
| Crossover rate | 45% | 62% | |
| Mutation rate | 91% | 45% | |
| Changes that are swaps | 23% | 49% | 98% |
| Local search tries per generation | | 200 | |

## Results

| Method | Worst setting | Starting values | Best setting |
|---|---|---|---|
| Plain GA | 0.746 | 0.755 | **0.772** |
| Hybrid GA | 0.768 | 0.776 | **0.777** |
| Local search | 0.772 | 0.775 | **0.777** |

- The plain GA gained the most. Its three best settings all had a population of 10 and a tournament of 5.
- The hybrid GA and the local search barely changed, so they are not sensitive to their settings.
- The hybrid GA was worst with only 25 local search tries per generation.

## Weaknesses

- Each setting ran only once per day, so the order of the closest settings is partly luck.
- The hybrid GA and the local search are still tied (0.7765 and 0.7773). Step 14 compares them with repeated runs.
- Two computers can differ by about 0.0001 in a score, probably because of rounding. This did not change the chosen values.
