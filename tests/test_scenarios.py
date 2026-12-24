"""Check the scenarios on a small made-up history."""

import numpy as np
import pandas as pd
import pytest

from scripts.forecast import EVENING_HOURS, EVENINGS_AHEAD
from scripts.scenarios import SIMILAR_WEEKS, make_scenarios, make_weeks, similar_weeks

EVENINGS = pd.date_range("2023-01-01", periods=100, name="evening")
HOURS = pd.Index(EVENING_HOURS, name="hour")
PLANNING_DAY = EVENINGS[90]


@pytest.fixture
def shortages():
    """The shortage grows a little every evening, from 0.1% to 10% of demand."""
    share = np.arange(1, 101) / 1000
    return pd.DataFrame(np.tile(share, (6, 1)).T, index=EVENINGS, columns=HOURS)


@pytest.fixture
def errors():
    """Every forecast is 10,000 MW, and real demand is always 5% lower."""
    table = pd.MultiIndex.from_product([EVENINGS, HOURS, EVENINGS_AHEAD],
                                       names=["evening", "hour", "ahead"]).to_frame(index=False)
    return table.assign(forecast_mw=10_000.0, measured_mw=9_500.0)


def test_a_week_holds_the_five_evenings_from_the_planning_day(errors, shortages):
    week = make_weeks(errors, shortages).loc[PLANNING_DAY]
    assert week["shortage_share"].xs(17, level="hour").tolist() == pytest.approx(
        [0.091, 0.092, 0.093, 0.094, 0.095])


def test_recent_shortage_is_the_average_of_the_seven_evenings_before(errors, shortages):
    weeks = make_weeks(errors, shortages)
    assert weeks["recent_shortage"][PLANNING_DAY] == pytest.approx(0.087)


def test_no_plan_after_an_evening_with_two_short_hours(errors, shortages):
    shortages.iloc[89, 2:] = 0
    assert PLANNING_DAY not in make_weeks(errors, shortages).index


def test_similar_weeks_ended_before_the_planning_day(errors, shortages):
    past = similar_weeks(make_weeks(errors, shortages), PLANNING_DAY)
    assert len(past) == SIMILAR_WEEKS
    assert past.index.max() == EVENINGS[85]  # its fifth evening is the day before


def test_the_future_does_not_change_the_scenarios(errors, shortages):
    before = make_scenarios(make_weeks(errors, shortages), PLANNING_DAY, count=50)
    shortages.iloc[90:] = 0.5
    errors.loc[errors["evening"] >= PLANNING_DAY, "measured_mw"] = 1.0
    after = make_scenarios(make_weeks(errors, shortages), PLANNING_DAY, count=50)
    np.testing.assert_array_equal(before, after)


def test_scenarios_correct_the_forecast_and_apply_a_past_shortage(errors, shortages):
    demand, shortage = make_scenarios(make_weeks(errors, shortages), PLANNING_DAY, count=50)
    assert demand.shape == shortage.shape == (50, 5, 6)
    assert demand == pytest.approx(9_500)
    share = shortage / demand
    assert share.min() >= 0.027 and share.max() <= 0.090
    np.testing.assert_allclose(share[:, 1] - share[:, 0], 0.001)  # evenings stay in order


def test_same_seed_gives_the_same_scenarios(errors, shortages):
    weeks = make_weeks(errors, shortages)
    first, again, other = (make_scenarios(weeks, PLANNING_DAY, 50, seed)[1] for seed in (0, 0, 1))
    assert (first == again).all()
    assert (first != other).any()


def test_too_little_history_is_refused(errors, shortages):
    with pytest.raises(ValueError, match="past weeks"):
        make_scenarios(make_weeks(errors, shortages), EVENINGS[30], count=50)
