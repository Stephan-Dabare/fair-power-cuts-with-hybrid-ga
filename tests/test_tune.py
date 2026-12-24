"""Check that the tuning is fair and does not touch the final year."""

import pandas as pd

from scripts.forecasting.forecast import CHOOSE, TEST
from scripts.optimisation.tune import COUNT, choose_days, choose_settings


def test_every_method_gets_the_same_number_of_different_settings():
    for options in choose_settings().values():
        assert len(options) == len(set(options)) == COUNT


def test_tuning_and_the_final_test_use_different_years():
    every_day = pd.DataFrame(index=pd.date_range("2022-01-01", "2025-12-31"))
    tuning = choose_days(every_day, CHOOSE, 4)
    final = choose_days(every_day, TEST, 10)
    assert (len(tuning), len(final)) == (4, 10)
    assert tuning.max() < pd.Timestamp("2024-06-18") <= final.min()
