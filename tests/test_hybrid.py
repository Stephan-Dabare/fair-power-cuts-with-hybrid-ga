"""Check hill climbing and tabu search, and that the hybrid GAs use them on the best plan."""

import numpy as np
import pytest

from app.optimisation import hybrid
from app.optimisation.ga import NEIGHBOURS, PLANS, Settings, run_ga
from app.optimisation.hybrid import GAS, hill_climbing, tabu_search
from app.optimisation.plans import ITEMS, random_plan

PERFECT = np.tile(np.arange(1, ITEMS + 1), (5, 1))


def in_number_order(plan):
    """An easy score for testing: the share of items that sit in their own numbered place."""
    return (plan == PERFECT).mean()


@pytest.fixture
def random():
    return np.random.default_rng(0)


@pytest.mark.parametrize("search", [hill_climbing, tabu_search])
def test_a_search_improves_a_plan_and_returns_its_score(random, search):
    start = random_plan(random)
    before = start.copy()
    plan, score, _ = search(start, in_number_order(start), in_number_order, 10, 0.5, random)
    assert score == in_number_order(plan) > in_number_order(start)
    assert (np.sort(plan) == np.arange(1, ITEMS + 1)).all()
    assert (start == before).all()


@pytest.mark.parametrize("search, steps", [(hill_climbing, 1), (tabu_search, 10)])
def test_hill_climbing_stops_at_the_top_but_tabu_search_goes_on(random, search, steps):
    plan, score, used = search(PERFECT, 1, in_number_order, 10, 0.5, random)
    assert used == steps
    assert score == 1 and (plan == PERFECT).all()  # both return the best plan they saw


def test_tabu_search_does_not_go_straight_back(monkeypatch):
    # The first step must leave the top. The second could go back, but that item is blocked.
    options = [[(0.9, "A", {1})], [(0.95, "back", {1}), (0.8, "B", {2})]]
    visited = []

    def check_neighbours(plan, *args):
        visited.append(plan)
        return options.pop(0) if options else [(0, "end", {3})]

    monkeypatch.setattr(hybrid, "check_neighbours", check_neighbours)
    assert tabu_search("top", 1, None, 3, None, None) == ("top", 1, 3)
    assert visited == ["top", "A", "B"]


@pytest.mark.parametrize("search", [hill_climbing, tabu_search])
def test_a_hybrid_ga_improves_the_best_plan_and_writes_it_back(random, search):
    start = random_plan(random)
    settings = Settings(population=10, crossover=0, mutation=0, steps=4)  # only the search works
    best, history = run_ga(in_number_order, [start], settings, search, plans=300)
    assert in_number_order(best) == history["best"].iloc[-1] > history["best"].iloc[0]


@pytest.mark.parametrize("name", GAS)
def test_every_ga_tries_about_5000_plans(random, name):
    tried = []

    def count(plan):
        tried.append(1)
        return in_number_order(plan)

    search, settings = GAS[name]
    run_ga(count, [random_plan(random)], settings, search)
    assert PLANS <= len(tried) < PLANS + NEIGHBOURS
