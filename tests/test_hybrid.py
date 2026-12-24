"""Check the local search, and that the hybrid GA uses it on the best plan."""

import numpy as np
import pytest

from scripts.optimisation import hybrid
from scripts.optimisation.ga import improve, run_ga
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
    plan, score = improve(start, in_number_order(start), in_number_order, 500, random)
    assert score == in_number_order(plan) > in_number_order(start)
    assert (np.sort(plan) == np.arange(1, ITEMS + 1)).all()
    assert (start == before).all()


def test_the_hybrid_ga_improves_the_best_plan_and_writes_it_back(random):
    plan = random_plan(random)
    good = improve(plan, in_number_order(plan), in_number_order, 500, random)[0]
    plain = run_ga(in_number_order, [good], size=10, generations=1)[1]["best"]
    with_search = run_ga(in_number_order, [good], size=10, generations=1, tries=100)[1]["best"]
    assert with_search[1] > plain[1]


def test_every_method_tries_about_the_same_number_of_plans(random):
    start = random_plan(random)
    counts = []
    for method, begin in [
        (run_ga, [start]),
        (hybrid.run_hybrid_ga, [start]),
        (hybrid.run_local_search, start),
    ]:
        tried = []
        method(lambda plan: tried.append(1) or in_number_order(plan), begin)
        counts.append(len(tried))
    assert min(counts) > 0.95 * max(counts)
