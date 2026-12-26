# API

The API links the Power Share page to the Python code. It is a small FastAPI app in `app/main.py`.

## What the page can ask for

| Address | What it does | What it returns |
|---|---|---|
| `GET /api/setup` | Runs when the page opens | The 60 areas and the 3 planning days |
| `GET /api/forecast?day=2024-05-02` | Forecasts 5 evenings and simulates the shortages | Demand, and the shortage in a good, a typical and a bad week, in MW |
| `POST /api/run` | Runs the greedy method, the plain GA and the two hybrid GAs, then saves the run | One line for every generation, then the id of the saved run |
| `GET /api/runs` | Lists the saved runs, newest first | The time, day, weights and fitness values of each run |
| `GET /api/runs/1` | Loads one saved run | Its settings, and every timetable with its scores and graph points |

`POST /api/run` needs a planning day and the three weights:

```json
{"day": "2024-05-02", "weights": [50, 30, 20]}
```

## What happens in one GA run

1. **Forecast:** load the demand forecast for the 5 evenings.
2. **Simulation:** make 300 possible weeks.
3. **Optimisation:** each method searches for the timetable with the best fitness on those weeks.
4. **Evaluation:** score every timetable on 1,000 new possible weeks.
5. **Saving:** store the run in the database, so the page can open it again without running the GA.

## Saved runs

The runs are kept in one SQLite file, `data/processed/runs.db`. The code is in `app/database.py`.

| Table | One row for | What it holds |
|---|---|---|
| `runs` | Every run | The time, first evening, three weights and seed |
| `results` | Every method in a run | The timetable, three objectives, fitness and graph points |

When the page opens, it shows the newest saved run. The GA starts by itself only when nothing is saved. The History button opens an older run.

## Choices

- **FastAPI:** it is written in Python like the rest of the code, and it also serves the page.
- **Three planning days:** one with a small, one with a medium and one with a large shortage. None of them are in the final test.
- **A live run:** the API sends one line after every generation, and the page draws it at once. The three GAs run one after another.
- **SQLite:** it is one file, it needs no server, and it comes with Python.
- **A new seed for every run:** the seed is the number of runs saved before it. A GA makes random choices, so each run gives a slightly different result.

## Limitations

- The Results page shows recorded test results, because those tests need hundreds of runs.
- The API is for a demo on one computer. It has no login and no error messages for a wrong day or weights.
- Compare fitness only between runs with the same day and weights, because both change the fitness.
- Saved runs stay the same when the GA code changes. Delete `runs.db` to start again.
