# Fitness function

The decisions from step 9. The code is in `app/optimisation/fitness.py`.

## The three objectives

Each one is measured in every possible week, then averaged. Lower is better.

| Objective | Weight | How it is measured |
|---|---|---|
| Grid safety | 50% | Shortage not covered, in MWh |
| Essential services | 30% | Hours of cuts in the 9 essential areas |
| Fairness | 20% | Standard deviation of the weekly hours cut among the 51 ordinary areas |

## The score

The objectives have different units, so each one is divided by the result of a simple timetable on the same weeks. It has 10 areas an hour in number order, and each evening starts 12 areas later. An operator could do this without a GA.

- cost = 0.5 × uncovered + 0.3 × essential + 0.2 × unfairness
- fitness = 1 / (1 + cost)

The simple timetable always scores 0.5, so a useful plan must score higher. The fitness is never negative and higher is better, so it works with roulette selection and with MBF. Scores can only be compared on the same possible weeks.

## Example: 1,000 possible weeks from 2 May 2024

| | One random plan | Simple timetable |
|---|---|---|
| Not covered | 5,275 MWh | 847 MWh |
| Essential hours | 14.6 | 20.9 |
| Unfairness | 0.96 | 0.77 |
| **Fitness** | **0.22** | **0.50** |

The random plan cuts essential areas less only because it leaves much more of the shortage uncovered.

## Why the worst weeks do not count extra

A score with 70% average and 30% worst 1 in 10 weeks was also tried, on two planning days. The worst weeks improved by about 2% on one day and not at all on the other. The simpler average was kept. That trial is not in the repository. The worst weeks will still be reported in the results.

## Weaknesses

- The 50/30/20 weights are a judgement. Step 14 can test other weights.
- In mild weeks the simple timetable leaves very little uncovered, so small differences count a lot. Tests should use planning days with real shortages.
- Cutting more power than needed is not scored.
