"""Check the forecast code."""

import numpy as np
import pandas as pd
import pytest

from scripts.forecast import (
    EVENING_HOURS,
    EVENINGS_AHEAD,
    days_from_nearest,
    is_ramadan,
    make_inputs,
    percentage_error,
    simple_forecasts,
)


def make_evenings(count=20):
    days = pd.date_range("2023-01-01", periods=count, name="evening")
    values = np.arange(count * 6).reshape(count, 6) + 9000.0
    return pd.DataFrame(values, index=days, columns=pd.Index(EVENING_HOURS, name="hour"))


@pytest.mark.parametrize("ahead", EVENINGS_AHEAD)
def test_simple_forecasts_never_use_the_future(ahead):
    demand = make_evenings()
    target = 15
    changed = demand.copy()
    changed.iloc[target - ahead + 1 :] = 0  # everything after the last known evening
    before, after = simple_forecasts(demand, ahead), simple_forecasts(changed, ahead)
    for name in before:
        assert before[name].iloc[target].equals(after[name].iloc[target])


def test_percentage_error_ignores_filled_hours():
    measured = make_evenings(2)
    measured.iloc[:] = 10000.0
    forecast = measured * 1.05
    forecast.iloc[0, 0] = 99999.0
    measured.iloc[0, 0] = np.nan
    assert percentage_error(forecast, measured, slice(None)) == pytest.approx(5)


@pytest.mark.parametrize("ahead", EVENINGS_AHEAD)
def test_model_inputs_never_use_the_future(ahead):
    demand = make_evenings(50)
    target = 45
    changed = demand.copy()
    changed.iloc[target - ahead + 1 :] = 1
    evening = demand.index[target]
    before, after = make_inputs(demand, ahead), make_inputs(changed, ahead)
    assert before.loc[evening].notna().all().all()
    assert before.loc[evening].equals(after.loc[evening])


def test_eid_and_ramadan():
    evenings = pd.to_datetime(["2023-04-20", "2023-04-22", "2023-04-24", "2023-08-01"])
    eid = pd.to_datetime(["2022-05-03", "2023-04-22"])
    assert days_from_nearest(evenings, eid).tolist() == [-2, 0, 2, 10]
    assert is_ramadan(evenings).tolist() == [True, False, False, False]
