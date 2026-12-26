"""The API that gives the Power Share page its data. Start it with `uv run fastapi dev`."""

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.database import list_runs, load_run, save_run
from app.optimisation.fitness import make_fitness, measure
from app.optimisation.greedy import greedy_method
from app.optimisation.hybrid import run_gas
from app.simulation.areas import make_areas
from app.simulation.scenarios import load_weeks, make_scenarios

# Past days with a small, a medium and a large shortage. The final test does not use them.
PLANNING_DAYS = ["2024-03-06", "2024-04-24", "2024-05-02"]

app = FastAPI(title="Power Share")


@app.get("/api/setup")
def setup():
    """The 60 areas, and the planning days to choose from."""
    areas = make_areas().reset_index()
    return {"areas": areas.to_dict("records"), "planning_days": PLANNING_DAYS}


@app.get("/api/forecast")
def forecast(day: str = "2024-05-02"):
    """Demand and shortage in MW, with one list per evening and one number per hour."""
    weeks = load_weeks()
    demand = weeks.loc[day, "forecast_mw"].to_numpy().reshape(5, 6)

    _, shortage = make_scenarios(weeks, pd.Timestamp(day), count=1000, seed=1)
    good, typical, bad = np.quantile(shortage, [0.1, 0.5, 0.9], axis=0)
    return {
        "demand": demand.round().tolist(),
        "shortage": {
            "good": good.round().tolist(),
            "typical": typical.round().tolist(),
            "bad": bad.round().tolist(),
        },
    }


class RunSettings(BaseModel):
    day: str = "2024-05-02"
    weights: list[float] = [50, 30, 20]  # grid safety, essential services, fairness


@app.post("/api/run")
def run(settings: RunSettings):
    """Stream one line per generation of every GA. Then save the run and send its id.

    FastAPI sends every yielded item to the page at once.
    """
    areas = make_areas()
    weeks = load_weeks()
    day = pd.Timestamp(settings.day)
    weights = np.array(settings.weights) / sum(settings.weights)
    seed = len(list_runs())  # every run gets a new seed, so no two runs are the same

    possible_weeks = make_scenarios(weeks, day, count=300)
    greedy = greedy_method(areas, *possible_weeks)
    plans = {"Greedy method": greedy}
    histories = {}
    for name, tried, plan, best, average in run_gas(greedy, areas, *possible_weeks, weights, seed):
        plans[name] = plan
        histories.setdefault(name, []).append([tried, best, average])
        yield {"ga": name, "tried": tried, "best": best, "average": average}

    # Score every timetable on new possible weeks.
    new_weeks = make_scenarios(weeks, day, count=1000, seed=1)
    fitness = make_fitness(greedy, areas, *new_weeks, weights)
    results = {}
    for name, plan in plans.items():
        not_covered, essential_hours, unfairness = measure(plan, areas, *new_weeks).tolist()
        results[name] = {
            "plan": plan.tolist(),
            "not_covered": not_covered,
            "essential_hours": essential_hours,
            "unfairness": unfairness,
            "fitness": fitness(plan),
            "history": histories.get(name),
        }
    yield {"id": save_run(settings.day, settings.weights, seed, results)}


@app.get("/api/runs")
def saved_runs():
    """Every saved run, newest first, with the fitness of every method."""
    return list_runs()


@app.get("/api/runs/{run_id}")
def saved_run(run_id: int):
    """One saved run: the settings, and the timetable, scores and history of every method."""
    run = load_run(run_id)
    if run is None:
        raise HTTPException(404, "There is no run with this id")
    return run


app.frontend("/", directory="frontend")
