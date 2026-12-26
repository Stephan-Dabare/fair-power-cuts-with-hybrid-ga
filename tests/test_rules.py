"""Check that the simple rules give legal plans and follow their own idea."""

import numpy as np
import pytest

from app.optimisation.fitness import make_fitness, simple_timetable
from app.optimisation.plans import EVENINGS, HOURS, ITEMS, split_into_hours
from app.optimisation.rules import protected_timetable, smart_timetable
from app.simulation.areas import make_areas

AREAS = make_areas()
ESSENTIAL = AREAS.index[AREAS["essential"]]


@pytest.fixture
def weeks():
    """200 possible weeks. The shortage at 17:00 is about twice as large as in the other hours."""
    random = np.random.default_rng(0)
    demand = random.uniform(9_000, 14_000, (200, EVENINGS, HOURS))
    share = random.uniform(0, 0.08, demand.shape)
    share[:, :, 0] *= 2
    return demand, demand * share


def test_every_rule_gives_a_legal_plan(weeks):
    for plan in [protected_timetable(AREAS), smart_timetable(AREAS, *weeks)]:
        assert plan.shape == (EVENINGS, ITEMS)
        assert (np.sort(plan) == np.arange(1, ITEMS + 1)).all()


def test_essential_areas_are_last_in_every_hour(weeks):
    for plan in [protected_timetable(AREAS), smart_timetable(AREAS, *weeks)]:
        for evening_list in plan:
            for group in split_into_hours(evening_list):
                essential = np.isin(group, ESSENTIAL)
                assert (np.sort(essential) == essential).all()


def test_the_smart_timetable_puts_more_power_in_the_hour_that_needs_it(weeks):
    for evening_list in smart_timetable(AREAS, *weeks):
        power = [AREAS["share"][group].sum() for group in split_into_hours(evening_list)]
        assert np.argmax(power) == 0


def test_the_smart_timetable_does_not_start_with_the_same_areas_every_evening(weeks):
    first, second = smart_timetable(AREAS, *weeks)[:2]
    cut_first = [group[0] for group in split_into_hours(first)]
    cut_first_next = [group[0] for group in split_into_hours(second)]
    assert not set(cut_first) & set(cut_first_next)


def test_each_rule_beats_the_one_before(weeks):
    fitness = make_fitness(AREAS, *weeks)
    plans = [simple_timetable(), protected_timetable(AREAS), smart_timetable(AREAS, *weeks)]
    scores = [fitness(plan) for plan in plans]
    assert scores == sorted(scores)
