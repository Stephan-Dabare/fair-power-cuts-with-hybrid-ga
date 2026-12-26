"""The API that gives the Power Share page its data. Start it with `uv run fastapi dev`."""

import numpy as np
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel

from app.optimisation.fitness import make_fitness, measure
from app.optimisation.hybrid import make_plans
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
    """Make a timetable with every method, then score them all on new possible weeks."""
    areas = make_areas()
    weeks = load_weeks()
    day = pd.Timestamp(settings.day)
    weights = np.array(settings.weights) / sum(settings.weights)

    plans, histories = make_plans(areas, *make_scenarios(weeks, day, count=300), weights)

    new_weeks = make_scenarios(weeks, day, count=1000, seed=1)
    fitness = make_fitness(plans["Greedy method"], areas, *new_weeks, weights)
    timetables = {}
    for name, plan in plans.items():
        not_covered, essential_hours, unfairness = measure(plan, areas, *new_weeks).tolist()
        timetables[name] = {
            "plan": plan.tolist(),
            "not_covered": not_covered,
            "essential_hours": essential_hours,
            "unfairness": unfairness,
            "fitness": fitness(plan),
        }
    histories = {name: history.to_dict("list") for name, history in histories.items()}
    return {"timetables": timetables, "histories": histories}


app.frontend("/", directory="frontend")
