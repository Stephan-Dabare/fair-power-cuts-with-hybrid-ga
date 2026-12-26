"""Check that the real week is read correctly and that the cost matches a calculation by hand."""

import numpy as np
import pandas as pd
import pytest

from app.optimisation.fitness import OBJECTIVES
from app.optimisation.real_weeks import real_week, summarise


def test_real_week_keeps_the_order_of_evenings_and_hours():
    day = pd.Timestamp("2024-07-01")
    slots = pd.MultiIndex.from_product([range(1, 6), range(17, 23)])
    weeks = pd.DataFrame(
        {("forecast_mw", ahead, hour): [1000.0 * ahead + hour] for ahead, hour in slots}
        | {("demand_ratio", ahead, hour): [2.0] for ahead, hour in slots}
        | {("shortage_share", ahead, hour): [ahead / 100] for ahead, hour in slots},
        index=[day],
    )
    demand, shortage = real_week(weeks, day)
    assert demand.shape == shortage.shape == (1, 5, 6)
    assert demand[0, 2, 1] == 2 * 3018  # third evening, 18:00
    assert np.allclose(shortage[0, 2], 0.03 * demand[0, 2])


def test_cost_compares_the_averages_with_the_simple_timetable():
    rows = [
        ("Simple timetable", 100, 10, 1.0),
        ("Simple timetable", 300, 30, 1.0),
        ("Hybrid GA", 100, 5, 0.5),
    ]
    results = pd.DataFrame(rows, columns=["method", *OBJECTIVES])
    cost = summarise(results)["Cost"]
    assert cost["Simple timetable"] == pytest.approx(1)
    assert cost["Hybrid GA"] == pytest.approx(0.5 * 100 / 200 + 0.3 * 5 / 20 + 0.2 * 0.5)
