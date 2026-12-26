"""Check that better plans get a higher score."""

import numpy as np
import pytest

from app.optimisation.fitness import cost_cut, make_fitness, measure
from app.optimisation.plans import EVENINGS, HOURS, ITEMS
from app.simulation.areas import AREAS, make_areas

SAME_SIZE = make_areas().assign(share=0.01)  # every area is 1% of demand
ESSENTIAL = SAME_SIZE.index[SAME_SIZE["essential"]]


def possible_weeks(*shortage_shares):
    """One week for each shortage share. Demand is always 10,000 MW."""
    demand = np.full((len(shortage_shares), EVENINGS, HOURS), 10_000.0)
    return demand, demand * np.reshape(shortage_shares, (-1, 1, 1))


def ten_areas_an_hour(move):
    """Areas in number order, 10 an hour. Each evening starts some areas later than the last."""
    dividers = range(AREAS + 1, ITEMS + 1)
    orders = [np.roll(np.arange(1, AREAS + 1), -move * evening) for evening in range(EVENINGS)]
    return np.array([np.insert(order, range(10, AREAS, 10), dividers) for order in orders])


SAME_EVERY_EVENING = ten_areas_an_hour(move=0)
TAKING_TURNS = ten_areas_an_hour(move=12)


def test_the_baseline_scores_one_half():
    fitness = make_fitness(TAKING_TURNS, SAME_SIZE, *possible_weeks(0.05, 0.12))
    assert fitness(TAKING_TURNS) == pytest.approx(0.5)


def test_the_objectives_are_averaged_over_the_weeks():
    # No shortage in one week. In the other, 12% is needed but an hour only has 10 areas.
    uncovered, essential, unfairness = measure(TAKING_TURNS, SAME_SIZE, *possible_weeks(0, 0.12))
    assert uncovered == pytest.approx(0.02 * 10_000 * EVENINGS * HOURS / 2)
    assert essential == len(ESSENTIAL) * EVENINGS / 2
    assert unfairness == 0  # every area is cut equally often


def test_cutting_the_same_areas_every_evening_is_less_fair():
    weeks = possible_weeks(0.05)
    unfairness = measure(SAME_EVERY_EVENING, SAME_SIZE, *weeks)[2]
    assert unfairness > measure(TAKING_TURNS, SAME_SIZE, *weeks)[2]


def test_cutting_essential_areas_last_scores_higher():
    plan = TAKING_TURNS.copy()
    for evening_list in plan:
        for start in range(0, ITEMS, 11):
            group = evening_list[start:start + 10]
            group[:] = sorted(group, key=lambda area: area in ESSENTIAL)
    fitness = make_fitness(TAKING_TURNS, SAME_SIZE, *possible_weeks(0.05, 0.12))
    assert fitness(plan) > fitness(TAKING_TURNS)

    # In a mild week no essential area is cut, so unfairness is only between ordinary areas.
    _, essential, unfairness = measure(plan, SAME_SIZE, *possible_weeks(0.05))
    assert essential == 0
    assert unfairness > 0


def test_a_mild_day_still_gets_a_score():
    weeks = possible_weeks(0.05)  # the baseline covers everything
    fitness = make_fitness(TAKING_TURNS, SAME_SIZE, *weeks)
    assert 0 < fitness(SAME_EVERY_EVENING) < fitness(TAKING_TURNS) < 1


def test_cost_cut_is_in_percent_of_the_greedy_method():
    assert cost_cut(0.5, greedy=0.5) == pytest.approx(0)
    assert cost_cut(1 / (1 + 0.30), greedy=1 / (1 + 0.40)) == pytest.approx(25)


def test_the_fitness_uses_the_given_weights():
    weeks = possible_weeks(0.05, 0.12)
    fitness = make_fitness(TAKING_TURNS, SAME_SIZE, *weeks, weights=(0, 1, 0))  # essential only
    hours, baseline_hours = [
        measure(plan, SAME_SIZE, *weeks)[1] for plan in (SAME_EVERY_EVENING, TAKING_TURNS)
    ]
    assert fitness(SAME_EVERY_EVENING) == pytest.approx(1 / (1 + hours / baseline_hours))
