"""Check that a saved run comes back unchanged, and that the newest run is first."""

import pytest

from app import database

SCORES = {"not_covered": 494.5, "essential_hours": 3.2, "unfairness": 0.9}
RESULTS = {
    "Plain GA": {**SCORES, "fitness": 0.52, "plan": [[2, 1]], "history": [[10, 0.5, 0.4]]},
    "Greedy method": {**SCORES, "fitness": 0.5, "plan": [[1, 2]], "history": None},
}


@pytest.fixture(autouse=True)
def empty_database(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "RUNS_FILE", tmp_path / "runs.db")


def test_a_saved_run_comes_back_unchanged():
    run = database.load_run(database.save_run("2024-05-02", [50, 30, 20], 7, RESULTS))
    assert run["results"] == RESULTS
    assert (run["day"], run["seed"]) == ("2024-05-02", 7)
    assert (run["grid_safety"], run["essential_services"], run["fairness"]) == (50, 30, 20)


def test_the_newest_run_is_first():
    assert database.list_runs() == []
    for day in ("2024-03-06", "2024-04-24"):
        database.save_run(day, [50, 30, 20], 0, RESULTS)
    runs = database.list_runs()
    assert [run["day"] for run in runs] == ["2024-04-24", "2024-03-06"]
    assert runs[0]["fitness"] == {"Plain GA": 0.52, "Greedy method": 0.5}


def test_an_unknown_id_gives_none():
    assert database.load_run(99) is None
