# Demand forecast

The decisions and results from step 5. The code is in `scripts/forecasting/forecast.py`, `scripts/forecasting/evaluate_forecast.py` and `scripts/forecasting/compare_models.py`.

## What it predicts

- Demand for each hour from 17:00 to 22:00, for the next 5 evenings.
- The forecast is made at the start of day 1, using data up to the end of the day before.
- The score is the average percentage error (MAPE), on measured hours only.

## How the data is split

| Use | Period |
|---|---|
| Learn | January 2018 to 17 June 2023 |
| Choose the model and settings | 18 June 2023 to 17 June 2024 |
| Final test | 18 June 2024 to 17 June 2025 |

The split is by time, so the model never learns from days after the ones it is tested on. Before the final test, the model was trained again on all data up to 17 June 2024.

## Inputs

- Which evening (1 to 5) and which hour
- The last known evening, the same hour last week, and the average of the last 28 evenings
- Day of the week and day of the year
- Days to or from each Eid

The model predicts demand as a share of the average of the last 7 evenings. Demand grows every year, and decision trees cannot predict values above those they have seen.

Average error as each group of inputs was added, on the year used to choose settings:

| Inputs | Error |
|---|---|
| Recent demand only | 7.5% |
| + day of the week | 7.1% |
| + time of year | 6.8% |
| + Eid | 6.5% |

Ramadan was also tried as an input. It did not help, so it was removed. In an early trial, other public holidays and last year's demand did not help either. Those trials are not in the repository.

## Model

| Model | Error on the year used to choose settings |
|---|---|
| Ridge (linear) | 7.3% |
| Random forest | 6.6% |
| Gradient boosting | 6.5% |

Gradient boosting was chosen because it trains in seconds and can directly minimise the average error. Random forest is almost as accurate.

Run `uv run python -m scripts.forecasting.compare_models` to rebuild both comparison tables.

## Final test

Average error in %, from 18 June 2024 to 17 June 2025:

| Method | 1 | 2 | 3 | 4 | 5 | Average |
|---|---|---|---|---|---|---|
| Our model | 4.5 | 5.6 | 6.1 | 6.5 | 6.7 | **5.9** |
| Average of last 7 evenings | 7.0 | 7.7 | 8.1 | 8.4 | 8.6 | 8.0 |
| Last known evening | 5.6 | 7.5 | 8.5 | 9.3 | 9.8 | 8.1 |
| Same hour last week | 9.0 | 9.0 | 9.0 | 9.0 | 9.0 | 9.0 |

The success rule, set before the test, was to beat the best simple method on average. The model does, and it wins on all 5 evenings.

The final year was run again after the code was simplified. Nothing was tuned after seeing it, and the average stayed at 5.9%.

## Errors saved for the simulation

`data/processed/forecast_errors.csv` lists every forecast beside the measured demand from 19 July 2022. Each year is forecast by a model that never saw that year. A simulated week may only use errors from before that week.

## Weaknesses

- The typical error is 740 MW, while a typical evening shortage is about 225 MW. The forecast alone cannot show how large a shortage will be, so the plan must be tested on many simulated weeks.
- Forecasts are about 187 MW too high on average. The simulation must correct for this.
- The error is about 15% within 3 days of Eid, on the year used to choose settings.
- There is no weather data. On 27 May 2024, Cyclone Remal cut demand to about 4,300 MW and the error was about 249%.
- After the blackout on 4 October 2022, some forecasts are missing for 11 evenings. Three of those evenings have none.
- An earlier prototype of this project had already been scored on January to June 2025, so that part of the final test was not completely new.
