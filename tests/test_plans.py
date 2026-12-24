"""Check that plans are read correctly and always follow the agreed rules."""

import numpy as np
import pytest

from scripts.optimisation.plans import (
    EVENINGS,
    HOURS,
    ITEMS,
    apply_plan,
    random_plan,
    split_into_hours,
)
from scripts.simulation.areas import AREAS, make_areas

SHARE = np.full(AREAS, 0.01)  # every area is 1% of demand, to make the answers easy


def possible_weeks(shortage_share, count=1):
    """Demand is always 10,000 MW, with the same shortage in every hour."""
    demand = np.full((count, EVENINGS, HOURS), 10_000.0)
    return demand, demand * shortage_share


def ten_areas_an_hour():
    """Areas 1 to 10 at 17:00, 11 to 20 at 18:00, and so on, on every evening."""
    evening = np.insert(np.arange(1, AREAS + 1), range(10, AREAS, 10), range(AREAS + 1, ITEMS + 1))
    return np.tile(evening, (EVENINGS, 1))


def test_a_random_plan_holds_every_area_once_per_evening():
    for evening_list in random_plan(np.random.default_rng(0)):
        assert sorted(np.concatenate(split_into_hours(evening_list))) == list(range(1, AREAS + 1))
        assert len(split_into_hours(evening_list)) == HOURS


def test_dividers_split_the_list_into_hours_and_keep_the_order():
    groups = split_into_hours(np.array([4, 2, 61, 6, 1, 5, 62, 63, 3, 64, 65]))
    assert [group.tolist() for group in groups] == [[4, 2], [6, 1, 5], [], [3], [], []]


def test_areas_are_cut_in_order_until_the_shortage_is_covered():
    uncovered, cut = apply_plan(ten_areas_an_hour(), SHARE, *possible_weeks(0.025))
    assert uncovered[0] == 0
    assert (np.flatnonzero(cut[0, 0]) + 1).tolist() == [
        1, 2, 3, 11, 12, 13, 21, 22, 23, 31, 32, 33, 41, 42, 43, 51, 52, 53]


def test_nothing_is_cut_without_a_shortage():
    uncovered, cut = apply_plan(ten_areas_an_hour(), SHARE, *possible_weeks(0))
    assert uncovered[0] == 0
    assert not cut.any()


def test_a_shortage_larger_than_the_group_is_left_uncovered():
    uncovered, cut = apply_plan(ten_areas_an_hour(), SHARE, *possible_weeks(0.12))
    assert cut.all()
    assert uncovered[0] == pytest.approx(0.02 * 10_000 * EVENINGS * HOURS)


def test_a_random_plan_matches_a_step_by_step_operator():
    random = np.random.default_rng(1)
    plan, share = random_plan(random), make_areas()["share"].to_numpy()
    demand = random.uniform(9_000, 14_000, (20, EVENINGS, HOURS))
    shortage = demand * random.uniform(0, 0.2, demand.shape)
    uncovered, cut = apply_plan(plan, share, demand, shortage)

    for week in range(20):
        left_over = 0
        for evening in range(EVENINGS):
            for hour, group in enumerate(split_into_hours(plan[evening])):
                left = shortage[week, evening, hour]
                for area in group:
                    assert cut[week, evening, area - 1] == (left > 0)
                    if left > 0:
                        left -= share[area - 1] * demand[week, evening, hour]
                left_over += max(left, 0)
        assert uncovered[week] == pytest.approx(left_over)
