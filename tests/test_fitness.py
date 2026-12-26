"""Check that better plans get a higher score."""

import numpy as np
import pytest

from app.optimisation.fitness import cost_cut, make_fitness, measure, simple_timetable
from app.optimisation.plans import EVENINGS, HOURS, ITEMS, split_into_hours
from app.simulation.areas import make_areas

SAME_SIZE = make_areas().assign(share=0.01)  # every area is 1% of demand
ESSENTIAL = SAME_SIZE.index[SAME_SIZE["essential"]]


def possible_weeks(*shortage_shares):
    """One week for each shortage share. Demand is always 10,000 MW."""
    demand = np.full((len(shortage_shares), EVENINGS, HOURS), 10_000.0)
    return demand, demand * np.reshape(shortage_shares, (-1, 1, 1))


def test_the_simple_timetable_has_ten_areas_an_hour_and_scores_one_half():
    for evening_list in simple_timetable():
        assert sorted(evening_list) == list(range(1, ITEMS + 1))
        assert [len(group) for group in split_into_hours(evening_list)] == [10] * HOURS
    fitness = make_fitness(SAME_SIZE, *possible_weeks(0.05, 0.12))
    assert fitness(simple_timetable()) == pytest.approx(0.5)


def test_the_objectives_are_averaged_over_the_weeks():
    # No shortage in one week. In the other, 12% is needed but an hour only has 10 areas.
    uncovered, essential, unfairness = measure(
        simple_timetable(), SAME_SIZE, *possible_weeks(0, 0.12)
    )
    assert uncovered == pytest.approx(0.02 * 10_000 * EVENINGS * HOURS / 2)
    assert essential == len(ESSENTIAL) * EVENINGS / 2
    assert unfairness == 0  # every area is cut equally often


def test_cutting_the_same_areas_every_evening_is_less_fair():
    same_every_evening = np.tile(simple_timetable()[0], (EVENINGS, 1))
    weeks = possible_weeks(0.05)
    unfairness = measure(same_every_evening, SAME_SIZE, *weeks)[2]
    assert unfairness > measure(simple_timetable(), SAME_SIZE, *weeks)[2]


def test_cutting_essential_areas_last_scores_higher():
    plan = simple_timetable()
    for evening_list in plan:
        for start in range(0, ITEMS, 11):
            group = evening_list[start:start + 10]
            group[:] = sorted(group, key=lambda area: area in ESSENTIAL)
    fitness = make_fitness(SAME_SIZE, *possible_weeks(0.05, 0.12))
    assert fitness(plan) > fitness(simple_timetable())

    # In a mild week no essential area is cut, so unfairness is only between ordinary areas.
    _, essential, unfairness = measure(plan, SAME_SIZE, *possible_weeks(0.05))
    assert essential == 0
    assert unfairness > 0


def test_a_mild_day_still_gets_a_score():
    fitness = make_fitness(SAME_SIZE, *possible_weeks(0.05))  # the simple one covers everything
    same_every_evening = np.tile(simple_timetable()[0], (EVENINGS, 1))
    assert 0 < fitness(same_every_evening) < fitness(simple_timetable()) < 1


def test_cost_cut_is_in_percent_of_the_smart_timetable():
    assert cost_cut(1 / (1 + 0.30), 1 / (1 + 0.40)) == pytest.approx(25)


def test_the_fitness_uses_the_given_weights():
    weeks = possible_weeks(0.05, 0.12)
    same_every_evening = np.tile(simple_timetable()[0], (EVENINGS, 1))
    fitness = make_fitness(SAME_SIZE, *weeks, weights=(0, 1, 0))  # essential hours only
    hours, simple_hours = [
        measure(plan, SAME_SIZE, *weeks)[1] for plan in (same_every_evening, simple_timetable())
    ]
    assert fitness(same_every_evening) == pytest.approx(1 / (1 + hours / simple_hours))
