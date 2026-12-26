"""Check that the greedy method gives legal plans and follows its own rule."""

import numpy as np
import pytest

from app.optimisation.greedy import greedy_method
from app.optimisation.plans import EVENINGS, HOURS, ITEMS, split_into_hours
from app.simulation.areas import make_areas

AREAS = make_areas()
ESSENTIAL = AREAS.index[AREAS["essential"]]


@pytest.fixture
def plan():
    """Made from 200 possible weeks. The shortage at 17:00 is about twice as large as later."""
    random = np.random.default_rng(0)
    demand = random.uniform(9_000, 14_000, (200, EVENINGS, HOURS))
    share = random.uniform(0, 0.08, demand.shape)
    share[:, :, 0] *= 2
    return greedy_method(AREAS, demand, demand * share)


def test_the_plan_is_legal(plan):
    assert plan.shape == (EVENINGS, ITEMS)
    assert (np.sort(plan) == np.arange(1, ITEMS + 1)).all()


def test_essential_areas_are_last_in_every_hour(plan):
    for evening_list in plan:
        for group in split_into_hours(evening_list):
            essential = np.isin(group, ESSENTIAL)
            assert (np.sort(essential) == essential).all()


def test_the_hour_that_needs_it_most_gets_the_most_power(plan):
    for evening_list in plan:
        power = [AREAS["share"][group].sum() for group in split_into_hours(evening_list)]
        assert np.argmax(power) == 0


def test_the_same_areas_do_not_start_every_evening(plan):
    cut_first = [group[0] for group in split_into_hours(plan[0])]
    cut_first_next = [group[0] for group in split_into_hours(plan[1])]
    assert not set(cut_first) & set(cut_first_next)
