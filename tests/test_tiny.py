"""Check the tiny problems and the search through every plan."""

import numpy as np
import pytest

from scripts.optimisation.ga import Settings, run_ga
from scripts.optimisation.tiny import ITEMS, best_fitness, make_problem, new_plan


def test_every_plan_is_checked():
    target = np.random.default_rng(1).permutation(ITEMS) + 1
    first, second = sorted([list(target).index(8), list(target).index(9)])
    target[[first, second]] = 8, 9
    tried = []

    def share_in_place(plan):
        tried.append(1)
        return (plan == target).mean()

    assert best_fitness(share_in_place) == 1
    assert len(tried) == 181_440


def test_swapping_the_dividers_changes_nothing():
    fitness = make_problem(0)
    assert fitness(np.array([[1, 2, 8, 3, 4, 9, 5, 6, 7]])) == pytest.approx(0.5)
    first = fitness(np.array([[3, 8, 1, 2, 5, 9, 4, 6, 7]]))
    assert first == fitness(np.array([[3, 9, 1, 2, 5, 8, 4, 6, 7]]))


def test_the_ga_makes_legal_plans_for_a_tiny_problem():
    fitness = make_problem(0)
    tried = []

    def count(plan):
        tried.append(1)
        return fitness(plan)

    plan = run_ga(count, [], Settings(population=10, tries=20), plans=200, new_plan=new_plan)[0]
    assert 180 < len(tried) < 220
    assert plan.shape == (1, ITEMS)
    assert (np.sort(plan) == np.arange(1, ITEMS + 1)).all()
