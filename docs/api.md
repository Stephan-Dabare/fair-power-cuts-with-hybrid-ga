# API

The API links the Power Share page to the Python code. It is a small FastAPI app in `app/main.py`.

## What the page can ask for

| Address | What it does | What it returns |
|---|---|---|
| `GET /api/setup` | Runs when the page opens | The 60 areas and the 3 planning days |
| `GET /api/forecast?day=2024-05-02` | Forecasts 5 evenings and simulates the shortages | Demand, and the shortage in a good, a typical and a bad week, in MW |
| `POST /api/run` | Runs the greedy method, the plain GA and the two hybrid GAs | Every timetable with its scores, and the fitness per generation of every GA |

`POST /api/run` needs a planning day and the three weights:

```json
{"day": "2024-05-02", "weights": [50, 30, 20]}
```

## What happens in one GA run

1. **Forecast:** load the demand forecast for the 5 evenings.
2. **Simulation:** make 300 possible weeks.
3. **Optimisation:** each method searches for the timetable with the best fitness on those weeks.
4. **Evaluation:** score every timetable on 1,000 new possible weeks.

## Choices

- **FastAPI:** it is written in Python like the rest of the code, and it also serves the page.
- **Three planning days:** one with a small, one with a medium and one with a large shortage. None of them are in the final test.
- **One request for a whole run:** the page waits up to about 30 seconds for the answer, then draws the fitness curve.

## Limitations

- The page does not show the search live. The curve is drawn after the run has finished.
- The Results page shows recorded test results, because those tests need hundreds of runs.
- The API is for a demo on one computer. It has no login and no error messages for wrong input.
