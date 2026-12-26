"""Check that the API gives the page what it needs: areas, a forecast and the GA runs."""

import json

import numpy as np
import pytest
from fastapi.testclient import TestClient

from app import database, main
from app.main import app
from app.optimisation.hybrid import GAS
from app.optimisation.plans import ITEMS

client = TestClient(app)


@pytest.fixture(autouse=True)
def empty_database(tmp_path, monkeypatch):
    """No test may touch the real saved runs."""
    monkeypatch.setattr(database, "RUNS_FILE", tmp_path / "runs.db")


def test_setup_gives_60_areas_and_9_have_essential_services():
    areas = client.get("/api/setup").json()["areas"]
    assert len(areas) == 60
    assert sum(area["essential"] for area in areas) == 9


def test_forecast_gives_6_hours_for_5_evenings_and_bad_weeks_are_worst():
    answer = client.get("/api/forecast?day=2024-05-02").json()
    good, typical, bad = (np.array(answer["shortage"][w]) for w in ("good", "typical", "bad"))
    assert np.shape(answer["demand"]) == bad.shape == (5, 6)
    assert (good <= typical).all() and (typical <= bad).all()


def test_run_streams_every_ga_saves_the_run_and_every_ga_beats_the_greedy_method():
    settings = {"day": "2024-05-02", "weights": [50, 30, 20]}
    answer = client.post("/api/run", json=settings)
    *generations, last = [json.loads(line) for line in answer.iter_lines()]
    assert list(dict.fromkeys(line["ga"] for line in generations)) == list(GAS)
    run = client.get(f"/api/runs/{last['id']}").json()
    assert (run["day"], run["seed"]) == ("2024-05-02", 0)
    timetables = run["results"]
    greedy = timetables.pop("Greedy method")
    assert np.isclose(greedy["fitness"], 0.5)
    assert timetables.keys() == GAS.keys()
    for name, timetable in timetables.items():
        assert (np.sort(timetable["plan"]) == np.arange(1, ITEMS + 1)).all()
        assert timetable["fitness"] > greedy["fitness"]
        best = [line["best"] for line in generations if line["ga"] == name]
        assert (np.diff(best) >= 0).all()
        assert [point[1] for point in timetable["history"]] == best


def test_every_run_gets_the_next_seed(monkeypatch):
    seeds = []

    def no_gas(greedy, areas, demand, shortage, weights, seed):
        seeds.append(seed)
        return []

    monkeypatch.setattr(main, "run_gas", no_gas)
    for _ in range(3):
        client.post("/api/run", json={})
    assert seeds == [0, 1, 2]
    assert [run["seed"] for run in client.get("/api/runs").json()] == [2, 1, 0]


def test_an_unknown_run_gives_404():
    assert client.get("/api/runs/99").status_code == 404
