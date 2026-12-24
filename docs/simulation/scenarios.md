# Shortage scenarios

The decisions and results from step 7. The code is in `scripts/simulation/scenarios.py` and `scripts/simulation/evaluate_scenarios.py`.

## How one possible week is made

1. Start with the demand forecast for the 5 evenings.
2. Take the forecast error from a similar past week. This also corrects the forecast for being too high.
3. Take the shortage, as a share of demand, from another similar past week.

## Decisions

| Choice | Value | Reason |
|---|---|---|
| When a plan is made | After an evening with a shortage in at least 3 of the 6 hours | That is when a schedule is needed |
| Similar weeks | The 60 past weeks with the closest shortage over the previous 7 evenings | Shortages often continue from one week to the next |
| No looking ahead | Only weeks that ended before the planning day | A real operator cannot see the future |
| Two separate past weeks | One for the error, one for the shortage | 3,600 combinations instead of 60, with about the same accuracy |
| Supply | Not simulated on its own | The data does not show spare supply on evenings without a shortage |

## Check against reality

The method was chosen on the settings year and then checked on the final year. The rule set beforehand was 70% to 90% of days inside the 80% range.

| | Settings year | Final year | Ideal |
|---|---|---|---|
| Planning days | 187 | 189 | |
| Expected shortage | 331 MW | 296 MW | same as real |
| Real shortage | 287 MW | 279 MW | |
| **Inside the 80% range** | 79% | **71%** | 80% |
| Milder than the range | 14% | 16% | 10% |
| Worse than the range | 7% | 13% | 10% |

It passed narrowly, and the method was not changed afterwards. The check was repeated after the code was simplified, with the same result on the final year. Run `uv run python -m scripts.simulation.evaluate_scenarios` to repeat it.

## Weaknesses

- It reacts slowly: too calm in August and September 2024, when shortages were high, and too pessimistic from November 2024, when they fell.
- Using two separate weeks makes the worst weeks about 7% milder. That comparison was a trial and is not in the repository.
- The shortage share is never worse than in the past weeks it uses.
- Demand can jump when power returns to an area. There is no data for this, so it is left out.
- The demand forecast helps only a little, because most of the uncertainty comes from supply.
- Planning days overlap, so 189 days are not 189 separate tests.
