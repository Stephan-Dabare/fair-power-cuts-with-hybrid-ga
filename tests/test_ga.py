"""Check that the plain GA always makes legal plans and never loses the best one."""

import numpy as np
import pytest

from scripts.optimisation import ga
from scripts.optimisation.plans import EVENINGS, ITEMS, random_plan


def is_legal(plan):
    return (np.sort(plan) == np.arange(1, ITEMS + 1)).all()


def in_number_order(plan):
    """An easy score for testing: the share of items that sit in their own numbered place."""
    return (plan == np.arange(1, ITEMS + 1)).mean()


@pytest.fixture
def random():
    return np.random.default_rng(0)


def test_order_crossover_keeps_a_section_and_every_item(random):
    mother, father = random_plan(random)[:2]
    for _ in range(100):
        child = ga.order_crossover(mother, father, random)
        assert is_legal(child)
        assert (child == mother).any()


def test_order_crossover_matches_the_lecture_example(monkeypatch):
    class Sections:
        def choice(self, *args, **kwargs):
            return [3, 7]

    monkeypatch.setattr(ga, "ITEMS", 9)
    mother = np.array([9, 3, 7, 1, 6, 2, 8, 4, 5])
    father = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9])
    child = ga.order_crossover(mother, father, Sections())
    assert child.tolist() == [4, 5, 7, 1, 6, 2, 8, 9, 3]


def test_mutation_changes_one_evening_and_keeps_the_parent(random):
    plan = random_plan(random)
    before = plan.copy()
    for _ in range(100):
        child = ga.mutate(plan, 0.5, random)
        assert is_legal(child)
        assert (child != plan).any(axis=1).sum() == 1
        assert (ga.mutate(plan, 1, random) != plan).sum() == 2  # swaps only
    assert (plan == before).all()


def test_selection_prefers_better_plans(random):
    population = list(range(10))
    picked = [ga.select(population, population, 3, random) for _ in range(1000)]
    assert np.mean(picked) > 6


def test_the_ga_improves_and_never_loses_the_best_plan(random):
    start = random_plan(random)
    best, history = ga.run_ga(in_number_order, [start])
    assert best.shape == (EVENINGS, ITEMS)
    assert is_legal(best)
    assert history["best"].is_monotonic_increasing
    assert in_number_order(best) == history["best"].iloc[-1] > 2 * history["best"].iloc[0]


def test_the_same_seed_gives_the_same_plan(random, monkeypatch):
    monkeypatch.setattr(ga, "PLANS", 300)
    start = random_plan(random)
    first, second = [ga.run_ga(in_number_order, [start])[0] for _ in range(2)]
    assert (first == second).all()
