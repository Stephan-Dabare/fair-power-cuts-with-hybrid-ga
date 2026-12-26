# Fair power cuts with a hybrid GA

When there is not enough electricity, some areas must be cut. This project makes a fair timetable of power cuts for 60 areas over 5 evenings, without knowing exactly how large the shortage will be.

1. **Forecast:** machine learning predicts the demand.
2. **Simulation:** past errors and shortages give 300 possible weeks.
3. **Optimisation:** a genetic algorithm (GA) looks for the best timetable. Two hybrid versions add hill climbing or tabu search.
4. **Evaluation:** the timetable is tested on new weeks, using SR and MBF.

## Run it

You need [uv](https://docs.astral.sh/uv/). Prepare the data once:

```
uv run python -m app.forecasting.cleaning
uv run python -m app.forecasting.evaluate_forecast
```

Start the Power Share page, then open http://127.0.0.1:8000:

```
uv run fastapi dev
```

Run the tests:

```
uv run python -m pytest -q
```

## Folders

| Folder | What is inside |
|---|---|
| `app/` | The code: forecasting, simulation, optimisation and the API |
| `frontend/` | The Power Share page |
| `tests/` | The tests |
| `docs/` | The design, the results and the progress record |
| `data/` | The power data and its source |

The areas are made up. The power data is real and comes from Bangladesh (see `data/README.md`).
