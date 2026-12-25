"""Check that every case changes only what its name says."""

import numpy as np
import pytest

from scripts.optimisation.assumptions import AGREED, CASES
from scripts.optimisation.fitness import WEIGHTS, make_fitness, measure, simple_rota
from scripts.optimisation.rules import protected_rota
from scripts.simulation.areas import make_areas


def test_every_case_changes_one_choice():
    assert AGREED["weights"] == tuple(WEIGHTS)
    for name, case in CASES.items():
        changed = [key for key in AGREED if case[key] != AGREED[key]]
        assert len(changed) == (name != "Agreed choices")
        assert sum(case["weights"]) == pytest.approx(1)


def test_the_fitness_uses_the_given_weights():
    areas = make_areas()
    demand = np.full((2, 5, 6), 10_000.0)
    week = demand, demand * np.array([0.05, 0.12])[:, None, None]
    plan = protected_rota(areas)
    essential_only = make_fitness(areas, *week, weights=(0, 1, 0))(plan)
    ratio = measure(plan, areas, *week)[1] / measure(simple_rota(), areas, *week)[1]
    assert essential_only == pytest.approx(1 / (1 + ratio))
