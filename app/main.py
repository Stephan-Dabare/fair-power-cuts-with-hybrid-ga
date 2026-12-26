"""The API that gives the Power Share page its data. Start it with `uv run fastapi dev`."""

import numpy as np
import pandas as pd
from fastapi import FastAPI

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
