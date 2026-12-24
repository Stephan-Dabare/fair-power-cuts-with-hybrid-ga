"""Check that the tuning is fair and never uses the final year."""

import pandas as pd

from scripts.optimisation.tune import COUNT, DAYS, choose_days, choose_settings


def test_every_method_gets_the_same_number_of_different_settings():
    for options in choose_settings().values():
        assert len(options) == len(set(options)) == COUNT


def test_the_final_year_is_never_used():
    every_day = pd.DataFrame(index=pd.date_range("2022-01-01", "2025-06-01"))
    days = choose_days(every_day)
    assert len(days) == DAYS
    assert days.min() >= pd.Timestamp("2023-06-01")
    assert days.max() < pd.Timestamp("2024-06-01")
