"""Check that each cleaning rule does what docs/cleaning_rules.md says."""

import pandas as pd

from scripts.cleaning import (
    fill_short_gaps,
    remove_jumps,
    remove_wrong_values,
    select_rows,
    settle_repeated_hours,
)


def make_rows(times, demand, generation=None, shedding=0):
    """Build a small table. Without generation, the three numbers always add up."""
    rows = pd.DataFrame({"datetime": pd.to_datetime(times), "demand_mw": demand})
    rows["generation_mw"] = rows["demand_mw"] - shedding if generation is None else generation
    rows["load_shedding"] = shedding
    return rows


def hours(count):
    return pd.date_range("2023-01-01", periods=count, freq="h")


def test_select_rows_keeps_only_the_agreed_rows():
    times = ["2017-12-31 23:00", "2018-01-01 00:00", "2022-10-04 12:00", "2023-01-01 17:30"]
    kept = select_rows(make_rows(times, 9000))
    assert kept["datetime"].tolist() == [pd.Timestamp("2018-01-01 00:00")]


def test_values_outside_the_limits_are_removed():
    rows = make_rows(hours(4), [9000, 2000, 19000, 15000], shedding=[0, 0, 0, 6000])
    assert remove_wrong_values(rows)["demand_mw"].tolist() == [9000]


def test_rows_that_do_not_add_up_are_removed():
    rows = make_rows(hours(2), [10400, 10600], generation=10000)  # 4% and 6% out
    assert remove_wrong_values(rows)["demand_mw"].tolist() == [10400]


def test_the_closest_copy_of_a_repeated_hour_is_kept():
    first, second, third = hours(3)
    rows = make_rows([first, second, second, third], [9000, 6000, 9100, 9200])
    assert settle_repeated_hours(rows)["demand_mw"].tolist() == [9000, 9100, 9200]


def test_jumps_are_removed_but_normal_changes_stay():
    rows = make_rows(hours(5), [9000, 9000, 12000, 9000, 9900])
    assert remove_jumps(rows)["demand_mw"].tolist() == [9000, 9000, 9000, 9900]


def test_a_gap_of_3_hours_is_filled_and_marked():
    rows = make_rows(hours(5), [9000, 0, 0, 0, 9400]).iloc[[0, 4]]
    hourly = fill_short_gaps(rows)
    assert hourly["demand_mw"].tolist() == [9000, 9100, 9200, 9300, 9400]
    assert hourly["filled"].tolist() == [False, True, True, True, False]


def test_a_gap_of_4_hours_stays_empty():
    rows = make_rows(hours(6), 9000).iloc[[0, 5]]
    hourly = fill_short_gaps(rows)
    assert hourly["demand_mw"].isna().sum() == 4
    assert not hourly["filled"].any()
