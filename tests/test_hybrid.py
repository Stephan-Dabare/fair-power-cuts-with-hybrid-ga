"""Check the local search, and that the hybrid GA uses it on the best plan."""

import numpy as np
import pytest

from scripts.optimisation import ga
from scripts.optimisation.ga import Settings, improve, run_ga
from scripts.optimisation.hybrid import HYBRID, PLAIN, run_local_search
from scripts.optimisation.plans import ITEMS, random_plan


def in_number_order(plan):
    """An easy score for testing: the share of items that sit in their own numbered place."""
    return (plan == np.arange(1, ITEMS + 1)).mean()


@pytest.fixture
def random():
    return np.random.default_rng(0)


def test_local_search_improves_a_plan_and_returns_its_score(random):
    start = random_plan(random)
    before = start.copy()
    plan, score = improve(start, in_number_order(start), in_number_order, 500, 0.5, random)
    assert score == in_number_order(plan) > in_number_order(start)
    assert (np.sort(plan) == np.arange(1, ITEMS + 1)).all()
    assert (start == before).all()


def test_the_hybrid_ga_improves_the_best_plan_and_writes_it_back(random, monkeypatch):
    monkeypatch.setattr(ga, "PLANS", 100)  # about one generation of the hybrid GA
    plan = random_plan(random)
    good = improve(plan, in_number_order(plan), in_number_order, 500, 0.5, random)[0]
    plain = run_ga(in_number_order, [good], Settings(population=10))[1]["best"]
    with_search = run_ga(in_number_order, [good], Settings(population=10, tries=100))[1]["best"]
    assert with_search[1] > plain[1]


@pytest.mark.parametrize("settings", [PLAIN, HYBRID, Settings(population=10, tries=400)])
def test_the_ga_tries_about_as_many_plans_as_the_local_search(random, settings):
    start = random_plan(random)
    tried = []

    def count(plan):
        tried.append(1)
        return in_number_order(plan)

    run_ga(count, [start], settings)
    by_ga = len(tried)
    run_local_search(count, start)
    by_search = len(tried) - by_ga
    assert 0.95 < by_ga / by_search < 1.05
