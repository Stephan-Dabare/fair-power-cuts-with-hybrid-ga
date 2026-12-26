"""The API that gives the Power Share page its data. Start it with `uv run fastapi dev`."""

from fastapi import FastAPI

from app.simulation.areas import make_areas

# Past days with a small, a medium and a large shortage. The final test does not use them.
PLANNING_DAYS = ["2024-03-06", "2024-04-24", "2024-05-02"]

app = FastAPI(title="Power Share")


@app.get("/api/setup")
def setup():
    """The 60 areas, and the planning days to choose from."""
    areas = make_areas().reset_index()
    return {"areas": areas.to_dict("records"), "planning_days": PLANNING_DAYS}
