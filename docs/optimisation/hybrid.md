# Hybrid GAs

The decisions from step 12. The code is in `app/optimisation/hybrid.py`.

A hybrid GA is the plain GA with one extra step. In every generation, a search improves the best plan before the children are made. The improved plan replaces the old one in the population (the Lamarckian model). There are two versions, one with hill climbing and one with tabu search.

## The two searches

In every step, both searches make 50 neighbours. A neighbour is the same plan with one small change.

| | Hill climbing | Tabu search |
|---|---|---|
| Moves to | The best neighbour, only if it is better | The best allowed neighbour, even if it is worse |
| Stops | When no neighbour is better, or after 16 steps | After 4 steps |
| Memory | None | An area that was just moved is blocked for 10 steps, unless moving it gives a new best plan |
| Returns | The last plan | The best plan it saw |

One plan has 10,400 possible swaps, and a whole run only tries about 5,000 plans. Checking every neighbour is therefore too slow, so both searches check a random sample of 50.

Every GA tries about 5,000 plans, and the neighbours count too, so the comparison is fair.

## Settings

| | Hill climbing | Tabu search |
|---|---|---|
| First population | 10 plans: 1 greedy and 9 random | 50 plans: 1 greedy and 49 random |
| Tournament | 5 | 3 |
| Crossover | 65% | 51% |
| Mutation | 44% | 54% |

These are the tuned values from `tuning.md`.

## Example: 2 May 2024, scored on 1,000 new weeks

| | Greedy method | Plain GA | Hill climbing | Tabu search |
|---|---|---|---|---|
| Not covered | 495 MWh | 482 MWh | 494 MWh | 482 MWh |
| Essential hours | 5.8 | 4.7 | 4.7 | 4.7 |
| Unfairness | 0.66 | 0.61 | 0.62 | 0.63 |
| **Fitness** | **0.500** | **0.522** | **0.518** | **0.521** |

This is one run on one day, and the plain GA is slightly ahead. The repeated runs are in `results.md`.

## Weaknesses

- One step costs 50 plans, so the hybrid GAs get far fewer generations than the plain GA (about 20 instead of 624).
- With 4 steps in a generation, the memory of the tabu search has little time to help.
- Only the best plan is improved. The lecture improves every child, but that costs more plans.
